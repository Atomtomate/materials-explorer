"""One queued exposure at a time with an optional native linear meter.

The scene and the meter share one exposure. The incoming rays, area
sources and original room output pass are never changed by the meter.
"""
import argparse
from hashlib import sha256
import json
from time import monotonic

import bpy
import cycles_device
from scenes.studies.reading_lamp.examples.fitting import switch
from . import meter,spin as study
from .pilot import OUTPUT,WINDOWS,rig,trial,underside,audit
from pathlib import Path


def builder():
    files={}
    for stem in ('__init__','study','bowl','bulb','finish','turn','dome','tooling','source','outer','models',
                 'ablation','blank','meridian','scoop','milk','hand','planish','spin'):
        path=Path(__file__).with_name(stem+'.py')
        files[path.name]=sha256(path.read_text(encoding='utf8').encode()).hexdigest()
    data=''.join(v+'  '+k+chr(10) for k,v in sorted(files.items()))
    return dict(files=files,sha256=sha256(data.encode()).hexdigest())

VIEWS={**WINDOWS,'crown':(18,[1407,349,80,48]),'flare':(18,[1433,351,80,60]),'lens':(18,[1390,390,80,55]),'return':(24,[1356,392,53,35])}


def setup(stage,gate,version,args):
    if gate=='beam':
        state={'night':'on','dark':'off'}[stage]
        s,_=switch.prepare(state,args.settings,1440,args.samples,args.threads)
        root=s.objects['Reading lamp · pedestal']
    else:
        s,root=rig.Stage().prepare(stage,1664,args)
        trial.apply(root,'revised')
    study.apply(root,version)
    if args.deep:
        # Diagnostic only. Hold sampling, light power, indirect clamp, scene,
        # denoising and the original optical transform fixed.
        s.cycles.max_bounces=16
        s.cycles.diffuse_bounces=8
        s.cycles.glossy_bounces=8
        s.cycles.transmission_bounces=12
    bpy.context.view_layer.update()
    geometry=audit(s,root,stage)
    if gate=='under':
        underside(s,args.width)
    if gate in ('under','beam'):
        w,h=s.render.resolution_x,s.render.resolution_y
        factor,rect=None,None
        reg={'paddingLTRB':[0]*4,'maxErrorPx':0}
    else:
        factor,rect=VIEWS[gate]
        reg=rig.register(s,{'factor':factor,'rect':rect})
        w,h=rect[2]*factor,rect[3]*factor
    bpy.context.view_layer.update()
    info=dict(width=w,height=h,registration=reg,samples=args.samples,
              angle=args.settings['angleDeg'],seed=s.cycles.seed,
              denoise=s.cycles.use_denoising,blender=bpy.app.version_string,engine=s.render.engine,
              view=s.view_settings.view_transform,look=s.view_settings.look,ev=s.view_settings.exposure,
              fixture=rig.snapshot(s),settings=args.settings,version=version,
              variant=study.TRIALS[version],sources=builder(),geometry=geometry,
              factor=factor,rect=rect,adaptive=s.cycles.use_adaptive_sampling,
              bounces=[s.cycles.max_bounces,s.cycles.diffuse_bounces,s.cycles.glossy_bounces,
                       s.cycles.transmission_bounces],clamp=s.cycles.sample_clamp_indirect)
    graph=bpy.context.evaluated_depsgraph_get()
    shade=next(p for p in root.children_recursive if p.get('partId')=='shade').evaluated_get(graph)
    shade.data.calc_loop_triangles()
    info['geometry']['shadeTriangles']=len(shade.data.loop_triangles)
    if gate=='beam':
        info['beam']=rig.central_ray(s)
    return s,root,info


def compare(info,path):
    ctrl=json.loads(path.read_text())
    for k in ('width','height','registration','seed','denoise','engine','view','look','ev','fixture'):
        assert ctrl[k]==info[k],k
    if info.get('device'):
        assert ctrl['device']==info['device']
    print('Matched',path.name,flush=True)


def shot(spec,args,pinned):
    start=monotonic()
    stage,gate,version=spec.split(':')
    assert all(v.replace('-','').isalnum() for v in (stage,gate,version))
    assert gate in VIEWS or gate in ('under','beam')
    assert stage in (('night','dark') if gate=='beam' else ('dawn','night'))
    if version not in study.TRIALS:
        raise ValueError(version)
    name=('-'.join([args.tag,stage,gate,version])).lstrip('-')
    base=OUTPUT/name
    print('START',name,flush=True)
    if not args.check and any(base.with_suffix(x).exists() for x in ('.png','.json')):
        raise FileExistsError('Keep existing evidence. Use a fresh --tag')
    s,root,info=setup(stage,gate,version,args)
    selected=None if args.check else cycles_device.configure(s,pinned['backend'] if pinned else None)
    if pinned and selected!=pinned:
        raise RuntimeError('Inconsistent device')
    info.update(name=name,device=selected,mode=s.cycles.device)
    print('Built',round(monotonic()-start,1),'s',info['width'],info['height'],s.cycles.device,
          info['geometry'],flush=True)
    if gate in ('whole','part','bulb','macro') and args.settings==study.DEFAULTS:
        saved=rig.OUTPUT/(stage+'-'+gate+'-revised.json')
        if saved.exists():
            compare(info,saved)
    if gate=='beam' and info['angle'] in (-12,0,12):
        label={-12:'raised',0:'atlas',12:'lowered'}[info['angle']]
        token=label+('off' if stage=='dark' else '')
        saved=rig.OUTPUT/('motion-'+token+'-revised.json')
        if saved.exists():
            compare(info,saved)
    paths={}
    if args.linear or gate=='beam':
        rootpath=OUTPUT.parent/'linear'/name
        if not args.check and (rootpath/'Clean.exr').exists():
            raise FileExistsError('Keep existing linear measurement')
        paths=meter.connect(s,root,rootpath,groups=gate=='beam')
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
    record=base.with_suffix('.json')
    info['display']=meter.display(base.with_suffix('.png'),info)
    record.write_text(json.dumps(info,indent=2)+chr(10))
    if paths:
        info['linear']=meter.read(paths,info)
        info['floatSHA256']={k:sha256(p.read_bytes()).hexdigest() for k,p in paths.items()}
        record.write_text(json.dumps(info,indent=2)+chr(10))
        print('Measured',list(paths),list(info['linear']['Clean']),flush=True)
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
    parser.add_argument('--deep',action='store_true',help='Diagnostic 16/8/8/12 bounce limits')
    parser.add_argument('--linear',action='store_true',help='Record pre-bloom illumination and post-bloom signal')
    args=parser.parse_args()
    args.settings=study.resolve({'angleDeg':args.angle})
    if args.tag and not args.tag.replace('-','').isalnum():
        parser.error('Invalid tag')
    if args.deep and not args.tag:
        parser.error('Use a distinct tag for the deep-ray check')
    if args.angle and not args.tag:
        parser.error('Use a distinct tag for each posed trial')
    assert __debug__ and args.samples>0
    OUTPUT.mkdir(exist_ok=True,parents=True)
    hardware=None
    for job in args.jobs:
        hardware=shot(job,args,hardware)


if __name__=='__main__':
    main()
