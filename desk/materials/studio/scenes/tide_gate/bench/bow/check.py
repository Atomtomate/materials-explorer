"""Evaluate alternate graduated arcs with the archived instrument. No rendering."""
from collections import Counter
import json
from math import cos, sin
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parents[2]
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(ROOT/"code"))
from scenes.tide_gate import expose, fitting, frame, paint, retainers, bow
from scenes.tide_gate.inventory import module, metal, sections
import cycles_device

assert Path(bow.__file__).resolve()==HERE/"bow.py"
for part in (expose,fitting,frame,paint,retainers,module,metal,sections):
    assert Path(part.__file__).resolve().is_relative_to(ROOT/"code"),part.__file__

DOC = json.loads((ROOT/"dawn.json").read_text(encoding="utf-8"))
C = frame.C
Z = Vector((0,0,1))


def assembly():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s,"CPU")
    s.render.threads_mode,s.render.threads = "FIXED",1
    s["tideMood"] = "dawn"
    for name in expose.LIGHTS:
        s["tide"+name] = True
    expose.camera(s,DOC["view"])
    for tag in ("glass","signal"):
        fitting.build(s,tag,DOC["fit"][tag])
    palette = paint.palette()
    frame.build(s,palette)
    fitting.inventory(s,["pivots","meridians","stand","valve","reader"])
    retainers.build(s,palette)
    bpy.context.view_layer.update()
    retainers.inspect(s)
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


def split(obj,moving):
    lo,hi = bow._span(obj.data)
    vs = [obj.matrix_world @ v.co for v in obj.data.vertices]
    faces = [f.vertices[:] for f in obj.data.polygons if (lo<=f.index<hi)==moving]
    return BVHTree.FromPolygons(vs,faces)


def parts(s):
    fixed = [o for o in s.objects if o.type=="MESH" and not o.hide_render and o.name not in
             (bow._CARRIER,"T0 · Rising steam")]
    return tree(fixed)


def verify(s,fixed,bearing):
    obj = s.objects[bow._CARRIER]
    body = obj.data
    lo,hi = bow._span(body)
    assert obj[module.STUDY]==body
    moving = split(obj,True)
    overlaps = Counter(fixed[1][j] for i,j in moving.overlap(fixed[0]))
    assert not set(overlaps)-{"T0 · Polar mounts","T0 · Enamel stand"}
    assert not moving.overlap(split(obj,False))
    b = bmesh.new()
    b.from_mesh(body)
    invalid = sum(not e.is_contiguous or not e.is_manifold for e in b.edges)
    b.free()
    assert not invalid
    surf = sections.Surface(obj,obj)
    gear = sections.gear(surf,sections.Surface(s.objects["T0 · Polar mounts"],obj))
    assert gear["pegs"]==gear["bridged"]
    equator = sections.equator(surf,sections.Surface(obj,obj,obj[module.ORIGINAL]))
    assert not equator["fitted"]["crossedPairs"]
    # The archived workshop measures tick seating along a fixed .803 rad
    # bearing. Repeat that check around the actual fitted local axis.
    blue = surf.tree([i for i in range(lo,hi) if surf.finish[i]=="T0 · Cobalt glaze"])
    face = Vector((sin(bearing),-cos(bearing),0))
    ticks = []
    for vertices,faces in surf.bodies("meridians","T0 · Gilt inlay"):
        if not lo<=faces[0]<hi:
            continue
        mid = sum((surf.v[j]-C for j in vertices),Vector())/len(vertices)
        d = (mid-face*mid.dot(face)).normalized()
        heights = []
        for j in vertices:
            p = surf.v[j]
            hit = blue.ray_cast(p+.003*d,-d,.006)[0]
            assert hit is not None
            heights.append((p-hit).dot(d))
        assert min(heights)<0<max(heights)
        ticks.append((min(heights),max(heights)))
    assert len(ticks)==96
    print(json.dumps(dict(bearing=bearing,contacts=overlaps,invalidEdges=invalid,
                          gearPegs=gear["bridged"],equator=equator["fitted"],
                          ticks=len(ticks),first=lo,last=hi-1,
                          leastRecess_mm=round(1000*min(-a for a,b in ticks),4),
                          leastRaised_mm=round(1000*min(b for a,b in ticks),4))),flush=True)


def check():
    s = assembly()
    obj = s.objects[bow._CARRIER]
    def state():
        return (obj.data,obj[module.STUDY],obj[module.ORIGINAL],len(s.objects),len(bpy.data.meshes),
                len(bpy.data.materials),s.camera,s.world,s.view_settings.exposure,s.cycles.device)
    snapshot = state()
    print(json.dumps({o.name:len(o.data.polygons) for o in s.objects if o.type=="MESH"}))
    fixed = parts(s)
    verify(s,fixed,bow._ORIGINAL)
    receipt = bow.build(s)
    bpy.context.view_layer.update()
    print(json.dumps(receipt),flush=True)
    verify(s,fixed,receipt["bearingRad"])
    assert bow.restore(s) and not bow.restore(s)
    assert snapshot==state()
    print("All references and counts restored.")


if __name__=="__main__":
    check()
