"""Recast the frozen model-12 boat against a bounded original T3 patch. No render."""
import json
from math import sqrt
from pathlib import Path
import sys
from unittest.mock import patch

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parents[2]
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(ROOT/"code"))
from scenes.tide_gate import ferry as F, launch, turnwake, tracery, foils, boarding, cabin
from scenes.tide_gate import expose, port, paint, spring, outboard
from scenes.tide_gate.water import module as sea
import cycles_device

assert Path(outboard.__file__).resolve()==HERE/"outboard.py"
for part in (F,launch,turnwake,tracery,foils,boarding,cabin,expose,port,paint,spring,sea):
    assert Path(part.__file__).resolve().is_relative_to(ROOT/"code"),part.__file__

DOC = json.loads((ROOT/"day-test.json").read_text(encoding="utf-8"))
WATER = DOC["parts"]["water"]
BASE = DOC["parts"]["ferry"]["tracery"]["roots_m"]
PLACES = tuple((dx,0.) for dx in (0.,.12,.15,.18,.21,.30,.33,.36))
DEPTH = ((.30,1.10),(.33,1.30),(.36,1.45),(.36,1.60))
if "--depth" in sys.argv:
    PLACES = ((0.,0.),)+DEPTH
Z = Vector((0,0,1))
RIGID = {F._PREFIX+name for name in ("Runners","Enamel and gold","Observation car",
          "Aft turbine","Celestial sails","Hooded boarding lights")}


def build(gate=False,*,mood="dawn",enabled=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s,"CPU")
    s.render.threads_mode,s.render.threads = "FIXED",1
    s["tideMood"] = mood
    for name in expose.LIGHTS:
        s["tide"+name] = enabled and mood!="day"
    expose.camera(s,DOC["view"])
    xs = [x for x in sea._axis(-220,220,6,.124) if -8.7<x<5.4]
    ys = [y for y in sea._axis(-4,280,21,.095) if 3.4<y<25.5]
    with patch.object(sea,"_axis",side_effect=[xs,ys]):
        wave = sea._sea(s.collection,bpy.data.materials.new("Wave check"),WATER["seconds"],
                        WATER["moving"],WATER["spring"])
    assert wave.name==WATER["surface"]
    F.build(s,"field",broken=True,water=WATER)
    launch.replace(s,WATER)
    boarding.build(s)
    turnwake.build(s,WATER)
    active = tracery.build(s,WATER)
    foils.build(s,WATER)
    assert active["roots_m"]==BASE
    s.view_layers[0].lightgroups.add(name="Cabin")
    for obj in s.objects:
        if obj.name.startswith(F._PREFIX):
            obj.lightgroup="Cabin"
    if gate:
        port.build(s,paint.palette(),carved=True,heralds=True,sight=True)
    bpy.context.view_layer.update()
    return s


def tree(objects):
    vs,fs,labels = [],[],[]
    for obj in objects:
        start = len(vs)
        vs.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
        for f in obj.data.polygons:
            fs.append(tuple(start+v for v in f.vertices))
            labels.append(obj.name)
    return BVHTree.FromPolygons(vs,fs),labels


def camera(s):
    mat = s.camera.matrix_world
    rot,eye = mat.to_3x3(),mat.translation
    f = 1024.*s.camera.data.lens/s.camera.data.sensor_width
    def project(p):
        x,y,z = rot.transposed() @ (p-eye)
        return 512.-f*x/z,288.+f*y/z
    def ray(x,y):
        return (rot @ Vector(((x-512)/f,(288-y)/f,-1.))).normalized()
    return eye,project,ray


def place(s,dx,dy):
    state = outboard.build(s,WATER,dx=dx,dy=dy)
    bpy.context.view_layer.update()
    return state


def revert(s,dx):
    if dx:
        assert outboard.restore(s)
    assert not outboard.restore(s)
    bpy.context.view_layer.update()


def bounds(obj,project):
    points = [project(obj.matrix_world@v.co) for v in obj.data.vertices]
    x,y = zip(*points)
    return [round(f,2) for f in (min(x),min(y),max(x),max(y))]


def lamps(s,eye,project):
    """Keep the original emitters hidden and locate the shifted pass witnesses."""
    fixture = s.objects[boarding._NAME].evaluated_get(bpy.context.evaluated_depsgraph_get())
    body = tree([fixture])[0]
    samples = []
    for face in fixture.data.polygons:
        if fixture.data.materials[face.material_index].name!=F._PREFIX+boarding._SOURCE:
            continue
        poly = [fixture.matrix_world@fixture.data.vertices[i].co for i in face.vertices]
        centre = sum(poly,Vector())/len(poly)
        for a,b in zip(poly,poly[1:]+poly[:1]):
            for f in (.25,.75):
                rim = a.lerp(b,f)
                for i in range(16):
                    samples.append(centre.lerp(rim,sqrt((i+.5)/16)))
    assert len(samples)==3072
    clear = {}
    for key,height in (("eye",eye.z),("dock",1.10),("mirror",-eye.z)):
        q = Vector((eye.x,eye.y,height))
        n = 0
        for p in samples:
            ray = (q-p).normalized()
            n += body.ray_cast(p+ray*.00004,ray,(q-p).length)[2] is None
        clear[key] = n
    assert not clear["eye"] and not clear["dock"] and clear["mirror"]
    for key,name in (("car",launch._CAR),("lens",boarding._NAME)):
        o = s.objects[name]
        slots = [cabin._inputs(m) for m in o.data.materials]
        w = [p["Emission Strength"].default_value*sum(
            a*b for a,b in zip(launch._Y,p["Emission Color"].default_value)) for p in slots]
        weighted = [(o.matrix_world@f.center,f.area*w[f.material_index]) for f in o.data.polygons
                    if w[f.material_index]]
        p = sum((q*weight for q,weight in weighted),Vector())/sum(v for q,v in weighted)
        clear[key] = [round(v,2) for v in project(p)]
        p.z *= -1
        clear[key+"Image"] = [round(v,2) for v in project(p)]
    return clear


def wet(obj,indices):
    # All sheets are continuous quads. Droplets use disjoint triangle fans.
    flags = []
    upper = -1
    for f in obj.data.polygons:
        if len(f.vertices)!=4:
            continue
        if min(f.vertices)>upper:
            flags.append(False)
        upper = max(upper,max(f.vertices))
        if f.index in indices:
            flags[-1] = True
    assert all(flags),[i for i,f in enumerate(flags) if not f]
    return len(flags)


def check():
    s = build()
    wave = s.objects[WATER["surface"]]
    receiver = tree([wave])[0]
    eye,project,ray = camera(s)
    craft = [o for o in s.objects if o.name.startswith(F._PREFIX)]
    assert {o.name for o in craft if o.name in RIGID}==RIGID
    def snapshot():
        return (len(s.objects),len(bpy.data.materials),len(bpy.data.meshes),s.camera,
                s.world,wave.data,[(o.location[:],o.data,o.lightgroup,o.hide_render) for o in craft])
    before = snapshot()
    rigid = {o.name:o.data for o in craft if o.name in RIGID}
    def energy():
        return [cabin._energy(s.objects[k]) for k in sorted(RIGID)]
    power = energy()
    assert not outboard.build(s,WATER)["active"] and snapshot()==before
    for dx,dy in PLACES:
        state = place(s,dx,dy)
        assert energy()==power
        assert all(s.objects[k].data==m for k,m in rigid.items())
        assert all(o.lightgroup=="Cabin" and abs(o.location.x-(F._ORIGIN[0]+dx))<1e-6
                   and abs(o.location.y-(F._ORIGIN[1]+dy))<1e-6
                   for o in craft)
        wake = s.objects[turnwake._OBJ]
        contact = s.objects[F._PREFIX+launch._CONTACT]
        spray = s.objects[foils._NAME]
        assert all(not o.data.validate() for o in (wake,contact,spray))
        assert all(f.area>1e-10 for o in (wake,contact,spray) for f in o.data.polygons)
        panels = []
        trees = []
        for o in (wake,contact,spray):
            bvh = tree([o])[0]
            trees.append(bvh)
            panels.append(wet(o,{i for i,j in bvh.overlap(receiver)}))
        assert panels==[88,8,4],panels
        blade = tree([s.objects[F._PREFIX+"Runners"]])[0]
        for target in (trees[0],trees[2],blade):
            paired = set()
            for i,j in trees[1].overlap(target):
                p = contact.data.polygons[i].center
                paired.add((p.x>0,p.y>0))
            assert len(paired)==4
        for o in (spray,contact,wake):
            assert not tree([o])[0].overlap(tree([s.objects[F._PREFIX+"Enamel and gold"]])[0])
        assert not blade.overlap(trees[2])
        points = [Vector(q) for q in state.get("roots_m",BASE)]
        errors = [1000*abs(receiver.ray_cast(q+Z,-Z,2.)[0].z-q.z) for q in points]
        assert max(errors)<1.
        rounding = []
        for (front,side),q in zip(outboard._RUNNERS,points):
            v = wake.matrix_world @ Vector(F._runner(front,side,q.z))
            rounding.append((v-q).length)
        if dx:
            assert len(state["fans"])==4
            for q,row in zip(points,state["fans"]):
                rounding.append((spray.matrix_world @ Vector(row["rootLocal_m"])-q).length)
        # One float32 coordinate step at 16 metres is 1.91 micrometres.
        assert max(rounding)<3e-6,rounding
        xy = [project(wake.matrix_world @ p.co) for p in wake.data.vertices]
        spring_gap = min(y for x,y in xy if 355<=x<506)-374.
        step_gap = 454.-max(y for x,y in xy if x>=554)
        print(json.dumps(dict(dx=dx,dy=dy,heights_mm=[round(q.z*1000,2) for q in points],
              errors_mm=[round(x,3) for x in errors],panels=panels,
              crossing_um=round(1e6*max(rounding),3),
              lights=lamps(s,eye,project),
              faces=len(wake.data.polygons),sail=bounds(s.objects[F._PREFIX+"Celestial sails"],project),
              hull=bounds(s.objects[F._PREFIX+"Enamel and gold"],project),spray=bounds(spray,project),
              springGap=round(spring_gap,2),stepGap=round(step_gap,2))),flush=True)
        assert spring_gap>0 and step_gap>0
        revert(s,dx)
        assert snapshot()==before
    print("All placements restored. No change in source budget.")


def circuits():
    for mood,enabled in (("day",True),("night",False),("night",True)):
        s = build(mood=mood,enabled=enabled)
        def energy():
            return {k:cabin._energy(s.objects[k])["areaY"] for k in sorted(RIGID)}
        before = energy()
        assert (sum(before.values())>0)==(enabled and mood!="day")
        place(s,.36,1.45)
        assert energy()==before
        try:
            place(s,.15,0.)
            raise AssertionError("Double installation went unnoticed")
        except ValueError as exc:
            assert "Restore" in str(exc)
        revert(s,.36)
        assert energy()==before
        print(json.dumps(dict(mood=mood,enabled=enabled,total=sum(before.values()))))
    for remove,wake in ((foils,"tracery"),(tracery,"turnwake")):
        assert remove.restore(s)
        obj = s.objects[turnwake._OBJ]
        old = obj.data
        receipt = place(s,.36,1.45)
        assert receipt["wake"]==wake and not receipt["fans"]
        assert len(receipt["roots_m"])==4 and not obj.data.validate()
        revert(s,.36)
        assert obj.data==old
        print("Restored",wake,"without extra spray")


if __name__=="__main__":
    circuits() if "--circuits" in sys.argv else check()
