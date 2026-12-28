"""Paired native openings in exactly the second fitting's room and tone map."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic

import bpy
import cycles_device
from mathutils import Matrix,Vector as V
from scenes.studies.reading_lamp.examples.fitting import render as rig,trial
from . import study,turn

OUTPUT=rig.old.SCRATCH/'reflector'/'plates'
WINDOWS={**rig.WINDOWS,'throat':(6,[1350,377,169,80]),
         'glass':(18,[1376,394,80,40]),'small':(3,[1346,328,174,128])}
SOURCES=('study','bowl','bulb','finish','turn')


def builder():
    files={}
    for stem in SOURCES:
        path=Path(__file__).with_name(stem+'.py')
        files[path.name]=sha256(path.read_text(encoding='utf8').encode()).hexdigest()
    data=''.join(v+'  '+k+chr(10) for k,v in sorted(files.items()))
    return dict(files=files,sha256=sha256(data.encode()).hexdigest())


def underside(s,width=1120):
    """One diagnostic eye below the head. All room lighting remains fixed."""
    target=V((438,232,-69))
    offset=V((-76,-139,122))
    back=offset.normalized()
    right=V((0,1,0)).cross(back).normalized()
    c=s.camera
    c.matrix_world=Matrix((right,back.cross(right),back)).transposed().to_4x4()
    c.location=target+offset
    c.data.lens=c.data.sensor_width*offset.length/128
    c.data.shift_x=c.data.shift_y=0
    s.render.resolution_x=width
    s.render.resolution_y=round(width*.89)


def audit(s,root,stage):
    p=turn.parts(root)
    assert len(p)==len([o for o in root.children_recursive if o.get('partId')])
    panel=s.objects['Reading lamp']
    on=stage=='night'
    assert panel.data.type=='AREA' and (panel.data.energy>0)==on
    core=p['bulb'].active_material
    line,=[v.material for v in p['shade'].material_slots if v.material.name.startswith('Milk glass')]
    values={}
    for key,mat,gain in [('bulb',core,1),('shade',line,.118)]:
        strength=mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value
        assert abs(strength-(18 if on else 0)*gain)<.00001
        assert any(p[key].data.materials[f.material_index]==mat for f in p[key].data.polygons)
        values[key]=round(strength,6)
    return dict(panel=panel.data.energy,values=values,parts=len(p),
                bulb=list(p['bulb'].matrix_world.translation),
                shade=list(p['shade'].matrix_world.translation))


def shot(spec,args,pinned):
    start=monotonic()
    stage,gate,version=spec.split(':')
    assert all(v.replace('-','').isalnum() for v in (stage,gate,version))
    assert stage in ('dawn','night') and (gate in WINDOWS or gate=='under')
    if version not in study.TRIALS:
        raise ValueError(version)
    name=('-'.join([args.tag,stage,gate,version])).lstrip('-')
    base=OUTPUT/name
    print('START',name,flush=True)
    if not args.check and any(base.with_suffix(x).exists() for x in ('.png','.json')):
        raise FileExistsError('Keep existing evidence. Use a fresh --tag')
    # One clean room per exposure. All changes are local to the new lamp.
    setup=rig.Stage()
    s,root=setup.prepare(stage,1664,args)
    trial.apply(root,'revised')
    study.apply(root,version)
    bpy.context.view_layer.update()
    geometry=audit(s,root,stage)
    if gate=='under':
        underside(s,args.width)
        w,h=s.render.resolution_x,s.render.resolution_y
        factor,rect=None,None
        reg={'paddingLTRB':[0]*4,'maxErrorPx':0}
    else:
        factor,rect=WINDOWS[gate]
        reg=rig.register(s,{'factor':factor,'rect':rect})
        w,h=rect[2]*factor,rect[3]*factor
    bpy.context.view_layer.update()
    selected=None if args.check else cycles_device.configure(s,pinned['backend'] if pinned else None)
    if pinned and selected!=pinned:
        raise RuntimeError('Inconsistent device')
    info=dict(name=name,width=w,height=h,registration=reg,samples=args.samples,
              angle=setup.settings['angleDeg'],device=selected,mode=s.cycles.device,seed=s.cycles.seed,
              denoise=s.cycles.use_denoising,blender=bpy.app.version_string,engine=s.render.engine,
              view=s.view_settings.view_transform,look=s.view_settings.look,ev=s.view_settings.exposure,
              fixture=rig.snapshot(s),settings=setup.settings,version=version,
              variant=study.TRIALS[version],sources=builder(),geometry=geometry,
              factor=factor,rect=rect,adaptive=s.cycles.use_adaptive_sampling,
              bounces=[s.cycles.max_bounces,s.cycles.diffuse_bounces,s.cycles.glossy_bounces,
                       s.cycles.transmission_bounces],clamp=s.cycles.sample_clamp_indirect)
    print('Built',round(monotonic()-start,1),'s',w,h,s.cycles.device,geometry,flush=True)
    if gate in ('whole','part','bulb'):
        saved=rig.OUTPUT/(stage+'-'+gate+'-revised.json')
        if saved.exists() and args.settings==study.DEFAULTS:
            old=json.loads(saved.read_text())
            for key in ('width','height','registration','seed','denoise','engine','view','look','ev','fixture'):
                assert old[key]==info[key],key
            if selected:
                assert old['device']==selected
            print('Matched',saved.name,flush=True)
    if args.check:
        return selected
    raw=base.with_suffix('.buffer.png')
    s.render.filepath=str(raw)
    ts=monotonic()
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    info['renderSec']=round(monotonic()-ts,2)
    rig.save_pixels(raw,base.with_suffix('.png'),info)
    info['elapsed']=round(monotonic()-start,2)
    raw.unlink()
    base.with_suffix('.json').write_text(json.dumps(info,indent=2)+chr(10))
    print('DONE',name,info['elapsed'],info['renderSec'],selected,flush=True)
    return selected


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jobs',nargs='+',help='dawn:part:opal night:part:opal')
    parser.add_argument('--samples',type=int,default=28)
    parser.add_argument('--threads',type=int,default=3,choices=range(1,5))
    parser.add_argument('--width',type=int,default=1120,help='Diagnostic underside only')
    parser.add_argument('--tag',default='')
    parser.add_argument('--angle',type=float,default=0)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    args.settings=study.resolve({'angleDeg':args.angle})
    if args.tag and not args.tag.replace('-','').isalnum():
        parser.error('Invalid tag')
    if args.angle and not args.tag:
        parser.error('Use a distinct tag for each posed trial')
    assert __debug__ and args.samples>0
    OUTPUT.mkdir(exist_ok=True,parents=True)
    hardware=None
    for job in args.jobs:
        hardware=shot(job,args,hardware)


if __name__=='__main__':
    main()
