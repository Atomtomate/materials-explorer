"""Blender construction tests for both opt-ins, including a forced day switch."""
import json
import bpy
import cycles_device
from . import candidate, density, depth, module
from .test import bounds, boundaries


def run(builder, mood, state, switch, backend):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    device=cycles_device.configure(s,backend)
    s['tidePilot'],s['tideMood']=switch,mood
    default=(s.world,s.camera,s.render.engine,s.cycles.samples,s.view_settings.exposure)
    record=builder.build(s,state)
    if builder is depth:
        record['sleeve']['transmittance']=density.lighten()
    json.dumps(record)
    assert record['objects']==len(s.objects)
    assert default==(s.world,s.camera,s.render.engine,s.cycles.samples,s.view_settings.exposure)
    active=mood!='day' and switch
    assert record['variant']['active']==record['pilot']==active
    assert abs(record['variant']['oldTotal']-record['variant']['newTotal'])<1e-8
    assert (record['variant']['newTotal']>0)==active
    lights=[]
    for obj in s.objects:
        for mat in obj.data.materials:
            for n in mat.node_tree.nodes:
                assert n.type!='EMISSION'
                if n.type=='BSDF_PRINCIPLED':
                    power=n.inputs['Emission Strength']
                    if power.is_linked or power.default_value>0:
                        lights.append(obj.name.removeprefix(module.PREFIX))
    assert sorted(lights)==(['Aqua arc','Oil arc','Pilot button','Rule','Warning backing'] if active else [])
    limits=bounds(s)
    if builder is candidate:
        boundaries()
    print(builder.__name__, mood, state, switch, len(lights), limits)
    return device


if __name__=='__main__':
    pinned=None
    for b in (candidate,depth):
        for args in (('night','field',True),('day','field',True),
                     ('dawn','control',False),('dawn','control',True)):
            dev=run(b,*args,pinned['backend'] if pinned else None)
            assert pinned is None or dev==pinned
            pinned=dev
    print("Both opt-ins preserve scene settings, envelope and emitter switches.")
