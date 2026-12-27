"""Recreate native atlas proofs in .work/study-atlas, one Cycles job at a time."""
import argparse
import json
import time
from pathlib import Path
import subprocess

import bpy
from mathutils import Vector
from PIL import Image

from scenes.trial import build, lighting, reading, workshop

OUT = Path('.work/study-atlas')
VIEWS = {
    # local target, camera offset, horizontal span at focus (mm), height / width
    'spread': ((0, 25, 4), (-58, 796, 422), 452, .747),
    'binding': ((-53, 17, 137), (-72, 81, 264), 213, .488),
    'whole': ((0, -21, 64), (-143, 412, 799), 510, .80),
    'proof': ((0, 26, 1), (0, 1060, 1), 418, .798),
    'paper': ((-100, 34, 0), (26, 277, 155), 137, .75),
    'corner': ((-134, 30, -94), (34, 271, 102), 107, .72),
    'lift': ((137, 27, 119), (62, 53, 162), 128, .59),
    'hinge': ((10, 14, 151), (-22, 23, 142), 78, .655),
    'joint': ((-18, 6, 148), (34, 24, 75), 33, .71),
    'head': ((1, 16, -142), (-28, 12, -136), 65, .66),
    'lip': ((-125, 23, 141), (-18, 30, 129), 65, .674),
    'tips': ((155, 28, 138), (68, 34, 128), 56.5, .653),
    'fibre': ((-121, 35.28, 142.8), (7.6, 22, 32), 13.6, .586),
    'paperlight': ((-108, 34, 107), (-14, 89, 134), 151, .686),
    'fold': ((0, 19, 146), (22, 38, 196), 90, .64),
    'room': None,
}


def frame(s, key, width):
    cam = s.camera
    if key == 'room':
        # The trial's own gate, with a tighter render border. No change of lens.
        r = s.render
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x = .495, .965
        r.border_min_y, r.border_max_y = .037, .373
        return
    target, offset, span, aspect = VIEWS[key]
    angle = workshop.tilt(10)
    radius = angle @ Vector(offset)
    cam.location = reading.BOOK + angle @ Vector(target) + radius
    # World Z is the depth axis, so use the book's right edge to orient the gate.
    from mathutils import Matrix
    z = radius.normalized()
    y = z.cross(angle @ workshop.RIGHT).normalized()
    if key == 'head':
        y = -y
    x = y.cross(z)
    cam.rotation_euler = Matrix((x, y, z)).transposed().to_euler()
    cam.data.lens = 36 * radius.length / span
    cam.data.shift_y = 0
    s.render.resolution_y = round(width * aspect)


def desk(job):
    """Local bench for close-ups. The desk, props and room rig are unchanged."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = .001
    scene.render.engine = 'CYCLES'
    scene.cycles.seed = 23
    scene.cycles.samples = job['samples']
    scene.cycles.max_bounces = 6
    scene.cycles.glossy_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.transmission_bounces = 5
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.sample_clamp_indirect = 7
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 2
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = job['width']
    scene.render.resolution_y = job['width'] * 9 // 16
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = 1
    build.camera(scene)
    build.bloom(scene)
    m = workshop.materials()
    m['bulb'] = workshop.emittance('Reading light', (1, .41, .105), 0)
    with workshop.section('03 · Writing table'):
        reading.table(m)
        reading.optics(m)
        reading.cup(m)
        reading.lamp(m)
    return scene, m


def proof(args):
    start = time.monotonic()
    room = json.loads(subprocess.check_output([
        'node', '-e', "const m=require('./scenes/model.js');console.log(JSON.stringify("
        "m.resolve(m.create(process.argv[1], process.argv[2]))))", args.time, args.lamp
    ]))
    width = round(args.width / .47) if args.view == 'room' else args.width
    job = dict(width=width, samples=args.samples, rig=room['rig'])
    scene, m = desk(job) if args.desk else build.prepare(job)
    if args.desk and args.original:
        reading.atlas(m)
    if not args.original:
        from . import study
        # Discard only the disposable in-memory trial volume, before lighting.
        if not args.desk:
            collection = bpy.data.collections['04 · Atlas']
            for obj in list(collection.objects):
                bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.collections.remove(collection)
        with workshop.section('04 · Atlas'):
            payload = args.file.read_text(encoding='utf-8-sig') if args.file else args.settings
            settings = json.loads(payload)
            if not isinstance(settings, dict):
                raise ValueError('The atlas JSON must be an object')
            root = study.make(m, settings, step=4 if args.coarse else 1,
                              study_stock=not args.previous_stock, show_ends=not (args.matte or args.clean),
                              detailed=not args.previous_hide)
            bpy.context.view_layer.update()
            graph = bpy.context.evaluated_depsgraph_get()
            triangles = {}
            for child in root.children:
                obj = child.evaluated_get(graph)
                mesh = obj.to_mesh()
                try:
                    triangles[child['partId']] = len(mesh.loop_triangles)
                finally:
                    obj.to_mesh_clear()
            print('Evaluated triangles',sum(triangles.values()),json.dumps(triangles,sort_keys=True),flush=True)
            if args.opaque:
                # Disable only diffuse transmission in the two Thin Wall leaves.
                for child in root.children:
                    if child['partId'].startswith('sheet.'):
                        tree = child.active_material.node_tree
                        weight = tree.nodes['Principled BSDF'].inputs['Subsurface Weight']
                        tree.links.remove(weight.links[0])
                        weight.default_value = 0
                print('No diffuse transmission',flush=True)
            if args.matte:
                # Geometry proof under the same rig. Remove ink, paper variation,
                # relief and colour differences between individual leaves.
                dull = workshop.solid('Atlas · Unprinted matte',(.66,.53,.36),0,.87)
                for child in root.children:
                    if child['slotId'] in ('print','paperEdge'):
                        child.active_material = dull
                print('Plain matte stock',flush=True)
            if args.flat_stock:
                # Replace only the procedural paper map by its own channel
                # means. Keep roll, ink, light, knots and mesh entirely fixed.
                import numpy as np
                for obj in root.children:
                    if not obj['partId'].startswith('sheet.'):
                        continue
                    img = obj.active_material.node_tree.nodes['Rag formation'].image
                    rgba = np.empty((len(img.pixels)//4,4), dtype='f')
                    img.pixels.foreach_get(rgba.ravel())
                    rgba[:] = rgba.mean(axis=0, dtype='d')
                    img.pixels.foreach_set(rgba.ravel())
                    img.update()
                print('Constant paper field control', flush=True)
            if args.control:
                # Local image only. Keep the final stock, UV, geometry, material,
                # camera, rig, sample count and seed for the ink-weight control.
                import numpy as np
                from . import plates
                verso, = [o for o in root.children if o['partId'] == 'sheet.left']
                tex, = [n for n in verso.active_material.node_tree.nodes
                        if n.type == 'TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB']
                data = np.asarray(plates.control().convert('RGBA'))[::-1].astype('f')
                data *= 1 / 255
                tex.image.pixels.foreach_set(data.ravel())
                tex.image.update()
                print('Light constellation control', flush=True)
            print(root['settings'], flush=True)
    lighting.build(m, job)
    frame(scene, args.view, width)
    scene.render.threads = args.threads
    bpy.context.view_layer.update()
    OUT.mkdir(parents=True, exist_ok=True)
    path = (OUT / args.name).resolve()
    if path.parent != OUT.resolve() or path.suffix:
        raise ValueError('Use a filename stem in the study scratch directory')
    png = path.with_suffix('.png')
    scene.render.filepath = str(png)
    print('Prepared', len(scene.objects), 'objects in', round(time.monotonic()-start, 1), 's', flush=True)
    bpy.ops.render.render(write_still=True)
    with Image.open(png) as im:
        im.save(path.with_suffix('.webp'), quality=93, method=6)
    print(path, room['frame'], args.view, bpy.app.version_string)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--view', choices=VIEWS, default='spread')
    p.add_argument('--time', default='06:15')
    p.add_argument('--lamp', default='auto', choices=('auto', 'on', 'off'))
    design = p.add_mutually_exclusive_group()
    design.add_argument('--settings', default='{}')
    design.add_argument('--file', type=Path, help='JSON from the offline editor')
    design.add_argument('--original', action='store_true')
    design.add_argument('--control', action='store_true', help='earlier star shapes and link width only')
    design.add_argument('--flat-stock', action='store_true', help='average the three formation channels')
    design.add_argument('--previous-stock', action='store_true', help='earlier stock and shader on identical geometry')
    design.add_argument('--previous-hide', action='store_true', help='earlier leather on identical geometry')
    design.add_argument('--coarse', action='store_true', help='coarser sample spacing for leaves only')
    design.add_argument('--opaque', action='store_true', help='turn off thin paper scattering')
    p.add_argument('--matte', action='store_true', help='one unprinted opaque matte on all leaves')
    p.add_argument('--clean', action='store_true', help='omit the exposed short paper and silk fibres')
    p.add_argument('--desk', action='store_true', help='isolate the writing table, props and lights')
    p.add_argument('--width', type=int, default=1280)
    p.add_argument('--samples', type=int, default=12)
    p.add_argument('--threads', type=int, choices=range(1, 5), default=2)
    proof(p.parse_args())
