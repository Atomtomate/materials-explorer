"""Run from Studio via python -B -u -m cycles_device scenes/tide_gate/bench/cascade-check.py.

Append --crop to print a single 480px crop at the prescribed dawn exposure.
The two dark matte receivers stand in for the cliff and mean sea plane.
"""
import argparse
import json
from math import cos, sin, radians
from pathlib import Path
from time import perf_counter

import bmesh
import bpy
import cycles_device
from mathutils import Vector

from scenes.tide_gate import cascade


def check(state, adapter):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    device = cycles_device.configure(s, adapter['backend'] if adapter else None)
    if adapter:
        assert device['device'] == adapter['device']
    s['tideMood'] = 'day' if state == 'control' else 'dawn'
    before = (s.world, s.camera, s.render.engine, s.cycles.samples, s.view_settings.exposure)
    start = perf_counter()
    report = cascade.build(s, state)
    report['elapsed_s'] = round(perf_counter()-start, 4)
    assert before == (s.world, s.camera, s.render.engine, s.cycles.samples, s.view_settings.exposure)
    assert report['mood'] == s['tideMood']
    assert all(o.type == 'MESH' and o.name.startswith(cascade.PREFIX) for o in s.objects)
    assert len(s.objects) == report['objects'] == (3 if state == 'control' else 5)
    assert report['aeration'] == (report['drops'] > 0) == (state == 'field')
    assert all(abs(a-b)<1.e-8 for path,end in [(0,cascade.LIP),(1,cascade.IMPACT)]
               for a,b in zip(cascade._path(path),end))
    assert abs(cascade.G*cascade.FLIGHT**2/2 - cascade.HEIGHT)<1.e-6
    expected = 0
    for ob in s.objects:
        mesh = ob.data
        assert not mesh.validate(), ob.name
        bm = bmesh.new()
        try:
            bm.from_mesh(mesh)
            assert all(e.is_contiguous for e in bm.edges), ob.name
            assert min(f.calc_area() for f in bm.faces)>0, ob.name
            assert bm.calc_volume(signed=True)>0, ob.name
        finally:
            bm.free()
        for mat in mesh.materials:
            assert mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value == 0
        expected += len(mesh.polygons)
    assert expected == report['faces']
    print(json.dumps(report))
    water = s.objects[cascade.PREFIX+'Falling tongues'].data
    return device, [v.co[:] for v in water.vertices]


def crop(dest):
    s = bpy.context.scene
    for label, colour, xyz, half in (
        ('Cliff', (.079,.099,.156), (-2.35,22.75,3.04), (2.12,.36,3.14)),
        ('Sea', (.027,.107,.166), (0,20,-.125), (12,6,.125)),
    ):
        bpy.ops.mesh.primitive_cube_add(size=2, location=xyz)
        ob = bpy.context.object
        ob.name, ob.scale = label, half
        mat = bpy.data.materials.new(label)
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*colour,1)
        ob.data.materials.append(mat)
    s.world = bpy.data.worlds.new('Dawn sky')
    s.world.node_tree.nodes['Background'].inputs['Color'].default_value = (.17,.30,.56,1)
    light = bpy.data.lights.new('Sun',type='SUN')
    sun = bpy.data.objects.new('Sun',light)
    s.collection.objects.link(sun)
    az,el = radians(25), radians(8.2)
    sun.rotation_euler = (-Vector((sin(az)*cos(el),cos(az)*cos(el),sin(el)))).to_track_quat('-Z','Y').to_euler()
    light.energy,light.angle,light.color = 4.8,radians(.65),(1,.68,.385)
    data = bpy.data.cameras.new('Inlet')
    cam = bpy.data.objects.new('Inlet',data)
    s.collection.objects.link(cam)
    cam.location = (0,-3.4,1.64)
    cam.rotation_euler = (Vector((0,15,1.8608))-cam.location).to_track_quat('-Z','Y').to_euler()
    data.lens, data.sensor_width, data.sensor_fit = 32,36,'HORIZONTAL'
    s.camera = cam
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = 0
    s.cycles.samples, s.cycles.use_denoising = 24,True
    s.cycles.max_bounces,s.cycles.transmission_bounces = 10,8
    r = s.render
    r.resolution_x,r.resolution_y,r.resolution_percentage = 1920,1080,100
    r.use_border,r.use_crop_to_border = True,True
    r.border_min_x,r.border_max_x = 590/1920,1070/1920
    r.border_min_y,r.border_max_y = 359/1080,839/1080
    dest.parent.mkdir(parents=True,exist_ok=True)
    r.filepath = str(dest)
    r.image_settings.file_format = 'PNG'
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--crop',type=Path)
    request = args.parse_args()
    pinned, clear = check('control',None)
    _, aerated = check('field',pinned)
    assert clear == aerated
    print(len(aerated),'matched vertices in the free fall')
    if request.crop:
        crop(request.crop)

