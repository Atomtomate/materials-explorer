"""Run in Studio with python -m cycles_device scenes/tide_gate/bench/city-check.py.

Optional --crop writes one small dawn plate to the out-of-tree render cache.
"""
import json
from math import atan, cos, radians, sin
from pathlib import Path
import sys
import time

import bpy
from mathutils import Vector

import cycles_device
from scenes.tide_gate import city


CACHE = Path("D:/Constellate-render-cache/TideGate/city")
CAMERA = Vector((0, -3.4, 1.64))


def project(point):
    """Approximate print registration on the 1672 by 941 reference painting."""
    x, y, z = Vector(point)-CAMERA
    tilt = atan(.012)
    scale = (1672*32/36)/(y*cos(tilt)+z*sin(tilt))
    return [round(836+x*scale), round(470.5-(z*cos(tilt)-y*sin(tilt))*scale)]


def crop(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.use_border = True
    scene.render.use_crop_to_border = True
    scene.render.border_min_x, scene.render.border_max_x = .25, .625
    scene.render.border_min_y, scene.render.border_max_y = .43, .993
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    sky = bpy.data.worlds.new("Sky")
    if not sky.node_tree:
        sky.use_nodes = True
    sky.node_tree.nodes["Background"].inputs["Color"].default_value = (.17, .30, .56, 1)
    scene.world = sky
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    scene.collection.objects.link(cam)
    cam.location = CAMERA
    cam.rotation_euler = (Vector((0, 15, 1.8608))-CAMERA).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 32
    cam.data.sensor_width, cam.data.sensor_fit = 36, "HORIZONTAL"
    cam.data.clip_end = 300
    scene.camera = cam
    lamp = bpy.data.lights.new("Sun", "SUN")
    lamp.color, lamp.energy, lamp.angle = (1, .68, .385), 4.8, radians(.65)
    source = bpy.data.objects.new("Sun", lamp)
    scene.collection.objects.link(source)
    a, e = radians(25), radians(8.2)
    aim = Vector((sin(a)*cos(e), cos(a)*cos(e), sin(e)))
    source.rotation_euler = aim.to_track_quat("Z", "Y").to_euler()
    scene.render.filepath = str(CACHE / "dawn.png")
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)


def check(scene, state):
    started = time.monotonic()
    report = city.build(scene, state)
    bpy.context.view_layer.update()
    report["buildSeconds"] = round(time.monotonic()-started, 3)
    objects = list(scene.collection.all_objects)
    assert scene.world is None and scene.camera is None
    assert all(obj.type == "MESH" for obj in objects)
    assert all(not obj.data.validate() for obj in objects)
    assert len(objects) == (6 if state == "field" else 5)
    assert all(material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value == 0
               for material in bpy.data.materials if material.name.startswith("City • "))
    left, right = [], []
    for obj in objects:
        for point in obj.data.vertices:
            x, y, z = point.co
            ratio = x/y
            (left if ratio < .30 else right).append(ratio)
        # A long edge would evade a vertex-only sector test.
        side = [p.co.x/p.co.y < .30 for p in obj.data.vertices]
        assert all(side[e.vertices[0]] == side[e.vertices[1]] for e in obj.data.edges)
    report["emptySector"] = [round(max(left), 4), round(min(right), 4)]
    assert max(left) < .22 and min(right) > .39, report
    dg = bpy.context.evaluated_depsgraph_get()

    def clear(point):
        ray = Vector(point)-CAMERA
        return not scene.ray_cast(dg, CAMERA, ray.normalized(), distance=ray.length)[0]

    assert all(clear(p) for p in ((34.5, 123, 10.5), (68.4, 194, 11.5)))
    arch = [(x, 21.98, z) for x in (-3.82, -3.47, -2.91, -1.92, -.96, -.2, -.11)
            for z in (3.17, 4, 5.2, 6.03)]
    assert all(map(clear, arch)), [p for p in arch if not clear(p)]
    for x in (-3.38, -1.92, -.46):
        for z in (3.4, 4.65, 5.61):
            hit, p, *_ = scene.ray_cast(dg, (x, 22.29, z), (0, 1, 0), distance=.18)
            assert hit and abs(p.y-22.35) < .001, (x, z, p)
    report["printPixels"] = {
        "mainDome": project((-7.24, 40.55, 14.48)),
        "smallDome": project((-4.12, 35.1, 9.899)),
        "clock": project((-3.152, 44.426, 11.43)),
        "clockFinial": project((-2.71, 45.4, 16.106)),
        "walk": project((10.1, 65, 9)),
        "lip": project((-1.92, 21.6, 4)),
    }
    roots = []
    for x, y, z, scale in city._PINES:
        heights = []
        for obj in objects:
            if "pines" in obj.name:
                continue
            hit, p, *_ = obj.ray_cast((x, y, 20), (0, 0, -1))
            if hit:
                heights.append(p.z)
        assert heights and z-max(heights) < .084*scale, (x, y, z, heights)
        roots.append(round(z-max(heights), 3))
    report["treeBaseMinusGround"] = roots
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    chosen = cycles_device.configure(s)
    state = "control" if "--control" in sys.argv else "field"
    checked = check(s, state)
    checked["adapter"] = chosen
    CACHE.mkdir(exist_ok=True, parents=True)
    (CACHE / f"{state}.json").write_text(json.dumps(checked, indent=2), encoding="utf-8")
    if "--crop" in sys.argv:
        crop(s)

