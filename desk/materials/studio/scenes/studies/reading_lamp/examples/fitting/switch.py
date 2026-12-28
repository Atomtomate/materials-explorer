"""One midnight room, with the original on and off jobs from the mood model.

Only the beam demonstration uses this separate eye. The joint photographs
use the inspection bench. No material or light in a live room is edited.
"""
import json
import subprocess
import bpy
import numpy as np
from scenes.trial import build, instrument, lighting, reading, room, workshop as w
from scenes.studies.reading_lamp import render
from . import study


def job(state):
    assert state in ('on','off')
    cmd="""const m=require('./scenes/model.js');
        console.log(JSON.stringify(['off','on'].map(v=>m.resolve(m.create('00:00',v)).rig)));"""
    off,on=json.loads(subprocess.check_output(['node','-e',cmd]))
    assert set(off)==set(on)
    assert [k for k in off if off[k]!=on[k]]==['reading']
    a,b=off['reading'],on['reading']
    assert a['power']==a['emission']==0 and min(b['power'],b['emission'])>0
    assert a['rgb']==b['rgb']
    return off if state=='off' else on


def prepare(state,settings,width,samples,threads):
    """Match the study's beam gate and use the selected builder itself.
    Keep the sky and all non-reading lights identical between the jobs.
    """
    rig=job(state)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.unit_settings.system='METRIC'
    s.unit_settings.scale_length=.001
    s.unit_settings.length_unit='MILLIMETERS'
    s.render.engine='CYCLES'
    s.cycles.seed=23
    s.cycles.use_animated_seed=False
    s.cycles.samples=samples
    s.cycles.max_bounces=6
    s.cycles.glossy_bounces=3
    s.cycles.diffuse_bounces=2
    s.cycles.transmission_bounces=5
    s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=False
    s.cycles.sample_clamp_indirect=7
    s.render.threads_mode='FIXED'
    s.render.threads=threads
    s.render.resolution_percentage=100
    s.render.resolution_x=width
    s.render.resolution_y=width*9//16
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=1
    build.camera(s)
    render.frame(s,'beam',width)
    build.bloom(s)
    m=w.materials()
    m['bulb']=w.emittance('Reading light',(1,.41,.105),0)
    instrument.build(m)
    with w.section('03 · Writing table'):
        reading.table(m)
        reading.optics(m)
        reading.cup(m)
        root=study.build(m,settings)
    with w.section('04 · Atlas'):
        reading.atlas(m)
    room.build(m)
    bpy.context.view_layer.update()
    lighting.build(m,{'rig':rig,'width':width})
    panel=s.objects['Reading lamp']
    study.aim_light(root,panel)
    bpy.context.view_layer.update()
    parts={o['partId']:o for o in root.children_recursive if o.get('partId')}
    assert parts['bulb'].active_material==m['bulb']
    graph=bpy.context.evaluated_depsgraph_get()
    layer,=[v.material for v in parts['shade'].material_slots if 'Cream vitreous' in v.material.name]
    def power(material):
        tree=material.evaluated_get(graph).node_tree
        return float(tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value)
    emission=rig['reading']['emission']
    measured=[power(parts['bulb'].material_slots[1].material),
              power(parts['globe.neck'].active_material),power(layer),panel.data.energy]
    np.testing.assert_allclose(measured,[emission,emission,.118*emission,rig['reading']['power']],atol=.00001)
    print(state,'globe, neck, lining, panel',measured)
    return s,measured
