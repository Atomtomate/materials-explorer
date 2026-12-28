"""Print four optically separated test cells in one Cycles exposure."""
import argparse
import json
from pathlib import Path
import time

import bpy
import cycles_device

from . import module as t, clock, study

CASES = ('pump', 'cut', 'five', 'minute')
PITCH = .78
OFFSET = .04875  # 1/16 of a cell to the right of centre


def array(s):
    t.build(s, 'field')
    base = list(s.objects)
    cells = {}
    for i, tag in enumerate(CASES):
        x, z = (i%2-.5)*PITCH, (.5-i//2)*PITCH
        for src in base:
            ob = src.copy()
            s.collection.objects.link(ob)
            ob.location = (x+OFFSET, 0, z)
            ob.rotation_euler.z = 0
            if src.name == t.PREFIX+'Wind rose':
                ob.data = src.data.copy()
                cells[tag] = clock.apply_mask(ob, tag)
    for src in base:
        bpy.data.objects.remove(src, do_unlink=True)
    # Black walls parallel to camera rays. Both ends are open to the same
    # viewing world. Rays between different cells must cross a wall.
    wall = bpy.data.materials.new('Timing · Optical black')
    wall.use_nodes = True
    b = wall.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (0,0,0,1)
    b.inputs['Specular IOR Level'].default_value = 0
    for v in (-PITCH, 0., PITCH):
        for axis in (0,2):
            data = bpy.data.meshes.new('Timing · Septum')
            corners = [(v, y, z) for y,z in [(-.56,-PITCH),(.56,-PITCH),(.56,PITCH),(-.56,PITCH)]]
            if axis == 2:
                corners = [(z,y,x) for x,y,z in corners]
            data.from_pydata(corners, [], [(0,1,2,3)])
            data.materials.append(wall)
            study.place(s, data, (0,0,0))
    return cells


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--dest', type=Path, default=study.DEFAULT)
    cli.add_argument('--width', type=int, default=480)
    cli.add_argument('--samples', type=int, default=24)
    args = cli.parse_args()
    assert args.width%16 == 0
    dest = args.dest.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    r, c = s.render, s.cycles
    r.engine = 'CYCLES'
    device = cycles_device.configure(s)
    r.threads_mode, r.threads = 'FIXED', 4
    r.resolution_x = r.resolution_y = 2*args.width
    r.resolution_percentage = 100
    c.seed, c.samples = 171, args.samples
    c.use_denoising, c.use_adaptive_sampling = False, False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 10, 3, 5, 8
    c.sample_clamp_direct, c.sample_clamp_indirect = 0, 0
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = 0
    s.world = bpy.data.worlds.new('Timing · Viewing light')
    sky = (.026,.055,.12)
    s.world.use_nodes = True
    s.world.node_tree.nodes.get('Background').inputs['Color'].default_value = (*sky,1)
    s['tideMood'], s['tideStar'] = 'night', True
    cells = array(s)
    camera = bpy.data.cameras.new('Timing · Orthographic')
    camera.type, camera.ortho_scale = 'ORTHO', PITCH*2
    s.camera = study.place(s, camera, (0,-2,0))
    s.camera.rotation_euler.x = 1.5707963267948966
    s.view_layers[0].use_pass_emit = True
    study.output(s, dest, 'array')
    g = s.compositing_node_group
    emit = g.nodes.new('CompositorNodeOutputFile')
    emit.directory, emit.file_name = str(dest), 'emit'
    emit.format.file_format, emit.format.color_depth, emit.format.exr_codec = 'OPEN_EXR_MULTILAYER', '32', 'NONE'
    emit.file_output_items.new('RGBA', 'Linear')
    render = next(node for node in g.nodes if node.bl_idname == 'CompositorNodeRLayers')
    socket = next(o for o in render.outputs if o.enabled and o.name in ('Emit','Emission'))
    g.links.new(socket, emit.inputs['Linear'])
    start = time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Render cancelled')
    sources = (Path(__file__), Path(t.__file__), Path(study.__file__), Path(clock.__file__))
    record = dict(cells=cells, width=args.width, pitch=PITCH, offset=OFFSET, samples=c.samples,
                  seed=c.seed, version=bpy.app.version_string, device=device, sky=sky,
                  seconds=round(time.monotonic()-start,3), source={p.name:study.digest(p) for p in sources},
                  files={f:study.digest(dest/f) for f in ('array.png','array.exr','emit.exr')})
    (dest/'array.json').write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
    print('Four cells printed in', record['seconds'], 's including queue')


if __name__ == '__main__':
    main()
