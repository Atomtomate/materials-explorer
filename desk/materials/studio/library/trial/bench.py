"""Cuff fit, framing and native Cycles shots. Called by composer/bench-trial.cjs."""
import json
from math import radians, tau
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector

from library.components.machining import polar
from library.scenes.worker import frame
from library.trial import bench_light, check_cuff, render


def cameras(scene, host, source, plan):
    # The editor camera rides on the same placement root. Its local view survives.
    frame(scene, source)
    original = scene.camera
    original.name = "Cuff · source orthographic"
    original.parent = host.parent
    source_matrix = original.matrix_basis.copy()
    lens = bpy.data.cameras.new("Bench lens")
    lens.type = 'PERSP'
    lens.sensor_fit = 'HORIZONTAL'
    lens.sensor_width = plan["sensorWidthMm"]
    lens.lens = lens.sensor_width * plan["distanceMm"] / plan["spanAtTargetMm"]
    lens.clip_start, lens.clip_end = 1, 30000
    lens.dof.use_dof = True
    lens.dof.focus_distance = plan["focusDistanceMm"]
    lens.dof.aperture_fstop = plan["apertureFStop"]
    lens.dof.aperture_blades = 9
    camera = bpy.data.objects.new("Bench · perspective", lens)
    scene.collection.objects.link(camera)
    camera.rotation_euler = Euler((-radians(plan["elevationDeg"]), radians(plan["yawDeg"]), 0), 'XYZ')
    offset = camera.rotation_euler.to_matrix() @ Vector((0, 0, plan["distanceMm"]))
    camera.location = Vector(plan["targetMm"]) + offset
    scene.camera = camera
    bpy.context.view_layer.update()
    assert original.data.type == 'ORTHO' and original.data.ortho_scale == source["spanMm"]
    np.testing.assert_allclose(original.matrix_local, source_matrix, atol=1e-4, rtol=0)
    return {**plan, "projection": "perspective", "originMm": list(camera.location),
            "focalLengthMm": lens.lens, "clipMm": [lens.clip_start, lens.clip_end],
            "apertureBlades": lens.dof.aperture_blades}


def measure(scene, host, gauge, xyz, support, high):
    """Project actual vertices and authored landmarks before the bare reference hides the cuff."""
    graph, cam = bpy.context.evaluated_depsgraph_get(), scene.camera
    w, h = scene.render.resolution_x, scene.render.resolution_y
    clip = cam.calc_matrix_camera(graph, x=w, y=h) @ cam.matrix_world.inverted()
    matrix = np.array([[w/2, 0, 0, w/2], [0, -h/2, 0, h/2], [0, 0, 0, 1]]) @ np.array(clip)

    def project(points):
        uvw = np.asarray(points) @ matrix[:, :3].T + matrix[:, 3]
        depth = uvw[..., 2:]
        assert depth.min() > cam.data.clip_start and depth.max() < cam.data.clip_end
        return uvw[..., :2] / depth

    xy = project(xyz)
    lo, hi = xy.min(axis=0), xy.max(axis=0)
    assert np.all(lo > 0) and np.all(hi < [w, h]), (lo, hi)
    # Check occlusion against the actual window, tools and bench. A ray can hit
    # another part of the assembly (including the crystal) before its endpoint.
    family = set(host.children_recursive)

    def first(point, extra=.01):
        delta = Vector(point) - cam.location
        return scene.ray_cast(graph, cam.location, delta.normalized(), distance=delta.length + extra)[4]

    rays = xyz[::256]
    for point in rays:
        hit = first(point, -.01)
        assert not hit or hit in family, f"Obstruction by {hit.name} at {point}"

    def dial(local):
        return gauge.matrix_world @ Vector(local)

    def ring(radius, z):
        return [project(dial((*polar(i*tau/48, radius), z))).tolist() for i in range(48)]

    # Profile radii/heights and joint positions from components/gauge.py.
    hand, = (p for p in gauge.children if p["partId"] == "hand")
    center = dial((0, 0, 8))
    pivot = hand.matrix_world.translation
    tip = hand.matrix_world @ Vector((0, 14.42, .48))
    for point in (center, pivot, tip):
        assert first(point) in family, "Gauge obscured"
        uv = world_to_camera_view(scene, cam, point)
        np.testing.assert_allclose(project(point), [w*uv.x, h*(1-uv.y)], atol=.002, rtol=0)
    marks = {i: project(dial((*polar(radians(-135 + 2.7*i), 14.74), 8.14))).tolist()
             for i in (0, 25, 50, 65, 75, 100)}
    grain = []
    if high:
        # Match the five 8 × 7 mm wood patches in composer/qa/bench-readings.cjs.
        # Keep the original three report points. The two outer measurement
        # regions are recorded separately in readings.json.
        recorded = ((-35, 48), (35, 48), (83, -48))
        for x, z in (*recorded, (-55, 48), (55, 48)):
            for dx, dz in ((0, 0), (-4, -3.5), (-4, 3.5), (4, -3.5), (4, 3.5)):
                point = [x + dx, support["topMm"], z + dz]
                hit = first(point)
                assert hit and hit.name == support["name"], (point, hit)
                pixel = project(point)
                assert np.all(pixel > 0) and np.all(pixel < [w, h]), (point, pixel)
                if dx == dz == 0 and (x, z) in recorded:
                    grain.append({"pointMm": point, "pointPx": pixel.tolist()})
    return {"boundsPx": [*lo.tolist(), *(hi - lo).tolist()], "visibilityRays": len(rays),
            "worldToPixel": matrix.tolist(), "centerPx": project(center).tolist(),
            "pivotPx": project(pivot).tolist(), "tipPx": project(tip).tolist(), "marksPx": marks,
            "facePx": ring(15.90, 8.08), "glassPx": ring(16.40, 12.65),
            "bezelPx": ring(19.64, 10.42), "wood": grain}


def run(job):
    host, gauge, xyz, measurements = check_cuff.place(job, job["placement"])
    scene = bpy.context.scene
    render.configure(scene, job)
    scene.render.use_stamp = False
    lighting = bench_light.build(job["values"], job["light"])
    assert abs(scene.view_settings.exposure - lighting["exposureEV"]) < 1e-6
    context = cameras(scene, host, job["camera"], job["plan"])
    projection = measure(scene, host, gauge, xyz, measurements["support"], job["view"] == "high")
    if job["bare"]:
        for piece in host.children_recursive:
            piece.hide_render = True
        bpy.context.view_layer.update()
    if not job["checkOnly"]:
        scene.render.filepath = job["output"]
        bpy.ops.render.render(write_still=True)
    return {**measurements, "assemblyCamera": job["camera"], "contextCamera": context,
            "lighting": lighting, "projection": projection, "reading": gauge["reading"],
            "width": scene.render.resolution_x, "height": scene.render.resolution_y,
            "samples": scene.cycles.samples, "seed": scene.cycles.seed,
            "renderer": {"engine": scene.render.engine, "device": job.get("backend", scene.cycles.device),
                         "blender": bpy.app.version_string, "viewTransform": scene.view_settings.view_transform,
                         "look": scene.view_settings.look, "denoise": scene.cycles.use_denoising}}


if __name__ == "__main__":
    print("BENCH " + json.dumps(run(json.load(sys.stdin)), allow_nan=False), flush=True)
