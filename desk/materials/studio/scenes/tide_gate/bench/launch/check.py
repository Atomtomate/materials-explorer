"""Short mesh and ray checks. No render, compositor, camera or world is created."""

import json
from math import atan, cos, floor, sin
import sys

import bpy
import cycles_device
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from scenes.tide_gate import ferry as F, launch, spindrift


def _bvh(obj):
    return BVHTree.FromPolygons([v.co[:] for v in obj.data.vertices],
                                [p.vertices[:] for p in obj.data.polygons])


def contact_check(scene, water, receipt):
    lips = scene.objects[F._PREFIX+"Runner crests"]
    runners = scene.objects[F._PREFIX+"Runners"]
    assert not lips.data.validate() and all(face.area > 1e-8 for face in lips.data.polygons)
    hits = _bvh(lips).overlap(_bvh(runners))
    points = [lips.data.polygons[a].center for a, _ in hits]
    assert len({(p.x > 0, p.y > 0) for p in points}) == 4
    level = spindrift.tide(water)
    deviation = []
    for c in receipt["contact"]["crossings"]:
        assert c["residual_mm"] < .001
        # The T3 top is regular at these four positions. Compare with both
        # possible mesh diagonals in the actual 124 by 95 mm surface cell.
        x, y, z = c["point_m"]
        ix, iy = floor(x/.124), floor(y/.095)
        u, v = x/.124-ix, y/.095-iy
        a, b, d, e = (level((ix+i)*.124, (iy+j)*.095) for i,j in ((0,0),(1,0),(0,1),(1,1)))
        split1 = (a*(1-u)+b*(u-v)+e*v if u >= v else a*(1-v)+d*(v-u)+e*u)
        split2 = (a*(1-u-v)+b*u+d*v if u+v <= 1 else b*(1-v)+d*(1-u)+e*(u+v-1))
        deviation.append(round(1000*max(abs(z-split1),abs(z-split2)), 5))
    assert max(deviation) < 4.
    return dict(crossedStruts=4, maxMeshOffset_mm=deviation)


def area_probe(scene, mirror):
    # First opaque face along each inlet ray, omitting every transmitting
    # pane. A mirrored eye supplies a *flat-plane geometry* comparison only.
    ignore = {F._PREFIX+k for k in ("Rooflights","Silvered crown","Saloon panes")}
    verts, faces, source = [], [], []
    for name in ("Enamel and gold", "Observation car", "Aft turbine",
                 "Runners", "Celestial sails"):
        obj = scene.objects[F._PREFIX+name]
        slots = obj.data.materials
        offset = len(verts)
        verts.extend(v.co[:] for v in obj.data.vertices)
        for f in obj.data.polygons:
            mat = slots[f.material_index]
            if mat.name in ignore:
                continue
            faces.append(tuple(offset+i for i in f.vertices))
            source.append(name == "Observation car" and
                          launch._body(mat).inputs["Emission Strength"].default_value > 0)
    tree = BVHTree.FromPolygons(verts, faces)
    tilt = atan(.012)
    co, si = cos(tilt), sin(tilt)
    rot = Matrix.Rotation(-F._YAW, 3, 'Z')
    eye = rot @ (Vector((0.,-3.4,1.64*mirror))-Vector(F._ORIGIN))
    focal = 1024*32/36
    start = 311 if mirror == 1 else 397
    n = 2
    count, columns = 0, set()
    for j in range((start*n), (start+54)*n):
        y = (288-(j+.5)/n)/focal
        for i in range(546*n, 690*n):
            x = ((i+.5)/n-512)/focal
            direction = rot @ Vector((x, co-y*si, mirror*(si+y*co)))
            face = tree.ray_cast(eye, direction, 30.)[2]
            if face is not None and source[face]:
                assert 546*n < i < 690*n-1 and start*n < j < (start+54)*n-1
                columns.add(i)
                count += 1
    return dict(visible_px2=count/(n*n), occupiedColumns_px=len(columns)/n)


def check(name, mood="dawn", switch=True, state="field", seconds=0., **settings):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s)
    s["tideMood"], s["tideCabin"] = mood, switch
    water = dict(moving=True, spring=True, seconds=seconds)
    base = F.build(s, state, broken=True, water=water)
    car = s.objects[launch._CAR]
    held = (s.world, s.camera, s.render.engine, s.view_settings.exposure, s.cycles.device)
    fixed = {o.name:(o.data,len(o.data.vertices),len(o.data.polygons)) for o in s.objects if o != car}
    report = dict(case=name)
    if name == "full":
        report["before"] = [area_probe(s, sign) for sign in (1,-1)]
    s.view_layers[0].lightgroups.add(name="Cabin")
    car.lightgroup = "Cabin"
    receipt = launch.replace(s, water, **settings)
    assert held == (s.world, s.camera, s.render.engine, s.view_settings.exposure, s.cycles.device)
    assert all(o.type == "MESH" for o in s.objects)
    assert car.lightgroup == "Cabin"
    for obj, sig in fixed.items():
        m = s.objects[obj].data
        assert sig == (m,len(m.vertices),len(m.polygons))
    assert base["lit"] == receipt["lit"] == (switch and state == "field" and mood != "day")
    assert bool(receipt["after"]["emitting_m2"]) == base["lit"]
    active = {m.name for o in s.objects for m in o.data.materials
              if launch._body(m).inputs["Emission Strength"].default_value > 0}
    assert len(active) == (3 if base["lit"] else 0)
    assert not car.data.validate() and all(f.area > 1e-8 for f in car.data.polygons)
    if receipt["contact"]:
        assert s.objects[F._PREFIX+"Runner crests"].lightgroup == "Cabin"
        report["contact"] = contact_check(s, water, receipt)
    if not receipt["banks"]:
        assert receipt["before"] == receipt["after"]
    if name in ("full","banks","glazing","fittings"):
        report["after"] = [area_probe(s, sign) for sign in (1,-1)]
    if name == "full":
        report["original"] = receipt["before"]
    report["active"] = sorted(active)
    report["revised"] = receipt["after"]
    print(json.dumps(report), flush=True)
    return [v.co[:] for v in car.data.vertices]


if __name__ == "__main__":
    if "--isolate" in sys.argv:
        for option in ("banks","glazing","fittings","contact"):
            check(option, **{k:k == option for k in ("banks","glazing","fittings","contact")})
    else:
        original = check("full")
        assert original == check("day", "day")
        assert original == check("off", "night", False)
        assert original == check("night", "night", seconds=.57)
        assert original == check("control", state="control")
