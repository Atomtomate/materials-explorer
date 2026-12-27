"""Place a complete instrument in an authored setting, then check or render it.

The JS contract selects the assembly, rigid parent, lighting and camera. The
original instrument graph never absorbs the setting or its coordinate frame.
"""
import json
import sys

import bpy
import numpy as np

from library.components.host_qa import bounds, bvh, verify_contact
from library.components.machining import link
from library.components.test_gauge import snapshot, transformed
from library.environments import rig
from library.scenes import worker as singles
from library.station import panel, worker as stations
from library.station.test_station import check_optic, check_seats
from library.trial import bench, bench_light, check_cuff, railway, render, window


def progress(amount, label):
    print("NOCTURNE " + json.dumps({"progress": amount, "stage": label}), flush=True)


def strap_contacts(host, support, dx, xyz):
    """Touch each actual strap to the work surface at the selected lateral offset."""
    graph = bpy.context.evaluated_depsgraph_get()
    name, = support["supports"]
    oak = bvh(bpy.data.objects[name].evaluated_get(graph))
    top = oak.ray_cast((dx, 0, 0), (0, -1, 0))[0].y
    assert abs(top - window.TOP) < render.TOLERANCE
    lo, hi = xyz.min(0), xyz.max(0)
    for x in (lo[0], hi[0]):
        for z in (lo[2], hi[2]):
            assert oak.find_nearest((x, top, z))[3] <= render.TOLERANCE, "Overhang"
    belts = {part.name: bvh(part.evaluated_get(graph)) for part in host.children_recursive
             if part.name.startswith(("Buckle strap", "Punch strap"))}
    contacts = []
    for x in (-86, 100):
        for z in (-10.4, 10.4):
            point = [dx + x, top, z]
            gap, belt = min((tree.find_nearest(point)[3], key) for key, tree in belts.items())
            distance = oak.find_nearest(point)[3]
            assert max(gap, distance) <= render.TOLERANCE, "Strap lifted off the oak"
            contacts.append({"pointMm": point, "part": belt, "strapDistanceMm": gap,
                             "seatDistanceMm": distance})
    assert len(belts) == len({row["part"] for row in contacts}) == 4
    return contacts


def bench_clearance(props, support, dx, xyz):
    """Conservative world-space clearance across the entire allowed slide."""
    graph = bpy.context.evaluated_depsgraph_get()
    lo, hi = xyz.min(0), xyz.max(0)
    lo[0] -= 8 + dx
    hi[0] += 8 - dx
    clearances = []
    for prop in props:
        if prop.type not in ("MESH", "CURVE", "FONT") or prop.name in support["supports"]:
            continue
        # The three varnish layers are part of the tabletop itself.
        if prop.name.startswith(window.PREFIX + "Worn varnish"):
            continue
        a, b = bounds(prop.evaluated_get(graph))
        gap = np.linalg.norm(np.maximum(0, np.maximum(lo - b, a - hi)))
        assert gap > render.TOLERANCE, f"Insufficient clearance to {prop.name}"
        clearances.append((float(gap), prop.name))
    margin, nearest = min(clearances)
    return {"lowerBoundMm": margin, "nearest": nearest, "objects": len(clearances)}


def panel_bounds(scene, xyz):
    """Test every evaluated vertex against the perspective camera frustum."""
    camera = scene.camera
    w, h = scene.render.resolution_x, scene.render.resolution_y
    graph = bpy.context.evaluated_depsgraph_get()
    clip = np.array(camera.calc_matrix_camera(graph, x=w, y=h) @ camera.matrix_world.inverted())
    p = xyz @ clip[:, :3].T + clip[:, 3]
    assert np.all(p[:, 3] > 0) and np.all(abs(p[:, :3]) < p[:, 3:]), "Panel out of frame"
    pixels = (p[:, :2] / p[:, 3:] * [.5, -.5] + .5) * [w, h]
    return [*pixels.min(0).tolist(), *np.ptp(pixels, axis=0).tolist()]


def place(job):
    values, instances, transform = job["values"], job["instances"], job["transform"]
    station = values["scene.host"] == "station"
    rail = job["support"] == "rail"
    assert values["scene.host"] in ("cuff", "station") and job["support"] in ("bench", "rail")
    assert station or not rail, "The cuff requires a bench"
    dx, y, z = transform["translationMm"]
    assert abs(dx) <= (0 if rail else 8) and int(dx) == dx
    assert y == (0 if station else -6) and z == 0 and transform["scale"] == 1
    assert transform["rotationDeg"] == ([0, 0, 0] if station else [-90, 0, 0])
    progress(6, "Building the instrument")
    if station:
        host, gauge, lamp = stations.assemble(values, instances, progress)
        check_seats(host, gauge, lamp)
        check_optic(lamp)
        attached = {"gauge": gauge, "lamp": lamp}
        # These independent area lights travel with the lamp, not the room.
        spill = [obj for obj in bpy.context.scene.objects if obj.type == "LIGHT"]
        assert len(spill) == (5 if values["lamp.power"] else 0)
    else:
        host, gauge = singles.assemble(values, instances, progress)
        attached, spill = {"gauge": gauge}, []
    assert gauge["reading"] == values["gauge.reading"]
    scene = bpy.context.scene
    slate, = [obj for obj in host.children if obj.active_material
              and obj.active_material.get("nocturne_slot") == "ground"]
    slate.hide_render = slate.hide_viewport = True
    local = {obj: obj.matrix_local.copy() for obj in [host, *host.children_recursive] if obj != slate}
    before, initial = check_cuff.evaluated(local)
    if station:
        # Keep the original panel digest comparable with the bundled station records.
        identity = render.record_panel(host, slate)
    else:
        contacts = verify_contact(host, gauge, snapshot(gauge)[0], "leather")
        identity = {**before, "gaugeContacts": contacts}

    progress(26, "Building the railway support" if rail else "Building the oak bench")
    if station:
        light = job["lightingValues"]
        full = panel.HOST["full"]
        rig.build(light, full["centerMm"], full["spanMm"])
    existing = set(scene.objects)
    support = (railway if rail else window).build(light if station else values)
    props = set(scene.objects) - existing
    if station and dx:
        support["contacts"] = [[x + dx, y, z] for x, y, z in support["contacts"]]
    if not station:
        light = bench_light.build(values, job["light"])

    placement = link("Scene placement")
    placement.matrix_basis = singles.matrix(transform)
    for obj in [host, *spill]:
        obj.parent = placement
    bpy.context.view_layer.update()
    progress(32, "Checking the mounts and contact points")
    after, xyz = check_cuff.evaluated(local)
    assert before == after, "The placement changed the instrument mesh or finish"
    np.testing.assert_allclose(xyz, transformed(initial, placement.matrix_world), atol=render.TOLERANCE, rtol=0)
    for obj, original in local.items():
        np.testing.assert_allclose(obj.matrix_local, original, atol=1e-5, rtol=0, err_msg=obj.name)
    if not rail:
        assert xyz[:, 1].min() >= window.TOP - render.TOLERANCE, "Instrument intersects the bench"
        clearance = bench_clearance(props, support, dx, xyz)
    if station:
        checks = render.contacts(host, support)
    else:
        checks = strap_contacts(host, support, dx, xyz)

    selection = render.configure(scene, job)
    scene.render.use_stamp = False
    context = bench.cameras(scene, host, job["assemblyCamera"], job["cameraPlan"])
    anchors = {name: list(obj.matrix_world.translation) for name, obj in attached.items()}
    at = {name: render.projection(scene, point) for name, point in anchors.items()}
    if station:
        bounds = panel_bounds(scene, xyz)
    else:
        # The I11 wood probes belong to that controlled experiment only.
        bounds = bench.measure(scene, host, gauge, xyz, None, False)["boundsPx"]
    report = {
        "assembly": identity, "contacts": checks, "supports": support["supports"],
        "mountsMm": anchors, "mountsPx": at, "boundsPx": bounds,
        "contextCamera": context, "lighting": light, "reading": gauge["reading"],
        "width": scene.render.resolution_x, "height": scene.render.resolution_y,
        "seed": scene.cycles.seed, "samples": scene.cycles.samples,
        "renderer": {"engine": scene.render.engine, "device": selection["backend"], "adapter": selection["device"],
                     "blender": bpy.app.version_string, "viewTransform": scene.view_settings.view_transform,
                     "look": scene.view_settings.look, "exposureEV": scene.view_settings.exposure,
                     "denoise": scene.cycles.use_denoising},
    }
    if not rail:
        report["benchClearance"] = clearance
    if not job["checkOnly"]:
        progress(37, "Rendering the placed instrument")
        scene.render.filepath = job["output"]
        bpy.ops.render.render(write_still=True)
    return report


if __name__ == "__main__":
    actual = ".".join(map(str, bpy.app.version))
    if len(sys.argv) != 2 or sys.argv[1] != actual:
        sys.exit(f"BLENDER_VERSION: Loaded bpy {actual}. Check the recorded renderer version.")
    if not __debug__:
        sys.exit("The placement worker needs Python geometry assertions enabled.")
    measured = place(json.load(sys.stdin))
    print("PLACEMENT " + json.dumps(measured, allow_nan=False), flush=True)
