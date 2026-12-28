"""Use the actual precision instrument in the original 06:15 room.

A vacant recess and a lifted numeral are deliberately unassembled controls.
Only the optional transverse section removes stock. Nothing is saved to the
source .blend. All camera coordinates and inputs are recorded with each image.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import radians
import bpy
import numpy as np
from mathutils import Matrix
from PIL import Image
from scenes.studies.star_glass.study import ZERO,AXIS,CENTER,START
from ... import render
from .. import compare
from .geometry import Z

WORK=compare.WORK
AXIAL=Z
LIFT=.180
N=Matrix.Rotation(radians(START+40),3,AXIS)@ZERO
T=AXIS.cross(N)
ROOM=('dial','joint','whole','room','glance')
GATES=('reading','seat','cut','arch')+ROOM
ATTACHED=('aligned','fired')


def frame(s,view,width):
    # The 40 spans about 6.85 mm before projection. Keep both loops intact.
    target=CENTER+166.272*N+AXIAL*AXIS-.072*T
    if view=='reading':
        span=9.30
        eye=(N+.285*AXIS+1.113*T).normalized()
    elif view=='seat':
        target=CENTER+166.28*N+AXIAL*AXIS+.556*T
        span=2.60
        eye=(N+.094*AXIS+1.727*T).normalized()
    elif view=='arch':
        # The same section, pulled back until the arch of 0 is visible.
        target=CENTER+166.05*N+(AXIAL+.79)*AXIS+1.82*T
        span=4.75
        eye=(.714*N-.603*AXIS-.416*T).normalized()
    else:
        target=CENTER+166.125*N+(AXIAL+.211)*AXIS+.562*T
        span=2.16
        eye=(.574*N-.841*AXIS+.165*T).normalized()
    right=AXIS.cross(eye).normalized()
    if view in ('cut','arch'):
        right=(T-T.dot(eye)*eye).normalized()
    distance=102.
    c=s.camera
    c.location=target+distance*eye
    c.rotation_euler=Matrix((right,eye.cross(right),eye)).transposed().to_euler()
    c.data.shift_x=c.data.shift_y=0
    c.data.lens=c.data.sensor_width*distance/span
    s.render.resolution_x,s.render.resolution_y=width,width*2//3
    return span


def record(scene,choice,view,span):
    prefs=bpy.context.preferences.addons['cycles'].preferences
    active=[[d.type,d.name] for d in prefs.devices if d.use and d.type==choice['backend']]
    print('Active device',scene.cycles.device,active,flush=True)
    if scene.cycles.device=='GPU' and not active:
        raise RuntimeError('No matching GPU enabled in Cycles')
    c=scene.camera
    rig=sha256(json.dumps(json.loads(scene['lightRig']),sort_keys=True).encode()).hexdigest()
    return dict(backend=choice['backend'],device=scene.cycles.device,active=active,
            renderer=bpy.app.version_string,rig=rig,clock='06:15',lamp='off',
            view=view,seed=scene.cycles.seed,samples=scene.cycles.samples,
            denoise=scene.cycles.use_denoising,exposure=scene.view_settings.exposure,
            look=scene.view_settings.look,transform=scene.view_settings.view_transform,
            transmission=scene.cycles.transmission_bounces,glossy=scene.cycles.glossy_bounces,
            bounces=scene.cycles.max_bounces,clamp=scene.cycles.sample_clamp_indirect,
            resolution=[scene.render.resolution_x,scene.render.resolution_y],
            sensor=c.data.sensor_width,shift=[c.data.shift_x,c.data.shift_y],
            focal=c.data.lens,matrix=[list(x) for x in c.matrix_world],guard=0,
            fieldMm=span,sliceZ=AXIAL,assembly='precision')


def expose(s,name,data):
    print('Rendering',name,flush=True)
    margin=data['guard']
    s.render.filepath=str(WORK/(name+('-guard' if margin else '')+'.png'))
    bpy.ops.render.render(write_still=True)
    with Image.open(s.render.filepath) as raw:
        frame=raw.convert('RGB')
        assert list(frame.size)==data['resolution']
        if margin:
            frame=frame.crop((margin,margin,frame.width-margin,frame.height-margin))
            frame.save(WORK/(name+'.png'))
        data['rgb']=sha256(frame.tobytes()).hexdigest()
    (WORK/(name+'.json')).write_text(json.dumps(data,indent=2),encoding='utf-8')
    print('Saved',name,flush=True)


def execute(view,cases,samples,width):
    s,root,parts,choice=compare.setup('precision')
    assert sum(parts.values())==2301640
    obj={o['pieceId']:o for o in root.children_recursive if 'pieceId' in o}
    number=obj['equator.number40']
    assert len(number.data.vertices)==2113
    s.cycles.samples=samples
    s.render.threads_mode='FIXED'
    s.render.threads=2
    s.render.use_persistent_data=False
    if len(cases)>1 and any(x in ATTACHED for x in cases):
        raise ValueError('Render each joint construction in a fresh worker.')
    if cases[0] in ATTACHED:
        from .fired import bind
        bind(obj,cases[0]=='fired')
    span=None
    margin=0
    if view in ROOM:
        margin=render.view_camera(s,root,view)
        width=s.render.resolution_x-2*margin
    else:
        span=frame(s,view,width)
    old=number.matrix_world.copy()
    if view in ('cut','arch'):
        from .section import section
        section(obj)
    bpy.context.view_layer.update()
    fixed=record(s,choice,view,span)
    for case in cases:
        number.hide_render=case=='empty'
        travel=LIFT if case=='lifted' else 0.
        number.matrix_world=Matrix.Translation(travel*N)@old if travel else old
        bpy.context.view_layer.update()
        assert fixed==record(s,choice,view,span)
        data=dict(fixed,stage=case,visible=not number.hide_render,outwardMm=travel,guard=margin)
        name=f'joint-{view}-{case}-{width}-{samples}'
        expose(s,name,data)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('view',choices=GATES)
    parser.add_argument('cases',nargs='+',choices=('empty','seated','lifted')+ATTACHED)
    parser.add_argument('--samples',type=int)
    parser.add_argument('--width',type=int,default=1188)
    args=parser.parse_args()
    if args.samples is None:
        args.samples=render.SAMPLES.get(args.view,64)
    if args.samples<1 or args.width%3 or args.width<240:
        parser.error('Choose a width divisible by three and a positive sample count.')
    execute(args.view,args.cases,args.samples,args.width)
