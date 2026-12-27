"""Reproduce the two bench key gains without placing or sampling the cuff.

Run with python -m library.trial.bench_meter from the studio. Use --measure to
print a new baseline after a deliberate lighting change. Neither mode edits it.
"""
import argparse
import json
from math import pi
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import studio
from library.components.host_qa import bvh
from library.trial import bench_light, window
from library.trial.render import configure


WORK = Path(__file__).resolve().parents[2] / '.work' / 'bench'
VALUES = {'scene.host': 'cuff'}
SIZE = 64


def check_clearance(scene):
    """Keep the four emitter rectangles clear of the sash and shelf contents."""
    graph = bpy.context.evaluated_depsgraph_get()
    panels = {}
    for light in (o for o in scene.objects if o.type == 'LIGHT'):
        assert light.data.shape == 'RECTANGLE'
        w, h = light.data.size / 2, light.data.size_y / 2
        corners = [light.matrix_world @ Vector((x, y, 0))
                   for x, y in ((-w, -h), (-w, h), (w, h), (w, -h))]
        panels[light.name] = BVHTree.FromPolygons(corners, [(0, 1, 2, 3)])
    assert len(panels) == 4
    for obj in scene.objects:
        if obj.type in {'MESH', 'CURVE'}:
            mesh = bvh(obj.evaluated_get(graph))
            for name, panel in panels.items():
                assert not mesh.overlap(panel), (obj.name, name)


def fixture(light):
    studio.start('new')
    window.build(VALUES)
    record = bench_light.build(VALUES, light)
    scene = bpy.context.scene
    check_clearance(scene)
    card = record['greyCard']
    configure(scene, {'width': SIZE, 'output': 'card.exr', 'seed': card['seed'],
                      'samples': card['samples']})
    scene.cycles.use_denoising = False
    scene.render.resolution_y = SIZE
    scene.render.image_settings.file_format = 'OPEN_EXR'
    scene.render.image_settings.color_depth = '32'

    mat = bpy.data.materials.new('18% Lambert')
    if not mat.node_tree:
        mat.use_nodes = True
    diffuse = mat.node_tree.nodes.new('ShaderNodeBsdfDiffuse')
    diffuse.inputs['Color'].default_value = (card['albedo'],)*3 + (1,)
    diffuse.inputs['Roughness'].default_value = 0
    mat.node_tree.links.new(diffuse.outputs[0], mat.node_tree.nodes['Material Output'].inputs['Surface'])
    x, y, z = card['centerMm']
    width, depth = card['sizeMm']
    studio.box('Meter', (x, y-.5, z), (width, 1, depth), mat)
    lens = bpy.data.cameras.new('Meter lens')
    lens.type = 'ORTHO'
    lens.ortho_scale = width
    camera = bpy.data.objects.new('Meter camera', lens)
    scene.collection.objects.link(camera)
    camera.location = x, y+316, z
    camera.rotation_euler.x = -pi/2
    scene.camera = camera
    return scene, scene.objects[record['name']], record


def read(scene, name):
    path = WORK / ('card-' + name + '.exr')
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(str(path), check_existing=False)
    try:
        pixels = np.empty(SIZE*SIZE*4, np.float32)
        image.pixels.foreach_get(pixels)
        crop = pixels.reshape(SIZE, SIZE, 4)[8:-8, 8:-8, :3]
        rgb = crop.mean(axis=(0, 1), dtype=np.float64)
        assert np.isfinite(rgb).all() and (rgb > 0).all(), (name, rgb)
        return rgb.tolist(), float(rgb @ [.2126, .7152, .0722])
    finally:
        bpy.data.images.remove(image)


def measure(recalibrate):
    WORK.mkdir(exist_ok=True, parents=True)
    results = {}
    for light in ('left', 'right'):
        scene, key, record = fixture(light)
        installed = key.data.energy
        assert abs(installed/record['nominalPowerW']-record['gain']) < 1e-6
        assert abs(scene.view_settings.exposure-record['exposureEV']) < 1e-6
        np.testing.assert_allclose(key.matrix_world.col[2][:3], record['direction'], atol=1e-6)
        if light == 'left':
            fixed = record['fillLights'], record['ambient']
            reference = record
            key.data.energy = 0
            _, fill = read(scene, 'fill')
        else:
            assert fixed == (record['fillLights'], record['ambient'])
            for field in ('targetMm', 'sizeMm', 'shape', 'kelvin', 'nominalPowerW', 'elevationDeg'):
                assert record[field] == reference[field], field
            assert record['azimuthDeg'] == -reference['azimuthDeg'] > 0
        key.data.energy = record['nominalPowerW']
        rgb, raw = read(scene, light + '-raw')
        assert 0 < fill < raw
        # Match only the movable key's contribution. Fills and exposure stay fixed.
        if light == 'left':
            assert installed == record['nominalPowerW']
            gain, matched = 1., raw
        else:
            gain = round((results['left']['Y']-fill)/(raw-fill), 8)
            key.data.energy = record['nominalPowerW'] * gain if recalibrate else installed
            rgb, matched = read(scene, light)
        scene.cycles.max_bounces = 0
        _, direct = read(scene, light + '-direct')
        results[light] = dict(gain=gain, rawY=round(raw, 8), fillY=round(fill, 8),
                              Y=round(matched, 8), rgb=[round(v, 8) for v in rgb],
                              directY=round(direct, 8), bounceY=round(matched-direct, 8))
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--measure', action='store_true', help='Skip comparison with the saved baseline')
    args = parser.parse_args()
    result = measure(args.measure)
    print(json.dumps(result, indent=2))
    error = abs(result['right']['Y']/result['left']['Y'] - 1)
    print(f'Grey card difference {error:.4%} in scene-linear luminance')
    assert error <= .005
    if not args.measure:
        for side, data in result.items():
            for field, measured in data.items():
                np.testing.assert_allclose(measured, bench_light.METER[side][field],
                                           rtol=.005, atol=.00005, err_msg=side+' '+field)
