"""Evaluate the old and revised boarding lamps against the frozen compass-1 boat."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
from math import cos,sin,sqrt,tau
from pathlib import Path
from statistics import fmean
import struct
import sys
from unittest.mock import patch

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(ROOT/"code"))
from scenes.tide_gate import ferry as F, launch, cabin, expose, spring, turnwake, boarding
from scenes.tide_gate.water import module as sea
from scenes.tide_gate.bench.cabin import compare
import cycles_device

for module in (F,launch,cabin,expose,spring,turnwake,sea):
    assert Path(module.__file__).resolve().is_relative_to(ROOT/"code"),module.__file__
assert Path(boarding.__file__).resolve()==Path(__file__).resolve().parents[2]/"boarding.py"
RECORD = json.loads((ROOT/"night-ports.json").read_text(encoding="utf-8"))
SOURCES = {"Boarding opal",boarding._SOURCE}
PANES = {"Silvered crown","Saloon panes"}


def assembly(mood="night",enabled=True,control=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s,"CPU")
    s["tideMood"],s["tideCabin"] = mood,enabled
    expose.camera(s,RECORD["view"])
    water = RECORD["parts"]["water"]
    xs = [x for x in sea._axis(-220,220,6,.124) if -8.7<x<5.4]
    ys = [y for y in sea._axis(-4,280,21,.095) if 3.4<y<18.4]
    with patch.object(sea,"_axis",side_effect=[xs,ys]):
        mesh = sea._sea(s.collection,bpy.data.materials.new("Wave check"),water["seconds"],
                        water["moving"],water["spring"]).data
    receiver = BVHTree.FromPolygons([v.co[:] for v in mesh.vertices],
                                    [p.vertices[:] for p in mesh.polygons if p.use_smooth])
    F.build(s,"control" if control else "field",broken=True,water=water)
    launch.replace(s,water)
    turnwake.build(s,water)
    s.view_layers[0].lightgroups.add(name="Cabin")
    for obj in s.objects:
        if obj.name.startswith(F._PREFIX):
            obj.lightgroup="Cabin"
    return s,receiver


def castings(mesh,vs):
    """Verify all three spigots and six screws physically meet their own casting."""
    starts = [0,9*boarding._N+2]
    for n in (12,26,26):
        starts.append(starts[-1]+n)
    assert len(mesh.polygons)==len(boarding._CENTRES)*starts[-1]
    checked = []
    for j in range(len(boarding._CENTRES)):
        base = j*starts[-1]
        def part(a,b):
            return BVHTree.FromPolygons(vs,[mesh.polygons[base+i].vertices[:] for i in range(a,b)])
        body,stem,left,right = [part(a,b) for a,b in zip(starts,starts[1:])]
        opal = mesh.polygons[base+starts[1]-2]
        assert mesh.materials[opal.material_index].name==F._PREFIX+boarding._SOURCE
        assert opal.normal.z < -.97 and opal.normal.y < 0
        groups = [body.overlap(piece) for piece in (stem,left,right)]
        assert all(groups)
        assert all(i!=starts[1]-2 for hits in groups for i,_ in hits)
        checked.append([len(hits) for hits in groups])
    return checked


def evaluated(scene, fixture):
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    vertices, faces, labels, apertures = [], [], [], []
    details, contacts = {}, {}
    for raw in scene.objects:
        if raw.hide_render or not raw.name.startswith(F._PREFIX):
            continue
        obj = raw.evaluated_get(deps)
        m = obj.data
        start = len(vertices)
        vs = [obj.matrix_world @ v.co for v in m.vertices]
        vertices.extend(vs)
        housing = raw==fixture
        if housing or raw.name==F._PREFIX+"Enamel and gold":
            bvh = BVHTree.FromPolygons(vs,[p.vertices[:] for p in m.polygons])
            contacts[housing] = (bvh,m)
        data = []
        if housing:
            details.update(baseFaces=len(raw.data.polygons),evaluatedFaces=len(m.polygons),
                           modifiers=[k.type for k in obj.modifiers],surfaces={})
            if raw.name==boarding._NAME:
                details["stemAndScrewContacts"] = castings(m,vs)
        for mat in m.materials:
            key = mat.name.removeprefix(F._PREFIX)
            props = cabin._inputs(mat)
            y = props["Emission Strength"].default_value*sum(
                a*b for a,b in zip(launch._Y,props["Emission Color"].default_value))
            data.append((housing,key,y))
            if housing:
                details["surfaces"][key] = {k:round(props[k].default_value,4)
                    for k in ("Metallic","Roughness","Coat Weight","Coat Roughness","Emission Strength")}
        for face in m.polygons:
            label = data[face.material_index]
            if label[1] in PANES:
                continue
            if label[1] in SOURCES:
                apertures.append([vs[i] for i in face.vertices])
            faces.append(tuple(i+start for i in face.vertices))
            labels.append(label)
    if fixture:
        f,m = contacts[True]
        hits = f.overlap(contacts[False][0])
        centres = boarding._CENTRES if fixture.name==boarding._NAME else cabin._RAIL
        lands = set()
        for i,_ in hits:
            face = m.polygons[i]
            key = m.materials[face.material_index].name.removeprefix(F._PREFIX)
            assert key not in SOURCES
            lands.add(min(centres,key=lambda x:abs(x-face.center.x)))
        details["contacts"] = len(lands)
        assert len(lands)==len(centres)
    return BVHTree.FromPolygons(vertices,faces),labels,apertures,details


def _points(poly):
    if len(poly)==4:
        a,b,_,d = poly
        for i in range(15):
            for j in range(15):
                yield a+(b-a)*((i+.5)/15)+(d-a)*((j+.5)/15)
    else:
        centre = sum(poly,Vector())/len(poly)
        for a,b in zip(poly,poly[1:]+poly[:1]):
            for f in (.25,.75):
                edge = a.lerp(b,f)
                for i in range(16):
                    yield centre.lerp(edge,sqrt((i+.5)/16))


def source_sight(eye, tree, profiles):
    samples = [v for poly in profiles for v in _points(poly)]
    out = {"samples":len(samples)}
    for key,height in (("eye",eye.z),("dock",1.10),("mirror",-eye.z)):
        q = Vector((eye.x,eye.y,height))
        n = 0
        for p in samples:
            ray = (q-p).normalized()
            n += tree.ray_cast(p+ray*.00004,ray,(q-p).length)[2] is None
        out[key] = n
    return out


@lru_cache(maxsize=1)
def source_pass():
    # For association with the real old pass, read unsmoothed scene-linear
    # values in the hull rectangle, before any print transform.
    values = {}
    with (ROOT/"night-ports-Cabin.exr").open("rb") as f:
        w,h,top,names = compare._header(f)
        offsets = struct.unpack(f"<{h}Q",f.read(8*h))
        pos = [names.index(c)*w*4 for c in "RGB"]
        for y in range(143,177):
            f.seek(offsets[y]+8)
            row = f.read(w*16)
            for x in range(209,310):
                values[(x,y)] = sum(k*struct.unpack_from("<f",row,j+x*4)[0]
                                    for j,k in zip(pos,launch._Y))
    return values


def camera(s):
    mat = s.camera.matrix_world
    rot,eye = mat.to_3x3(),mat.translation
    width,height = RECORD["fullSize"]
    l,t,_,_ = RECORD["clip"]
    focal = width*s.camera.data.lens/s.camera.data.sensor_width
    def ray(x,y):
        return (rot @ Vector(((l+x-width*.5)/focal,(height*.5-t-y)/focal,-1.))).normalized()
    return eye,ray


def secondary(eye, ray, tree, labels, old):
    n = 4
    first, backs, bounces = Counter(), Counter(), Counter()
    seen = defaultdict(list)
    cos_count, cos_hits = 0,0
    pass_values = source_pass() if old else None
    facing = []
    for y in range(143,177):
        for x in range(209,310):
            pixel = Counter()
            for u in range(n):
                for v in range(n):
                    d = ray(x+(u+.5)/n,y+(v+.5)/n)
                    p,m,i,_ = tree.ray_cast(eye,d,30.)
                    if i is None or not labels[i][0]:
                        continue
                    key = labels[i][1]
                    first[key] += 1
                    pixel[key] += 1
                    if m.dot(d)>0:
                        backs[key] += 1
                        m = -m
                    if key in SOURCES:
                        bounces[0] += 1
                        continue
                    facing.append(-m.dot(d))
                    # An independent angular test for diffuse return. Sample
                    # the visible side of the passive face, including cavity
                    # occlusion. These directions do not depend on the eye.
                    a = m.orthogonal().normalized()
                    b = m.cross(a)
                    for j in range(16):
                        r = sqrt((j+.5)/16)
                        angle = tau*(j*.61803398875)
                        d1 = m*sqrt(1-r*r)+a*(r*cos(angle))+b*(r*sin(angle))
                        hit = tree.ray_cast(p+.00002*d1,d1,.7)[2]
                        cos_count += 1
                        cos_hits += hit is not None and labels[hit][1] in SOURCES
                    # Ideal specular path, before broadening by the actual
                    # roughness. All triangles are visible on both sides.
                    for k in range(1,7):
                        d = d.reflect(m)
                        p,m,i,_ = tree.ray_cast(p+d*.00002,d,.7)
                        if i is None:
                            break
                        if labels[i][1] in SOURCES:
                            bounces[k] += 1
                            break
            if old and pixel:
                material,count = pixel.most_common(1)[0]
                if count>=.5*n*n:
                    seen[material].append(pass_values[(x,y)])
    return dict(firstHits=dict(first),reverseHits=dict(backs),
                sourceAfterReflections=dict(bounces),cosineDirections=cos_count,
                cosineReachesSource=cos_hits,meanViewCos=fmean(facing),
                firstMaterialToOldCabinY={key:[len(values),round(fmean(values),6)]
                    for key,values in seen.items()})


def channel(eye, ray, tree, labels, receiver):
    result = {}
    for kind in ("flat","grid"):
        boxes,ports,y = 0,0,0.
        n = 3
        for row in range(207*n,272*n):
            for col in range(225*n,290*n):
                d = ray((col+.5)/n,(row+.5)/n)
                if kind=="flat":
                    p = Vector((eye.x,eye.y,-eye.z))
                    d.z *= -1
                else:
                    p,m,i,r = receiver.ray_cast(eye,d,25.)
                    if i is None or tree.ray_cast(eye,d,r)[2] is not None:
                        continue
                    d = d.reflect(m)
                    p += d*.0003
                i,r = tree.ray_cast(p,d,27.)[2:]
                if i is None or (kind=="grid" and receiver.ray_cast(p,d,r)[2] is not None):
                    continue
                _,key,value = labels[i]
                if key in SOURCES:
                    ports += 1
                elif key in ("Saloon opal","Honey edge"):
                    boxes += 1
                else:
                    continue
                y += value
        result[kind] = dict(window_px2=round(boxes/n**2,3),lamp_px2=round(ports/n**2,3),
                            projectedY=round(y/n**2,3))
    return result


def compare_geometry():
    s,receiver = assembly()
    before = len(s.objects),len(bpy.data.materials),len(bpy.data.meshes)
    window_grid = None
    for mode in ("windows","ports","boarding"):
        old = mode=="ports"
        trial = boarding.build(s) if mode=="boarding" else cabin.build(s,mode)
        fixture = s.objects.get(boarding._NAME if mode=="boarding" else cabin._NAME)
        tree,labels,sources,info = evaluated(s,fixture)
        eye,ray = camera(s)
        print(mode,json.dumps(dict(totalAreaY=trial["totalAreaY"],mesh=info)),flush=True)
        if fixture:
            assert fixture.lightgroup=="Cabin"
            vis = source_sight(eye,tree,sources)
            paths = secondary(eye,ray,tree,labels,old)
            print(json.dumps(dict(sourceVisibility=vis,casing=paths)),flush=True)
        result = channel(eye,ray,tree,labels,receiver)
        print(json.dumps(result),flush=True)
        if mode=="windows":
            window_grid = result["grid"]["projectedY"]
        if mode=="boarding":
            assert vis["eye"]==vis["dock"]==0 and vis["mirror"]>0
            assert not paths["reverseHits"]
            assert sum(paths["sourceAfterReflections"].values()) < .01*sum(paths["firstHits"].values())
            assert result["grid"]["projectedY"] > window_grid
        del tree,labels,sources
        if mode=="boarding":
            assert boarding.restore(s)
        else:
            assert cabin.restore(s)
        assert before==(len(s.objects),len(bpy.data.materials),len(bpy.data.meshes))


def guards():
    points = None
    for mood,switch,control in (("dawn",True,False),("day",True,False),
                                ("night",False,False),("dawn",True,True)):
        s,_ = assembly(mood,switch,control)
        car = s.objects[launch._CAR]
        original = cabin._energy(car)
        nav = cabin._energy(s.objects[F._PREFIX+"Enamel and gold"])
        state = boarding.build(s)
        obj = s.objects[boarding._NAME]
        assert obj.lightgroup=="Cabin" and obj["tideCircuit"]=="Cabin"
        assert not obj.data.validate()
        assert not any(o.type=="LIGHT" for o in s.objects)
        xyz = [v.co[:] for v in obj.data.vertices]
        if points is None:
            points = xyz
        assert points==xyz
        lit = mood!="day" and switch and not control
        assert state["lit"] == lit == bool(state["totalAreaY"])
        assert nav==cabin._energy(s.objects[F._PREFIX+"Enamel and gold"])
        assert boarding.restore(s) and not boarding.restore(s)
        assert cabin._energy(car)==original
        print(json.dumps(dict(mood=mood,switch=switch,control=control,lit=lit)))


if __name__=="__main__":
    guards() if "--guards" in sys.argv else compare_geometry()
