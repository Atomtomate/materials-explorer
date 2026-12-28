"""Print paired studies. Launch at studio via python -B -u -m concepts.transport.bench.run OUTPUT CASE [...]"""
import argparse
import hashlib
import json
from pathlib import Path
import time
import bpy
from cycles_device import configure
from . import dial, star, air, weather

RIGS = (dial,star,air,weather)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compositor(scene, dest, tag, bloom=False):
    layer = scene.view_layers[0]
    layer.cycles.denoising_store_passes = True
    layer.update_render_passes()
    bpy.context.view_layer.update()
    g = bpy.data.node_groups.new('Reading and print','CompositorNodeTree')
    scene.compositing_node_group = g
    g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    end = g.nodes.new('NodeGroupOutput')
    render = g.nodes.new('CompositorNodeRLayers')
    render.scene,render.layer = scene,layer.name
    layer.update_render_passes()
    bpy.context.view_layer.update()
    # Read the untouched Combined pass. Display finishing never enters the meter.
    raw = g.nodes.new('CompositorNodeOutputFile')
    raw.directory,raw.file_name = str(dest),tag
    raw.format.file_format = 'OPEN_EXR_MULTILAYER'
    raw.format.color_depth = '32'
    raw.format.exr_codec = 'NONE'
    raw.file_output_items.new('RGBA','Linear')
    g.links.new(render.outputs['Image'],raw.inputs['Linear'])
    clean = g.nodes.new('CompositorNodeDenoise')
    for src,key in [('Image','Image'),('Denoising Albedo','Albedo'),('Denoising Normal','Normal')]:
        assert render.outputs[src].enabled
        g.links.new(render.outputs[src],clean.inputs[key])
    g.links.new(clean.outputs['Image'],end.inputs[0])
    if bloom:
        glare = g.nodes.new('CompositorNodeGlare')
        glare.inputs['Type'].default_value = 'Bloom'
        glare.inputs['Quality'].default_value = 'High'
        glare.inputs['Size'].default_value = .51
        glare.inputs['Strength'].default_value = .32
        glare.inputs['Threshold'].default_value = 1.65
        g.links.new(clean.outputs['Image'],glare.inputs['Image'])
        print_ = g.nodes.new('CompositorNodeOutputFile')
        print_.directory,print_.file_name = str(dest),tag+'-'
        print_.format.media_type = 'IMAGE'
        print_.format.file_format = 'PNG'
        print_.format.color_mode,print_.format.color_depth = 'RGB','16'
        print_.file_output_items.new('RGBA','halo')
        g.links.new(glare.outputs['Image'],print_.inputs[0])


def prepare(width, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    r,c = s.render,s.cycles
    r.engine = 'CYCLES'
    r.resolution_x,r.resolution_y,r.resolution_percentage = width,width*9//16,100
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode,r.image_settings.color_depth = 'RGB','16'
    r.threads_mode,r.threads,r.compositor_device = 'FIXED',6,'CPU'
    c.seed,c.samples,c.use_adaptive_sampling,c.use_denoising = 173,samples,False,False
    c.denoiser,c.denoising_use_gpu = 'OPENIMAGEDENOISE',False
    c.max_bounces,c.diffuse_bounces,c.glossy_bounces,c.transmission_bounces = 14,3,6,12
    c.transparent_max_bounces,c.volume_bounces,c.volume_biased = 16,6,False
    c.sample_clamp_direct,c.sample_clamp_indirect = 0,0
    s.world = bpy.data.worlds.new('Optical black')
    s.world.color = (.002,.003,.006)
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = 0
    return s


def make(rig, tag, dest, width, samples, pinned, replace=False, seed=173):
    meta = dest/(tag+'.json')
    png,raw = (dest/(tag+suffix) for suffix in ('.png','.exr'))
    if not replace and any(p.exists() for p in (meta,png,raw,dest/(tag+'-halo.png'))):
        raise FileExistsError('Use a fresh destination or pass --replace for existing results')
    s = prepare(width,samples)
    s.cycles.seed = seed
    device = configure(s,pinned['backend'] if pinned else None)
    if pinned and device['device'] != pinned['device']:
        raise RuntimeError('Device changed within the series')
    params = rig.build(s,tag)
    halo = bool(params.get('bloom'))
    compositor(s,dest,tag,halo)
    s.render.filepath = str(png)
    sources = (Path(__file__),Path(__file__).with_name('table.py'),Path(rig.__file__))
    source = {p.name:digest(p) for p in sources}
    start = time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Render cancelled')
    files = [raw,png]
    if halo:
        files.append(dest/(tag+'-halo.png'))
    record = dict(tag=tag, parameters=params, device=device,
                  version=bpy.app.version_string, size=[width,s.render.resolution_y],
                  seed=s.cycles.seed, samples=samples, exposure=s.view_settings.exposure,
                  volumeBounces=s.cycles.volume_bounces, seconds=round(time.monotonic()-start,3),
                  source=source,
                  files={p.name:digest(p) for p in files})
    meta.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    print('Printed',tag,record['seconds'],'s including any queue time',flush=True)
    return device


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    cases = {tag:mod for mod in RIGS for tag in mod.CASES}
    assert len(cases)==sum(len(mod.CASES) for mod in RIGS)
    parser.add_argument('dest',type=Path)
    parser.add_argument('tags',nargs='+',choices=list(cases)+['all'])
    parser.add_argument('--width',type=int,default=1280)
    parser.add_argument('--samples',type=int,default=96)
    parser.add_argument('--seed',type=int,default=173)
    parser.add_argument('--replace',action='store_true')
    args = parser.parse_args()
    if 'all' in args.tags and len(args.tags)>1:
        parser.error('Choose all or a list of individual cases')
    if args.width%16 or args.width<320 or args.samples<1:
        parser.error('Choose a multiple of 16 at least 320 pixels wide and a positive sample count')
    args.dest = args.dest.resolve()
    args.dest.mkdir(exist_ok=True,parents=True)
    pinned = None
    for tag in (list(cases) if args.tags==['all'] else args.tags):
        pinned = make(cases[tag],tag,args.dest,args.width,args.samples,pinned,args.replace,args.seed)


if __name__ == '__main__':
    run()
