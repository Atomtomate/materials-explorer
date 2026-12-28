"""A geometry check at the 1024 px inlet gate. This worker never renders."""
import json
from functools import partial
from math import atan, cos, sin
from pathlib import Path
import sys
from unittest.mock import patch

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


ARCHIVE = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(ARCHIVE/"code"))
from scenes.tide_gate import ferry as F, launch, spring, spindrift, turnwake
from scenes.tide_gate.water import module as sea
import cycles_device

for module in (F, launch, spring, spindrift, sea):
    assert Path(module.__file__).resolve().is_relative_to(ARCHIVE/"code"), module.__file__
assert Path(turnwake.__file__).resolve() == Path(__file__).resolve().parents[2]/"turnwake.py"

ROT = Matrix.Rotation(-F._YAW, 3, 'Z')
CENTRE = Vector(F._ORIGIN)
EYE = ROT @ (Vector((0.,-3.4,1.64))-CENTRE)
PITCH = atan(.012)
C,S = cos(PITCH),sin(PITCH)
FOCAL = 1024*32/36


def grid(scene, water):
    # Keep a small rectangular portion of the archived T3 mesh, preserving
    # the original heights and cell spacing around each crest.
    xs = [x for x in sea._axis(-220,220,6,.124) if -8.7<x<5.4]
    ys = [y for y in sea._axis(-4,280,21,.095) if 3.4<y<18.4]
    col = scene.collection
    with patch.object(sea,"_axis",side_effect=[xs,ys]):
        obj = sea._sea(col, bpy.data.materials.new("Wave check"), water["seconds"],
                       water["moving"], water["spring"])
    assert obj.name == water["surface"]
    return BVHTree.FromPolygons([ROT @ (v.co-CENTRE) for v in obj.data.vertices],
                                [p.vertices[:] for p in obj.data.polygons if p.use_smooth])


def tree(objects):
    vertices, faces, slots = [], [], []
    for obj in objects:
        offset = len(vertices)
        vertices.extend(v.co[:] for v in obj.data.vertices)
        for f in obj.data.polygons:
            faces.append(tuple(i+offset for i in f.vertices))
            slots.append(f.material_index)
    return BVHTree.FromPolygons(vertices, faces), slots


def project(p):
    x,y,z = ROT.transposed() @ (p-EYE)
    return (512+FOCAL*x/(y*C+z*S), 288-FOCAL*(z*C-y*S)/(y*C+z*S))


def illumination(mat):
    nodes = mat.node_tree.nodes
    surface = nodes.get("Principled BSDF")
    assert surface.inputs["Emission Strength"].default_value == 0
    scatter = next((node for node in nodes if node.type == "MIX_SHADER"),None)
    t = scatter.inputs[0].default_value if scatter else 0
    through = surface.inputs["Transmission Weight"].default_value
    return (1-t)*(1-through), t


def wet_panels(obj, wake, receiver):
    # The two strips of each tongue have disjoint vertex ranges. All small
    # spray and beads are triangle fans. Check every strip against the mesh.
    crossed = {i for i,_ in wake.overlap(receiver)}
    panels = []
    last_vertex = -1
    for face in obj.data.polygons:
        if len(face.vertices) != 4:
            continue
        if min(face.vertices) > last_vertex:
            panels.append(False)
        last_vertex = max(last_vertex,max(face.vertices))
        if face.index in crossed:
            panels[-1] = True
    assert all(panels), (len(panels), [i for i,present in enumerate(panels) if not present])
    return len(panels)


def measure(obj, receiver, solids, sun):
    wake, slots = tree([obj])
    weights = [illumination(m) for m in obj.data.materials]
    # Two samples per axis. The first hit must be above the T3 bed of waves
    # and in front of the launch, including the accepted contact lips.
    n = 2
    table = {k:[0,0.,set()] for k in ("aft", "bow", "lower", "spring", "steps")}
    bins = [0]*10
    for j in range(354*n,469*n):
        y = (j+.5)/n
        ny = (288-y)/FOCAL
        for i in range(355*n,710*n):
            x = (i+.5)/n
            d = ROT @ Vector(((x-512)/FOCAL,C-ny*S,S+ny*C))
            p, normal, face, dist = wake.ray_cast(EYE,d,25.)
            if face is None:
                continue
            if (receiver.ray_cast(EYE,d,dist-.0002)[2] is not None or
                    solids.ray_cast(EYE,d,dist-.0002)[2] is not None):
                continue
            if x < 506 and y < 374:
                zone = "spring"
            elif x >= 554 and y >= 454:
                zone = "steps"
            elif y >= 410:
                zone = "lower"
            else:
                zone = "bow" if x >= 565 else "aft"
            if 365 <= x < 565 and y < 410:
                bins[int((x-365)//20)] += 1
            r = table[zone]
            r[0] += 1
            r[2].add(i)
            # Directional exposure proxy. Exclude own shadows and blocked
            # rays, use flat facet normals and the diffuse lobe weights.
            start = p + sun*.0006
            if (solids.ray_cast(start,sun,6.)[2] is not None or
                    wake.ray_cast(start,sun,6.)[2] is not None):
                continue
            if normal.dot(d)>0:
                normal = -normal
            c = normal.dot(sun)
            bounce, back = weights[slots[face]]
            r[1] += max(c,0)*bounce+max(-c,0)*back
    total = {k:dict(px2=round(a/n**2,2),sunIndex=round(e/n**2,2),columns_px=len(cols)/n)
             for k,(a,e,cols) in table.items()}
    total["aft_px2_per_20px"] = [round(v/n**2,2) for v in bins]
    return total


def check():
    record = json.loads((ARCHIVE/"dawn.json").read_text(encoding="utf-8"))
    water = record["parts"]["water"]
    sun = (ROT @ Vector(record["natural"]["direction"])).normalized()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s, "CPU")
    receiver = grid(s, water)
    s["tideMood"] = "dawn"
    F.build(s, "field", broken=True, water=water)
    car = launch.replace(s, water)
    old = s.objects[turnwake._BASE]
    hold = (s.world, s.camera, s.render.engine, s.view_settings.exposure, s.cycles.device)
    contacts = s.objects[F._PREFIX+"Runner crests"]
    solids, _ = tree([o for o in s.objects if o.name.startswith(F._PREFIX) and o != old])
    base = measure(old,receiver,solids,sun)
    print(json.dumps({"original":base}))
    old_data = old.data
    original = (len(s.objects),len(bpy.data.meshes),len(bpy.data.materials))
    if "--straight" in sys.argv:
        with patch.object(turnwake,"_edge",partial(turnwake._edge,crossed=False)):
            receipt = turnwake.build(s,water)
    else:
        receipt = turnwake.build(s,water)
    assert old.hide_render and old.hide_viewport
    obj = s.objects[turnwake._OBJ]
    assert not obj.data.validate()
    assert all(f.area > 1e-10 for f in obj.data.polygons)
    new = measure(obj,receiver,solids,sun)
    print(json.dumps({"turn":new,"receipt":receipt}))
    wake = tree([obj])[0]
    count = wet_panels(obj,wake,receiver)
    assert count == 2*receipt["tongues"]
    hits = tree([contacts])[0].overlap(wake)
    positions = [contacts.data.polygons[i].center for i,_ in hits]
    corners = {(p.x>0,p.y>0) for p in positions}
    assert len(corners) == 4, corners
    offsets = [(Vector(root)-Vector(row["point_m"])).length*1000
               for root,row in zip(receipt["roots_m"],car["contact"]["crossings"])]
    xy = [project(v.co) for v in obj.data.vertices]
    clear = [y for x,y in xy if 355<=x<=506]
    below = [y for x,y in xy if x>=554]
    print(json.dumps(dict(crossings=len(corners),wetPanels=count,contactOffset_mm=offsets,
                          minSpringY=min(clear),maxShelfY=max(below),
                          yRange=[min(v[1] for v in xy),max(v[1] for v in xy)])))
    assert not new["steps"]["px2"]
    assert not new["spring"]["px2"]
    assert max(offsets) < 3.
    assert new["aft"]["px2"] > base["aft"]["px2"]
    assert new["aft"]["sunIndex"] > base["aft"]["sunIndex"]
    assert (s.world,s.camera,s.render.engine,s.view_settings.exposure,s.cycles.device) == hold
    assert turnwake.restore(s)
    assert old.data == old_data and not old.hide_render and not old.hide_viewport
    assert (len(s.objects),len(bpy.data.meshes),len(bpy.data.materials)) == original
    assert not turnwake.restore(s)
    print("The original wake was restored.")


if __name__ == "__main__":
    check()
