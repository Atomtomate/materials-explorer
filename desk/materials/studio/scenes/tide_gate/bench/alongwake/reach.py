"""Frozen crossing and a bounded T3 patch. Independent of the live host."""
import json
from pathlib import Path
import sys
from unittest.mock import patch

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parents[2]
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(ROOT/"code"))
from scenes.tide_gate import ferry as F, launch, turnwake, tracery, foils, boarding
from scenes.tide_gate import expose, port, paint, spring, outboard, vault, crossing
from scenes.tide_gate.water import module as sea
import cycles_device

for part in (F,launch,turnwake,tracery,foils,boarding,expose,port,paint,
             spring,outboard,vault,sea,crossing):
    assert Path(part.__file__).resolve().is_relative_to(ROOT/"code"),part.__file__

MOODS = ("dawn","day","night")
DOCS = {m:json.loads((ROOT/(m+".json")).read_text(encoding="utf-8")) for m in MOODS}
PARTS = {"fan":foils._NAME,"lip":F._PREFIX+launch._CONTACT,"trace":turnwake._OBJ}
NAMES = ("aftNear","aftFar","bowNear","bowFar")
Z = Vector((0,0,1))
REGION = (514,360,680,388)


def build(mood="night",*,wet=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    record = DOCS[mood]
    s.render.engine = "CYCLES"
    device = cycles_device.configure(s,"CPU")
    assert device["device"]=="CPU"
    s.render.threads_mode,s.render.threads = "FIXED",1
    s["tideMood"] = mood
    for name,value in record["lights"].items():
        s["tide"+name] = value
    expose.camera(s,record["view"])
    water = record["parts"]["water"]
    xs = [x for x in sea._axis(-220,220,6,.124) if -8.7<x<7.4]
    ys = [y for y in sea._axis(-4,280,21,.095) if 3.4<y<25.5]
    if wet:
        natural = record["natural"]
        built = vault.build(s,high=True,slivers=True,azure=True,limb="belts",
                            dawn=(natural["azimuth"],natural["elevation"]))
        assert built["direction"]==natural["direction"]
        mat = sea._water(water["seconds"],water["moving"],water["absorption_m_inv"],
                         water["scattering_m_inv"],water["g"],not water["shadowApproximation"])
    else:
        mat = bpy.data.materials.new("Wave check")
    with patch.object(sea,"_axis",side_effect=[xs,ys]):
        wave = sea._sea(s.collection,mat,water["seconds"],water["moving"],water["spring"])
    assert wave.name==water["surface"]
    F.build(s,"field",broken=True,water=water)
    launch.replace(s,water)
    boarding.build(s)
    turnwake.build(s,water)
    tracery.build(s,water)
    foils.build(s,water)
    offset = record["parts"]["ferry"]["outboard"]
    pose = outboard.build(s,water,dx=offset["dx_m"],dy=offset["dy_m"])
    assert all(pose[k]==offset[k] for k in ("roots_m","centre_m","fans","wakeFaces","wakeDetail"))
    s.view_layers[0].lightgroups.add(name="Cabin")
    for obj in s.objects:
        if obj.name.startswith(F._PREFIX):
            obj.lightgroup="Cabin"
    port.build(s,paint.palette(),carved=True,heralds=True,sight=True)
    if wet:
        crossing.build(s,water,record["parts"]["openSea"]["name"])
    bpy.context.view_layer.update()
    return s,wave,pose


def tree(objects):
    vs,fs,labels = [],[],[]
    for obj in objects:
        start = len(vs)
        vs.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
        for f in obj.data.polygons:
            fs.append(tuple(start+v for v in f.vertices))
            labels.append((obj,f.index))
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
