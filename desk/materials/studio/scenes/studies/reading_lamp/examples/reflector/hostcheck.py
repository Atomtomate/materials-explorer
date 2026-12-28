"""Compare the release call, before lighting, with the matched research setup.

Fresh Blender rooms only, no rendering or disk writes. No patched functions.
Read meshes, transforms, mechanical registration, lamp shader inputs and
connections, evaluated optical values and the actual ray after assembly.
"""
import argparse
from hashlib import sha256
import json
import subprocess
from types import SimpleNamespace
import bpy
import numpy as np
from scenes.trial import build,instrument,lighting,reading,room,workshop as w
from scenes.studies.reading_lamp import render
from scenes.studies.reading_lamp.examples.fitting import switch
from . import verify
from .parts import pilot,proof,turn


CASES={'dawn':('dawn','part',0),'night':('night','part',0),
       'raised':('night','beam',-12),'atlas':('night','beam',0),
       'lowered':('night','beam',12),'dark':('dark','beam',0)}


def assemble(builder,stage,gate,angle):
    if stage=='dawn':
        js="""const m=require('./scenes/model.js');
            console.log(JSON.stringify(m.resolve(m.create('06:15','off')).rig));"""
        rig=json.loads(subprocess.check_output(['node','-e',js]))
    else:
        rig=switch.job('off' if stage=='dark' else 'on')
    width=1440 if gate=='beam' else 1664
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.unit_settings.system='METRIC'
    s.unit_settings.scale_length=.001
    s.unit_settings.length_unit='MILLIMETERS'
    s.render.engine='CYCLES'
    s.render.resolution_percentage=100
    s.render.resolution_x=width
    s.render.resolution_y=width*9//16
    build.camera(s)
    if gate=='beam':
        render.frame(s,'beam',width)
    build.bloom(s)
    m=w.materials()
    m['bulb']=w.emittance('Reading light',(1,.41,.105),0)
    instrument.build(m)
    with w.section('03 · Writing table'):
        reading.table(m)
        reading.optics(m)
        reading.cup(m)
        root=builder.build(m,{'angleDeg':angle}) if angle else builder.build(m)
    with w.section('04 · Atlas'):
        reading.atlas(m)
    room.build(m)
    bpy.context.view_layer.update()
    lighting.build(m,{'rig':rig,'width':width})
    if gate=='beam':
        builder.aim_light(root,s.objects['Reading lamp'])
    bpy.context.view_layer.update()
    if gate=='part':
        factor,rect=proof.VIEWS[gate]
        pilot.rig.register(s,{'factor':factor,'rect':rect})
    bpy.context.view_layer.update()
    return s,root


def shader(material,graph):
    # Ignore datablock suffixes created when the other furniture is
    # allocated in a different order. Check actual node operations, links,
    # attributes, directions and unlinked numbers including driven strength.
    tree=material.evaluated_get(graph).node_tree
    if tree is None:
        return tuple(material.diffuse_color)
    nodes=list(tree.nodes)
    index={node:i for i,node in enumerate(nodes)}
    properties=('operation','distribution','direction_type','axis','attribute_name',
                'noise_dimensions','wave_type','bands_direction','rings_direction',
                'blend_type','data_type','use_clamp','clamp_factor','interpolation_type',
                'gradient_type','vector_type','space','is_active_output','mute')
    def term(socket):
        value=getattr(socket,'default_value',None)
        if value is None or isinstance(value,(int,float,str)):
            return value
        if isinstance(value,bpy.types.ID):
            return value.bl_rna.identifier
        return tuple(value)
    record=[]
    for node in nodes:
        params=[(key,getattr(node,key)) for key in properties if hasattr(node,key)]
        if hasattr(node,'color_ramp'):
            ramp=node.color_ramp
            params.append((ramp.interpolation,[(p.position,tuple(p.color)) for p in ramp.elements]))
        ports=[(s.identifier,None if s.is_linked else term(s)) for s in node.inputs]
        if node.type in ('VALUE','RGB'):
            ports.extend((s.identifier,term(s)) for s in node.outputs)
        record.append((node.type,params,ports))
    links=sorted((index[t.from_node],t.from_socket.identifier,index[t.to_node],t.to_socket.identifier)
                 for t in tree.links)
    return sha256(repr((record,links)).encode()).hexdigest()


def measure(scene,root,stage):
    power=pilot.audit(scene,root,stage)
    ray=pilot.rig.central_ray(scene)
    graph=bpy.context.evaluated_depsgraph_get()
    parts=turn.parts(root)
    assert len(parts)==75
    geometry={k:verify.fingerprint(p,graph) for k,p in parts.items()}
    materials={slot.material for p in parts.values() for slot in p.material_slots}
    hashes={m:shader(m,graph) for m in materials}
    inputs={k:[hashes[t.material] for t in p.material_slots] for k,p in parts.items()}
    return pilot.rig.snapshot(scene),power,ray,geometry,inputs


def check(builder,case):
    stage,gate,angle=CASES[case]
    print(case,'building',builder.CHOICE,'before lighting',flush=True)
    direct=measure(*assemble(builder,stage,gate,angle),stage)
    from .parts import inspect_pass as replay
    args=SimpleNamespace(settings=builder.resolve({'angleDeg':angle}),threads=1,
                         samples=32 if gate=='beam' else 28,width=1120,deep=False)
    print(case,'replaying the research setup',flush=True)
    scene,root,info=replay.setup(stage,gate,builder.CHOICE,args)
    fixture,power,ray,geometry,inputs=measure(scene,root,stage)
    assert fixture==direct[0]==info['fixture']
    assert power==direct[1]
    if gate=='beam':
        assert ray==info['beam'],'A new part intercepts the intended beam'
    assert ray['page']==direct[2]['page']
    for k in ('hitMm','originMm','lens','panelW'):
        np.testing.assert_allclose(ray[k],direct[2][k],atol=.0002,rtol=0)
    for k in sorted(geometry):
        assert geometry[k]==direct[3][k],('geometry',k)
        assert inputs[k]==direct[4][k],('shader inputs',k)
    print('Matched',case,'75 evaluated parts and material slot inputs,',
          power['values'],ray['page'],np.round(ray['hitMm'],4),flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--trial')
    ap.add_argument('cases',nargs='+',choices=tuple(CASES))
    opts=ap.parse_args()
    assert __debug__,'Use standard Python without -O'
    model=verify.current(opts.trial)
    for case in opts.cases:
        check(model,case)
