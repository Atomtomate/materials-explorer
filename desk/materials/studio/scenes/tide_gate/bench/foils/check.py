"""Sample the inlet through the new foil spray. Geometry only, no rendering."""
from collections import Counter, defaultdict
from math import ceil,cos,floor,sin,sqrt,tau
import json
from pathlib import Path
import sys
from unittest.mock import patch

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HOME = Path(__file__).resolve().parents[2]
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(ROOT/"code"))
from scenes.tide_gate import ferry as F, launch, turnwake, tracery, spring, expose, boarding, foils
from scenes.tide_gate.water import module as sea
import cycles_device

for module in (F,launch,turnwake,tracery,spring,expose,boarding,sea):
    assert Path(module.__file__).resolve().is_relative_to(ROOT/"code"),module.__file__
assert Path(foils.__file__).resolve()==HOME/"foils.py"
DOC = json.loads((ROOT/"dawn.json").read_text(encoding="utf-8"))
WATER = DOC["parts"]["water"]


def local_wave(s):
    xs = [x for x in sea._axis(-220,220,6,.124) if -8.7<x<5.4]
    ys = [y for y in sea._axis(-4,280,21,.095) if 3.4<y<18.4]
    with patch.object(sea,"_axis",side_effect=[xs,ys]):
        obj = sea._sea(s.collection,bpy.data.materials.new("Wave check"),WATER["seconds"],
                       WATER["moving"],WATER["spring"])
    assert obj.name==WATER["surface"]
    return obj


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s,"CPU")
    s.render.threads_mode = "FIXED"
    s.render.threads = 1
    s["tideMood"] = "dawn"
    s["tideCabin"] = True
    expose.camera(s,DOC["view"])
    wave = local_wave(s)
    F.build(s,"field",broken=True,water=WATER)
    launch.replace(s,WATER)
    boarding.build(s)
    turnwake.build(s,WATER)
    turn = tracery.build(s,WATER)
    assert turn["roots_m"]==DOC["parts"]["ferry"]["tracery"]["roots_m"]
    s.view_layers[0].lightgroups.add(name="Cabin")
    for obj in s.objects:
        if obj.name.startswith(F._PREFIX):
            obj.lightgroup="Cabin"
    bpy.context.view_layer.update()
    return s,wave


def tree(objects):
    vertices,faces,labels = [],[],[]
    deps = bpy.context.evaluated_depsgraph_get()
    for raw in objects:
        obj = raw.evaluated_get(deps)
        start = len(vertices)
        vertices.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
        key = raw.name.removeprefix(F._PREFIX)
        for f in obj.data.polygons:
            faces.append(tuple(t+start for t in f.vertices))
            labels.append(key)
    return BVHTree.FromPolygons(vertices,faces),labels


def check():
    s,wave = setup()
    def state():
        return (len(s.objects),len(bpy.data.meshes),len(bpy.data.materials),s.world,s.camera,
                s.view_settings.exposure,tuple((o.name,o.data,o.hide_render,o.lightgroup)
                for o in s.objects if o.name.startswith(F._PREFIX)))
    before = state()
    old = [o for o in s.objects if o.name.startswith(F._PREFIX) and not o.hide_render]
    native = tree(old+[wave])
    hull,_ = tree([s.objects[F._PREFIX+"Enamel and gold"]])
    runners,_ = tree([s.objects[F._PREFIX+"Runners"]])
    receipt = foils.build(s,WATER)
    obj = s.objects[foils._NAME]
    assert obj.lightgroup==obj["tideCircuit"]=="Cabin"
    assert not obj.data.validate() and all(f.area>1e-10 for f in obj.data.polygons)
    assert all(not mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value
               for mat in obj.data.materials)
    bpy.context.view_layer.update()
    new,_ = tree([obj])
    prior,labels = native
    data = receipt["fans"]
    names = ["aft near","aft far","bow near","bow far"]
    source = {}
    overlaps = defaultdict(set)
    for k,row in enumerate(data):
        for i in range(row["faces"]):
            source[i+row["startFace"]] = (k,i<row["sheetFaces"])
    for i,j in new.overlap(prior):
        k,sheet = source[i]
        overlaps[k].add(labels[j])
    print(json.dumps(dict(faces=receipt["faces"],vertices=receipt["vertices"],beads=receipt["beads"],
                          overlaps=[sorted(overlaps[k]) for k in range(4)],
                          rise=[r["sheetHeight_m"] for r in data])),flush=True)
    for k in range(4):
        assert WATER["surface"] in overlaps[k]
        assert "Runner crests" in overlaps[k]
        assert not overlaps[k]-{"Runner crests","Breaking turn",WATER["surface"]}
    verts = [obj.matrix_world @ p.co for p in obj.data.vertices]
    h,_ = spring._waterline(s,WATER)
    flying = {v for f in obj.data.polygons if not source[f.index][1] for v in f.vertices}
    heights = [v.z-h(v.x,v.y) for j,v in enumerate(verts) if j in flying]
    assert min(heights)>0
    print(json.dumps(dict(flyingRange_m=[min(heights),max(heights)],
                  minVertexToHull_m=min(hull.find_nearest(v)[3] for v in verts),
                  minVertexToStruts_m=min(runners.find_nearest(v)[3] for v in verts))))
    cam = s.camera
    eye = cam.matrix_world.translation
    rot = cam.matrix_world.to_3x3()
    lens = 1024.*cam.data.lens/cam.data.sensor_width
    def project(p):
        x,y,z = rot.transposed() @ (p-eye)
        return 512.-lens*x/z,288.+lens*y/z
    xy = [project(p) for p in verts]
    roots = [project(Vector(p)) for p in DOC["parts"]["ferry"]["tracery"]["roots_m"]]
    corners = [Vector(r["rootLocal_m"]) for r in data]
    for f in obj.data.polygons:
        k,_ = source[f.index]
        assert all(obj.data.vertices[t].co.x<corners[k].x for t in f.vertices)
    limits = tuple([floor(min(x for x,y in xy)),floor(min(y for x,y in xy)),
                    ceil(max(x for x,y in xy)),ceil(max(y for x,y in xy))])
    print(json.dumps(dict(limits=limits,contacts=[[round(x,2),round(y,2)] for x,y in roots])))
    n = 8
    counters = [Counter() for row in data]
    covered = [Counter() for row in data]
    moments = [Counter() for row in data]
    pixels = {1:[Counter() for row in data],2:[Counter() for row in data]}
    raised = {1:[Counter() for row in data],2:[Counter() for row in data]}
    totals = Counter()
    subcells = [set() for row in data]
    weights = []
    for mat in obj.data.materials:
        nodes = mat.node_tree.nodes
        mix = next(z.inputs[0].default_value for z in nodes if z.type=="MIX_SHADER")
        through = nodes["Principled BSDF"].inputs["Transmission Weight"].default_value
        weights.append(((1.-mix)*(1.-through),mix))
    # Equal solid angle upper-hemisphere samples. This estimates local
    # access to diffuse skylight when the hull masks the high sun.
    sky = []
    access = [Counter() for row in data]
    for j in range(24):
        z = (j+.5)/24
        a = tau*j*.61803398875
        sky.append(Vector((sqrt(1-z*z)*cos(a),sqrt(1-z*z)*sin(a),z)))
    mood = {}
    for key in ("dawn","night","day"):
        path = ROOT/(key+".json")
        if not path.exists():
            path = ROOT/(key+"-test.json")
        if path.exists():
            record = json.loads(path.read_text(encoding="utf-8"))
            assert record["view"]=="inlet"
            for param in ("seconds","moving","spring"):
                assert record["parts"]["water"][param]==WATER[param]
            assert record["parts"]["ferry"]["tracery"]["roots_m"]==DOC["parts"]["ferry"]["tracery"]["roots_m"]
            mood[key] = Vector(record["natural"]["direction"]).normalized()
            print("Directional input",path.name)

    for j in range(limits[1]*n,limits[3]*n):
        y = (j+.5)/n
        for i in range(limits[0]*n,limits[2]*n):
            x = (i+.5)/n
            d = (rot @ Vector(((x-512)/lens,(288-y)/lens,-1.))).normalized()
            p,normal,face,r = new.ray_cast(eye,d,30.)
            if face is None:
                continue
            k,sheet = source[face]
            earlier = prior.ray_cast(eye,d,30.)
            label = labels[earlier[2]] if earlier[2] is not None else "space"
            if earlier[3] is not None and earlier[3] < r:
                counters[k]["hidden"] += 1
                continue
            counters[k][label] += 1
            subcells[k].add((i,j))
            if label=="Runners":
                covered[k][f"{'sheet' if sheet else 'bead'} at {int(x)}"] += 1
            moments[k]["sheet" if sheet else "bead"] += 1
            moments[k]["area"] += 1
            # At the fixed camera, a fresh hit more than five pixels
            # above a runner's water crossing is clear of its low collar.
            high = roots[k][1]-y>=5.
            if high:
                moments[k]["high"] += 1
            for scale in pixels:
                key = (i*scale//n,j*scale//n)
                pixels[scale][k][key] += 1
                if high:
                    raised[scale][k][key] += 1
            if normal.dot(d)>0:
                normal = -normal
            front,back = weights[obj.data.polygons[face].material_index]
            for u in sky:
                v = normal.dot(u)
                w = max(v,0)*front+max(-v,0)*back
                access[k]["all"] += w
                pt = p+.0005*u
                if prior.ray_cast(pt,u,5.)[2] is None and new.ray_cast(pt,u,5.)[2] is None:
                    access[k]["free"] += w
            for case,sun in mood.items():
                pt = p+.0005*sun
                if (prior.ray_cast(pt,sun,5.)[2] is not None or
                        new.ray_cast(pt,sun,5.)[2] is not None):
                    continue
                c = sun.dot(normal)
                moments[k][case] += max(c,0)*front+max(-c,0)*back

    def area(values):
        return {key:round(v/n**2,3) for key,v in values.items()}
    for k in range(4):
        totals.update(moments[k])
        print(names[k],json.dumps(dict(under=area(counters[k]),apparent=area(moments[k]),
                                       skyFraction=round(access[k]["free"]/access[k]["all"],3),
                                       overStruts=area(covered[k]))))
        assert not covered[k]
        assert set(counters[k])<={"hidden","Runner crests","Breaking turn",WATER["surface"]}
    print("Combined",json.dumps(area(totals)))
    for scale,columns in pixels.items():
        cell = (n//scale)**2
        def substantial(group):
            return sum(value>=.50*cell for value in group.values())
        def offsets(group):
            step = n//scale
            phases = [substantial(Counter(((i+a)//step,(j+b)//step) for i,j in group))
                      for a in range(step) for b in range(step)]
            assert min(phases)>0
            return [min(phases),max(phases)]
        print(1024*scale,json.dumps(dict(half=[substantial(c) for c in columns],
                    phaseRange=[offsets(c) for c in subcells],
                    highHalf=[substantial(c) for c in raised[scale]],
                    area_px2=[round(sum(c.values())/cell,2) for c in columns])))
        if "--map" in sys.argv:
            target = Path(sys.argv[sys.argv.index("--map")+1])/(str(1024*scale)+".txt")
            samples = sum(columns,Counter())
            chars = " .:;=+#%@"
            with target.open("w",encoding="ascii") as out:
                for y in range(limits[1]*scale,limits[3]*scale):
                    row = "".join(chars[round(8*samples[x,y]/cell)]
                                  for x in range(limits[0]*scale,limits[2]*scale))
                    out.write(f"{y:3d} {row}\n")
    assert foils.restore(s) and not foils.restore(s) and state()==before
    print("Original boat, wake, camera and materials restored.")


if __name__=="__main__":
    check()
