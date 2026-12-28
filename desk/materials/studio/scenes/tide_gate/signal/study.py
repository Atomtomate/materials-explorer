"""Isolated Cycles tests. Run via cycles_device from Studio. See README."""
import argparse
from hashlib import sha256
import json
from math import cos, radians, sin
from pathlib import Path
import time

import bpy
import cycles_device
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from . import module as t

DEFAULT = Path('D:/Constellate-render-cache/TideGate/signal')
PRIMARY = ('control', 'field', 'day', 'night', 'profile')
REPEAT = ('control2', 'field2')
CLOCK = ('rest', 'pump', 'cut', 'five', 'minute')


def place(s, data, p):
    ob = bpy.data.objects.new(data.name, data)
    s.collection.objects.link(ob)
    ob.location = p
    return ob


def setup(tag, width, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    r, c = s.render, s.cycles
    r.engine = 'CYCLES'
    device = cycles_device.configure(s)
    r.threads_mode, r.threads = 'FIXED', 4
    r.resolution_x, r.resolution_y, r.resolution_percentage = width, width, 100
    c.seed, c.samples = 241 if tag in REPEAT else 171, samples
    c.use_denoising, c.use_adaptive_sampling = False, False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 10, 3, 5, 8
    c.sample_clamp_direct, c.sample_clamp_indirect = 0, 0
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = 0
    s.world = bpy.data.worlds.new('Isolated · Blue hour')
    if tag == 'day':
        mood, sky = 'day', (.36, .51, .84)
        angle, elevation, energy, color = 132, 52, 5.2, (1, .95, .855)
    elif tag == 'night' or tag in CLOCK:
        mood, sky = 'night', (.018, .035, .085)
        angle, elevation, energy, color = 142, 35, .29, (.47, .68, 1)
    else:
        mood, sky = 'dawn', (.17, .30, .56)
        angle, elevation, energy, color = 25, 8.2, 4.8, (1, .68, .385)
    s.world.use_nodes = True
    s.world.node_tree.nodes.get('Background').inputs['Color'].default_value = (*sky, 1)
    a, e = radians(angle), radians(elevation)
    ray = Vector((sin(a)*cos(e), cos(a)*cos(e), sin(e)))
    sun = bpy.data.lights.new('Isolated · Key', 'SUN')
    sun.energy, sun.angle, sun.color = energy, radians(.65), color
    place(s, sun, ray*7).rotation_euler = (-ray).to_track_quat('-Z', 'Y').to_euler()
    s['tideMood'], s['tideStar'] = mood, True
    params = t.build(s, 'control' if tag.startswith('control') else 'field')
    if tag in CLOCK:
        from .clock import apply_mask
        params['response'] = apply_mask(s.objects[t.PREFIX+'Wind rose'], tag)
    camera = bpy.data.cameras.new('Isolated · Jetty')
    s.camera = ob = place(s, camera, (0, -3.4, 1.64))
    ob.rotation_euler = (Vector((0, 15, 1.8608))-ob.location).to_track_quat('-Z', 'Y').to_euler()
    camera.sensor_width, camera.sensor_fit = 36, 'HORIZONTAL'
    # Rescale and shift the sensor window only. Retain the oblique jetty rays.
    camera.lens = 308 if tag in CLOCK else 140
    if tag == 'profile':
        ob.location = Vector(t.CENTRE) + Vector((-2.99, -1.3, .48))
        ob.rotation_euler = (Vector(t.CENTRE)-ob.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    xy = world_to_camera_view(s, ob, Vector(t.CENTRE))
    camera.shift_x, camera.shift_y = xy.x-(.5 if tag in CLOCK else .592), xy.y-.5
    bpy.context.view_layer.update()
    params.update(sky=sky, key=[angle, elevation, energy, color], lens=camera.lens,
                  shift=[camera.shift_x, camera.shift_y])
    return s, params, device


def sites(s):
    """Test that the visible witness discs hit unmarked ivory."""
    cam = s.camera
    w = s.render.resolution_x
    xform = s.objects[t.PREFIX+'Wind rose'].matrix_world
    marks = {}
    graph = bpy.context.evaluated_depsgraph_get()
    for name, pos, label in [
            ('near', (-174, t.SCALE, 0), 'Witness'), ('far', (-224, t.SCALE, 0), 'Witness'),
            ('sky', (168, 0, 0), None), ('gap', (90, 0, 43), None)]:
        target = xform @ (Vector(pos)*.001)
        uv = world_to_camera_view(s, cam, target)
        x, y = uv.x*w, (1-uv.y)*w
        r = w*.015
        assert min(x, y, w-x, w-y) > r+1
        for i in range(int(x-r)-1, int(x+r)+2):
            for j in range(int(y-r)-1, int(y+r)+2):
                if (i+.5-x)**2 + (j+.5-y)**2 > (r+1)**2:
                    continue
                q = Vector(((i+.5)/w-.5+cam.data.shift_x, .5-(j+.5)/w+cam.data.shift_y,
                            -cam.data.lens/36))
                ray = cam.matrix_world.to_quaternion() @ q
                result = s.ray_cast(graph, cam.location, ray.normalized())
                hit = result[4]
                if label is None:
                    assert hit is None, (name, hit)
                else:
                    assert hit and hit.name == t.PREFIX+label, (name, hit)
                    assert abs((xform.inverted() @ result[1]).y - t.SCALE*.001) < 1e-5
        marks[name] = dict(mm=pos, pixel=[x, y], radius=r)
    return marks


def output(s, dest, tag):
    """Save Combined once, upstream of both CPU denoising and the glare comparison."""
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.image_settings.color_depth = '16'
    s.render.filepath = str(dest/(tag+'.png'))
    layer = s.view_layers[0]
    layer.cycles.denoising_store_passes = True
    layer.update_render_passes()
    bpy.context.view_layer.update()
    g = bpy.data.node_groups.new('Isolated · Print', 'CompositorNodeTree')
    s.compositing_node_group = g
    g.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    node, wire = g.nodes.new, g.links.new
    end = node('NodeGroupOutput')
    render = node('CompositorNodeRLayers')
    render.scene, render.layer = s, layer.name
    layer.update_render_passes()
    bpy.context.view_layer.update()
    raw = node('CompositorNodeOutputFile')
    raw.directory, raw.file_name = str(dest), tag
    raw.format.file_format, raw.format.color_depth, raw.format.exr_codec = 'OPEN_EXR_MULTILAYER', '32', 'NONE'
    raw.file_output_items.new('RGBA', 'Linear')
    wire(render.outputs['Image'], raw.inputs['Linear'])
    clean = node('CompositorNodeDenoise')
    for src, dst in [('Image','Image'), ('Denoising Albedo','Albedo'), ('Denoising Normal','Normal')]:
        wire(render.outputs[src], clean.inputs[dst])
    wire(clean.outputs['Image'], end.inputs[0])
    if tag == 'field':
        prints = node('CompositorNodeOutputFile')
        prints.directory, prints.file_name = str(dest), 'bloom-'
        prints.format.media_type = 'IMAGE'
        prints.format.file_format = 'PNG'
        prints.format.color_mode, prints.format.color_depth = 'RGB', '16'
        for name, gain in [('fine', .19), ('wide', .94)]:
            bloom = node('CompositorNodeGlare')
            for key, value in [('Type','Bloom'), ('Quality','High'), ('Size',.56),
                               ('Threshold',1.65), ('Strength',gain)]:
                bloom.inputs[key].default_value = value
            wire(clean.outputs['Image'], bloom.inputs['Image'])
            prints.file_output_items.new('RGBA', name)
            wire(bloom.outputs['Image'], prints.inputs[name])


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def run():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('tags', nargs='+', choices=PRIMARY+REPEAT+CLOCK+('all',))
    cli.add_argument('--dest', type=Path, default=DEFAULT)
    cli.add_argument('--width', type=int, default=720)
    cli.add_argument('--samples', type=int, default=64)
    args = cli.parse_args()
    dest = args.dest.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    pinned = None
    tags = PRIMARY+REPEAT+CLOCK if args.tags == ['all'] else args.tags
    for tag in tags:
        start = time.monotonic()
        s, params, device = setup(tag, args.width, args.samples)
        assert not pinned or device == pinned
        pinned = device
        if tag in REPEAT+('control', 'field', 'day', 'night'):
            params['sites'] = sites(s)
        output(s, dest, tag)
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError('Render cancelled')
        files = [tag+'.png', tag+'.exr']
        if tag == 'field':
            files += ['bloom-fine.png', 'bloom-wide.png']
        info = dict(case=tag, device=device, version=bpy.app.version_string, params=params,
                    width=args.width, seed=s.cycles.seed, samples=s.cycles.samples,
                    seconds=round(time.monotonic()-start, 3),
                    module=digest(Path(t.__file__)), study=digest(Path(__file__)),
                    files={name:digest(dest/name) for name in files})
        if tag in CLOCK:
            info['clock'] = digest(Path(__file__).with_name('clock.py'))
        (dest/(tag+'.json')).write_text(json.dumps(info, indent=2)+'\n', encoding='utf-8')
        print('Finished', tag, info['seconds'], 's including queue')


if __name__ == '__main__':
    run()
