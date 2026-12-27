"""Build one observatory. Lights are resolved by the same model as the viewer."""
import json
from pathlib import Path
import sys
import time
import bpy
from . import instrument, reading, room, lighting, evidence
from .workshop import FOCAL, HORIZON, WIDTH, HEIGHT, EYE, materials, emittance


def camera(s):
    d=bpy.data.cameras.new('Fixed 36 mm gate')
    d.lens=36*FOCAL/WIDTH
    d.sensor_fit='HORIZONTAL'
    d.sensor_width=36
    d.shift_y=(HORIZON-HEIGHT*.5)/WIDTH
    d.clip_start,d.clip_end=1,150000
    o=bpy.data.objects.new('Reading desk',d)
    bpy.context.scene.collection.objects.link(o)
    o.location=EYE
    s.camera=o
    return o


def bloom(s):
    graph=bpy.data.node_groups.new('Optical bloom','CompositorNodeTree')
    s.compositing_node_group=graph
    graph.interface.new_socket(name='Image', in_out='OUTPUT',socket_type='NodeSocketColor')
    render=graph.nodes.new('CompositorNodeRLayers')
    render.location=(-300,0)
    node=graph.nodes.new('CompositorNodeGlare')
    node.inputs['Type'].default_value='Fog Glow'
    node.inputs['Quality'].default_value='High'
    node.inputs['Threshold'].default_value=1.6
    node.inputs['Size'].default_value=.67
    node.inputs['Strength'].default_value=.32
    out=graph.nodes.new('NodeGroupOutput')
    out.location=(300,0)
    graph.links.new(render.outputs[0],node.inputs[0])
    graph.links.new(node.outputs[0],out.inputs[0])


def prepare(job):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.unit_settings.system='METRIC'
    s.unit_settings.scale_length=.001
    s.unit_settings.length_unit='MILLIMETERS'
    s.render.engine='CYCLES'
    s.cycles.seed=23
    s.cycles.use_animated_seed=False
    s.cycles.samples=job['samples']
    s.cycles.max_bounces=6
    s.cycles.glossy_bounces=3
    s.cycles.diffuse_bounces=2
    s.cycles.transmission_bounces=5
    s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=False
    s.cycles.sample_clamp_indirect=7
    s.render.threads_mode='FIXED'
    s.render.threads=8
    s.render.resolution_percentage=100
    s.render.resolution_x=job['width']
    s.render.resolution_y=job['width']*9//16
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=1
    camera(s)
    bloom(s)
    m=materials()
    m['bulb']=emittance('Reading light',(1,.41,.105),0)
    instrument.build(m)
    reading.build(m)
    room.build(m)
    bpy.context.view_layer.update()
    return s,m


def run(job):
    start=time.monotonic()
    if bpy.app.version[:2] != (5,2):
        raise RuntimeError('The observatory uses the Blender 5.2 compositor. Check the renderer setup.')
    s,m=prepare(job)
    if not job.get('check'):
        sky=lighting.build(m,job)
    bpy.context.view_layer.update()
    print('Star Glass',len(s.objects),'objects in',round(time.monotonic()-start,2),'s')
    results={'renderer':bpy.app.version_string,'fixed':evidence.measure(s)}
    if not job.get('check'):
        s.render.filepath=str(Path(job['output']).resolve())
        bpy.ops.render.render(write_still=True)
        if job.get('blend'):
            from .editable import save
            results['packed']=save(s,sky,job,results['fixed'])
    print('OBSERVATORY '+json.dumps(results))
    print('Elapsed',round(time.monotonic()-start,2))


if __name__=='__main__':
    run(json.load(sys.stdin))
