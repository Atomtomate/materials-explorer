"""Direct and reflected sightlines through an archived launch. CPU geometry only."""
import json
from math import atan, cos, sin
from pathlib import Path
import sys
from unittest.mock import patch

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


ARCHIVE = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(ARCHIVE/"code"))
from scenes.tide_gate import ferry as F, launch, turnwake, spindrift, cabin
from scenes.tide_gate.water import module as sea
import cycles_device

for module in (F, launch, turnwake, spindrift, sea):
    assert Path(module.__file__).resolve().is_relative_to(ARCHIVE/"code"),module.__file__
assert Path(cabin.__file__).resolve()==Path(__file__).resolve().parents[2]/"cabin.py"

ROT = Matrix.Rotation(-F._YAW,3,"Z")
CENTRE = Vector(F._ORIGIN)
EYE = ROT @ (Vector((0.,-3.4,1.64))-CENTRE)
BELOW = Vector((EYE.x,EYE.y,-EYE.z))
TILT = atan(.012)
C,S = cos(TILT),sin(TILT)
FOCAL = 1024*32/36
CLEAR = {F._PREFIX+name for name in ("Saloon panes","Silvered crown","Rooflights")}


def _mesh(obj):
    m = obj.data
    return BVHTree.FromPolygons([v.co[:] for v in m.vertices],[p.vertices[:] for p in m.polygons])


def receiver(scene, water):
    # Keep a local rectangle of the archived moving T3 surface at its real
    # pitch. Discard walls and the bottom for this facet-reflection probe.
    xs = [x for x in sea._axis(-220,220,6,.124) if -8.7<x<5.4]
    ys = [y for y in sea._axis(-4,280,21,.095) if 3.4<y<18.4]
    with patch.object(sea,"_axis",side_effect=[xs,ys]):
        obj = sea._sea(scene.collection,bpy.data.materials.new("Wave check"),water["seconds"],
                       water["moving"],water["spring"])
    assert obj.name == water["surface"]
    return BVHTree.FromPolygons([ROT @ (v.co-CENTRE) for v in obj.data.vertices],
                                [p.vertices[:] for p in obj.data.polygons if p.use_smooth])


def boat(scene):
    vertices, faces, labels = [], [], []
    for obj in scene.objects:
        if obj.hide_render or not obj.name.startswith(F._PREFIX):
            continue
        mesh = obj.data
        start = len(vertices)
        vertices.extend(v.co[:] for v in mesh.vertices)
        values = []
        for mat in mesh.materials:
            p = cabin._inputs(mat)
            y = p["Emission Strength"].default_value*sum(
                a*b for a,b in zip(launch._Y,p["Emission Color"].default_value))
            kind = "ports" if obj.name==cabin._NAME else "box" if obj.name==launch._CAR else "other"
            values.append(None if mat.name in CLEAR else (kind,y))
        for f in mesh.polygons:
            v = values[f.material_index]
            if v is not None:
                labels.append(v)
                faces.append(tuple(start+i for i in f.vertices))
    return BVHTree.FromPolygons(vertices,faces), labels


def aperture(scene, tree):
    port = scene.objects[cabin._NAME]
    assert not port.data.validate() and all(f.area>1e-9 for f in port.data.polygons)
    assert port.lightgroup=="Cabin" and port.get("tideCircuit")=="Cabin"
    hull = scene.objects[F._PREFIX+"Enamel and gold"]
    hits = _mesh(port).overlap(_mesh(hull))
    seen = set()
    for i,_ in hits:
        face = port.data.polygons[i]
        assert port.data.materials[face.material_index].name != F._PREFIX+"Boarding opal"
        seen.add(min(cabin._RAIL,key=lambda x:abs(x-face.center.x)))
    assert len(seen)==4, seen
    # Sample each of twelve amber inserts independently. Ignore their own
    # starting face. The origin is displaced 0.05 mm out of each source.
    n = 15
    results = {}
    for name,q in (("eye",EYE),("mirror",BELOW),("dock",Vector((EYE.x,EYE.y,1.10)))):
        total = visible = 0
        for face in port.data.polygons:
            if port.data.materials[face.material_index].name != F._PREFIX+"Boarding opal":
                continue
            a,b,_,d = [port.data.vertices[i].co.copy() for i in face.vertices]
            for i in range(n):
                for j in range(n):
                    p = a+(b-a)*((i+.5)/n)+(d-a)*((j+.5)/n)
                    ray = (q-p).normalized()
                    hit = tree.ray_cast(p+ray*.00005,ray,(q-p).length)[2]
                    visible += hit is None
                    total += 1
        assert total==12*n*n
        results[name] = dict(visible=visible,samples=total)
    return dict(contacts=len(seen),sight=results)


def rays(plane, geometry, kind, n=4):
    tree, labels = geometry
    direct = kind in ("windows","blueHull")
    moving = kind=="swell"
    x0,y0,x1,y1 = {"windows":(576,339,655,348),
                   "blueHull":(581,354,646,367)}.get(kind,(590,397,633,440))
    hits = {"box":0,"ports":0}
    exposure = 0.
    casing = 0
    for j in range(y0*n,y1*n):
        y = (288-(j+.5)/n)/FOCAL
        for i in range(x0*n,x1*n):
            x = ((i+.5)/n-512)/FOCAL
            ray = ROT @ Vector((x,C-y*S,S+y*C))
            start = EYE
            if moving:
                p,normal,_,dist = plane.ray_cast(EYE,ray,26.)
                if p is None or tree.ray_cast(EYE,ray,dist)[2] is not None:
                    continue
                ray = ray.reflect(normal)
                start = p+ray*.0005
            elif not direct:
                start = BELOW
                ray.z *= -1
            _,_,index,dist = tree.ray_cast(start,ray,26.)
            if index is None or (moving and plane.ray_cast(start,ray,dist)[2] is not None):
                continue
            group,value = labels[index]
            if group=="ports" and not value:
                casing += 1
            if value and group in hits:
                hits[group] += 1
                exposure += value
    return dict(box_px2=hits["box"]/n**2,port_px2=hits["ports"]/n**2,
                casing_px2=casing/(n*n),projectedY=exposure/(n*n))


def assembly(mood="night", enabled=True, control=False):
    record = json.loads((ARCHIVE/"night.json").read_text(encoding="utf-8"))
    water = record["parts"]["water"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s,"CPU")
    s["tideMood"],s["tideCabin"] = mood,enabled
    field = receiver(s,water)
    F.build(s,"control" if control else "field",broken=True,water=water)
    launch.replace(s,water)
    turnwake.build(s,water)
    s.view_layers[0].lightgroups.add(name="Cabin")
    for obj in s.objects:
        if obj.name.startswith(F._PREFIX):
            obj.lightgroup="Cabin"
    return s,field


def check():
    s,field = assembly()
    held = (s.camera,s.world,s.render.engine,s.cycles.device,s.view_settings.exposure)
    counts = (len(s.objects),len(bpy.data.materials),len(bpy.data.meshes))
    body = s.objects[F._PREFIX+"Enamel and gold"]
    nav = cabin._energy(body)
    start = cabin._energy(s.objects[launch._CAR])
    for mode in ("control","windows","ports"):
        result = cabin.build(s,mode)
        assert not any(obj.type=="LIGHT" for obj in s.objects)
        assert (s.camera,s.world,s.render.engine,s.cycles.device,s.view_settings.exposure)==held
        assert cabin._energy(body)==nav
        assert abs(result["totalAreaY"]-start["areaY"]*result["sourceGain"])<1e-5
        print(json.dumps(result),flush=True)
        geometry = boat(s)
        visible = {k:rays(field,geometry,k) for k in ("windows","blueHull","mirror","swell")}
        print(json.dumps(visible),flush=True)
        if mode=="ports":
            assert visible["windows"]["port_px2"]==visible["blueHull"]["port_px2"]==0
            test = aperture(s,geometry[0])
            print(json.dumps(test),flush=True)
            assert test["sight"]["eye"]["visible"]==0 and test["sight"]["mirror"]["visible"]>0
        del geometry
        if mode!="control":
            assert cabin.restore(s)
            assert cabin._energy(s.objects[launch._CAR])==start
            assert counts==(len(s.objects),len(bpy.data.materials),len(bpy.data.meshes))


def guards():
    for mood,switch,control in (("dawn",True,False),("day",True,False),
                                ("night",False,False),("dawn",True,True)):
        s,_ = assembly(mood,switch,control)
        lit = mood!="day" and switch and not control
        for mode in ("windows","ports"):
            trial = cabin.build(s,mode)
            assert trial["lit"] == lit == bool(trial["totalAreaY"])
            if not lit:
                assert not any(cabin._energy(obj)["areaY"] for obj in s.objects
                               if obj.name.startswith(F._PREFIX))
            assert cabin.restore(s)
        print(json.dumps(dict(mood=mood,switch=switch,control=control,lit=lit)))


if __name__=="__main__":
    guards() if "--guards" in sys.argv else check()
