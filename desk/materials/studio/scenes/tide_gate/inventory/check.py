"""Blender geometry, sightline and replay checks. Never invokes a render."""
import argparse
import hashlib
import json
from pathlib import Path
from math import cos, sin, tau

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from .. import expose
from ..joinery import X, Y, Z
from . import contacts, module, survey
from . import landing, lamp_test
from .staff import FOOT, SEAT
from .valve import CENTRE, MOUTH

HERE = Path(__file__).parent


def geometry(obj, world=True):
    bm = bmesh.new()
    bm.from_mesh(obj.data if hasattr(obj,"data") else obj)
    if world and hasattr(obj,"matrix_world"):
        bm.transform(obj.matrix_world)
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    return tree


def consistency(mesh):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    wrong = sum(not edge.is_contiguous for edge in bm.edges)
    zero = sum(f.calc_area()<1.e-12 for f in bm.faces)
    if zero:
        print(mesh.name, "first collapsed face",
              next((f.index, tuple(f.calc_center_median())) for f in bm.faces if f.calc_area()<1.e-12))
    assert wrong==0 and zero==0, (mesh.name, wrong, zero)
    bm.free()


def rays(tree, start, dir, travel):
    hit = tree.ray_cast(start, dir, travel)
    assert hit[0] is not None, (list(start), list(dir))
    return hit[3]


def cuts(mesh):
    tree = geometry(mesh,False)
    mouth = Vector((-.476,0,.879)).normalized()
    bore = rays(tree,MOUTH+.02*mouth,-mouth,.10)-.02
    p = CENTRE-.004*Z-.114*Y
    floor = rays(tree,p,Y,.144)
    land = min(rays(tree,p+side*.009*Z,Y,.144) for side in (-1,1))
    return dict(boreMm=round(1000*bore,3), slotMm=round(1000*(floor-land),3))


def optical(mesh):
    # Compare every point, face and smooth flag of the glass and emitting core.
    result = {}
    for mat in ("T0 · Buoy mantle","T0 · Flint lantern"):
        k = mesh.materials.find(mat)
        assert k>=0
        faces = [(tuple(tuple(mesh.vertices[i].co) for i in f.vertices), f.use_smooth)
                 for f in mesh.polygons if f.material_index==k]
        assert len(faces)>0
        result[mat] = dict(faces=len(faces), sha256=hashlib.sha256(repr(faces).encode()).hexdigest())
    return result


def compare_paths(scene,record):
    check = survey.sightlines(scene,record)
    assert not any(v["blocker"] for v in check["targets"].values()), check["targets"]
    if record["mood"]=="dawn":
        assert check["sun"]["open"]>0
        assert check["sun"]["blockers"]=={"clear":check["sun"]["open"]}, check["sun"]
    return check


def fixed(s):
    return (expose.signatures(s), tuple((o.name, o.type, o.lightgroup, tuple(o.location),
             tuple(o.rotation_euler), o.data.energy if o.type=="LIGHT" else None)
             for o in s.objects))


def room_for_line(objects):
    """Minimum clearance along a trial turn, in the cleat's actual throat."""
    post = objects["T0 · Fenders"]
    station = landing.FOOT + landing.PASSAGE*Z
    centres = [station+landing.TURN*(cos(a)*X+sin(a)*Y) for i in range(128)
               for a in (i*tau/128,)]
    def free(mesh):
        metal = geometry(mesh,False)
        return round(min(metal.find_nearest(p)[3] for p in centres)*1000-26,3)
    old, new = free(post[module.ORIGINAL]), free(post.data)
    deck = geometry(objects["T0 · Slippery running boards"])
    rope = geometry(objects["T0 · Mooring lines"])
    embedded = [round(1000*(deck.ray_cast(p+Z,-Z,1)[0].z-landing.BED),3) for p in landing.STUDS]
    crossed = len(geometry(post).overlap(rope))
    print("Cleat", old, new, "mm allowance, bedding", embedded, "mm. Rope crossings", crossed, flush=True)
    assert new>3 and all(0<=x<1 for x in embedded) and not crossed
    return dict(circleRadiusMm=landing.TURN*1000, heightMm=landing.PASSAGE*1000, stations=len(centres),
                radiusMm=26, originalMarginMm=old, studyMarginMm=new,
                gasketCompressionMm=embedded, ropeCrossings=crossed)


def physical(scene):
    objects = scene.objects
    shell = geometry(objects["Glass · Hollow crown"])
    dew = geometry(objects["Glass · Dew"])
    overlaps = {}
    for name in ("Polar mounts", "Meridians", "Hydraulic lines", "Enamel stand", "Oil reader"):
        tree = geometry(objects["T0 · "+name])
        overlaps[name] = dict(glass=len(tree.overlap(shell)), dew=len(tree.overlap(dew)))
    assert not any(sum(d.values()) for d in overlaps.values()), overlaps
    seat = geometry(objects["Water · Limestone"])
    top = seat.ray_cast(FOOT+.05*Z,-Z,1.)[0].z
    rod = objects["T0 · Tide staff"]
    bottom = min(p.co.z for p in rod.data.vertices)
    assert abs(top-SEAT)<.00001 and abs(top-bottom)<.00001, (top, bottom)
    body = objects["T0 · Hydraulic lines"]
    orig = cuts(body[module.ORIGINAL])
    after = cuts(body.data)
    assert after["boreMm"]>20 and after["slotMm"]>3, after
    buoy = objects["T0 · Mooring lights"]
    baseline, new = optical(buoy[module.ORIGINAL]), optical(buoy.data)
    assert baseline==new, (baseline,new)
    stand = objects["T0 · Enamel stand"]
    chart = dict(original=contacts.points(stand[module.ORIGINAL]),
                 study=contacts.points(stand.data))
    print("Chart seating", chart["study"]["wires"], flush=True)
    seated = chart["study"]
    assert len(seated["studs"])==len(contacts.STARS)
    assert not (seated["looseStuds"] or seated["embeddedStuds"] or seated["looseRelief"]), chart
    wire = seated["wires"]
    assert wire["sections"]>0 and not (wire["loose"] or wire["buried"]), wire
    visibility = lamp_test.measure(scene)
    assert not visibility["study"]["surfaceCrossings"]
    low,high = visibility["study"]["seatRangeMm"]
    assert .05 < low <= high < .16, (low,high)
    for k,item in visibility["original"]["directions"].items():
        other=visibility["study"]["directions"][k]
        assert item["samples"]==other["samples"]
        assert abs(item["percent"]-other["percent"])<1, (k,item,other)
    return dict(overlaps=overlaps, staffSeatMm=round(1000*top,4),
                staffGapMm=round(1000*(bottom-top),5), valve=dict(original=orig, study=after),
                buoyOptics=new, chart=chart, cleat=room_for_line(objects),
                workLamp=visibility)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--blend", type=Path, help="Write and reopen an inspection copy outside the checkout")
    parser.add_argument("--mood", choices=["dawn","day","night"], default="dawn")
    args = parser.parse_args()
    if args.blend and (args.blend.exists() or args.blend.suffix.lower()!=".blend"):
        parser.error("Choose an unused .blend name")
    scene, record = survey.assemble(args.mood)
    original = {o.name:o.data for o in scene.objects}
    locks = fixed(scene)
    before = compare_paths(scene,record)
    control = module.build(scene,"control")
    assert all(o.data==original[o.name] for o in scene.objects)
    result = module.build(scene)
    bpy.context.view_layer.update()
    assert fixed(scene)==locks
    after = compare_paths(scene,record)
    assert before==after, (before,after)
    carriers = {v["object"] for v in result["carriers"].values()}
    assert {o.name for o in scene.objects if original[o.name]!=o.data}==carriers
    for name in carriers:
        consistency(scene.objects[name].data)
    observed = physical(scene)
    print("Valve", observed["valve"], "staff", observed["staffGapMm"], "mm gap.", flush=True)
    total = sum(v["faces"]-v["originalFaces"] for v in result["carriers"].values())
    study = {name:scene.objects[name].data for name in carriers}
    assert control==module.build(scene,"control")
    assert all(o.data==original[o.name] for o in scene.objects)
    assert result==module.build(scene)
    assert all(scene.objects[name].data==study[name] for name in carriers)
    assert fixed(scene)==locks
    sources = {p.relative_to(HERE).as_posix():expose.digest(p)
               for p in sorted(HERE.rglob("*.py"))}
    receipt = dict(mood=args.mood, version=record["version"], originalObjects=len(original),
                   originalFaces=record["faces"], addedFaces=total, carriers=result["carriers"],
                   beforeAndAfter=after, observed=observed, source=record["source"], study=sources)
    if args.blend:
        from .model import save_and_check
        reopened = save_and_check(scene, args.blend, result, record)
        assert before==compare_paths(reopened,record)
        assert observed==physical(reopened)
        receipt["copy"] = dict(verified=True, mood=args.mood, objects=len(reopened.objects),
                               carriers=len(carriers), externalImages=0, linkedLibraries=0,
                               savedBytes=args.blend.stat().st_size, sha256=expose.digest(args.blend))
    args.dest.write_text(json.dumps(receipt, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print("Geometry verified", len(carriers), "carriers,", total, "extra faces. Restored and reapplied.")


if __name__=="__main__":
    main()
