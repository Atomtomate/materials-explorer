"""Run from Studio via python -B -u -m cycles_device scenes/tide_gate/bench/ferry-check.py [--crop]."""

import json
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy
import cycles_device
from mathutils import Vector

from scenes.tide_gate import ferry


def check():
    geometry = None
    tests = [("day", True, "field", False), ("night", False, "field", False),
             ("night", True, "field", True), ("dawn", True, "control", False),
             ("dawn", True, "field", True)]
    for mood, switch, state, expected in tests:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        device = cycles_device.configure(scene)
        scene["tideMood"] = mood
        scene["tideCabin"] = switch
        held = (scene.render.engine, scene.camera, scene.world, scene.view_settings.exposure)
        result = ferry.build(scene, state)
        assert held == (scene.render.engine, scene.camera, scene.world, scene.view_settings.exposure)
        assert len(scene.objects) == 6 and all(o.type == "MESH" for o in scene.objects)
        assert all(not o.data.validate() for o in scene.objects)
        assert all(face.area > 1e-8 for o in scene.objects for face in o.data.polygons)
        assert result["lit"] is expected
        active = [m.name for m in bpy.data.materials if m.node_tree
                  and m.node_tree.nodes.get("Principled BSDF")
                  and m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value > 0]
        assert len(active) == (3 if expected else 0), active
        assert all(m.name not in active for m in scene.objects["Tide Ferry · Spray and wake"].data.materials)
        assert all(abs(obj.location.z) < 1e-6 for obj in scene.objects)
        blade = scene.objects["Tide Ferry · Runners"].data
        assert min(v.co.z for v in blade.vertices) < -.20 < 0 < max(v.co.z for v in blade.vertices)
        sails = scene.objects["Tide Ferry · Celestial sails"].data
        assert 1.8 < max(v.co.z for v in sails.vertices) < 2
        points = [tuple(v.co) for obj in scene.objects for v in obj.data.vertices]
        if geometry is None:
            geometry = points
        assert geometry == points
        print(json.dumps({**result, "vertices": len(points), "switch": switch,
                          "active": active, "device": device}))
    return scene


def crop(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0
    world = bpy.data.worlds.new("Ferry check sky")
    if world.node_tree is None:
        world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (.17, .30, .56, 1)
    scene.world = world
    key = bpy.data.lights.new("Ferry check sun", "SUN")
    key.angle = radians(.65)
    key.color = (1, .68, .385)
    key.energy = 4.8
    sun = bpy.data.objects.new(key.name, key)
    scene.collection.objects.link(sun)
    az, el = radians(25), radians(8.2)
    sun.rotation_euler = Vector((sin(az)*cos(el), cos(az)*cos(el), sin(el))).to_track_quat("Z", "Y").to_euler()
    camera = bpy.data.cameras.new("Ferry check gate")
    camera.lens = 32
    camera.sensor_width = 36
    camera.sensor_fit = "HORIZONTAL"
    obj = bpy.data.objects.new(camera.name, camera)
    scene.collection.objects.link(obj)
    obj.location = (0, -3.4, 1.64)
    obj.rotation_euler = (Vector((0, 15, 1.8608))-obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = obj
    # Flat, dark reflector for the mean waterline and lamp check only.
    bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 25, 0))
    plane = bpy.context.object
    mat = bpy.data.materials.new("Ferry check waterline")
    if mat.node_tree is None:
        mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (.014, .094, .14, 1)
    shader.inputs["Roughness"].default_value = .14
    shader.inputs["IOR"].default_value = 1.333
    plane.data.materials.append(mat)
    settings = scene.render
    settings.resolution_percentage = 100
    settings.resolution_x, settings.resolution_y = 2112, 1188
    settings.use_border = settings.use_crop_to_border = True
    settings.border_min_x, settings.border_max_x = 988/2112, 1468/2112
    settings.border_min_y, settings.border_max_y = 323/1188, 639/1188
    path = Path("D:/Constellate-render-cache/TideGate/ferry/dawn.png")
    path.parent.mkdir(parents=True, exist_ok=True)
    settings.filepath = str(path)
    settings.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    scene = check()
    if "--crop" in sys.argv:
        crop(scene)
