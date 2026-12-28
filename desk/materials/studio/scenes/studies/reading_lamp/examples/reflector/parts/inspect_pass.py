"""A transverse polishing pass in the verified fitting camera. Standard Cycles queue.

The same gate, sky, reading rig and colour transform as the earlier
pilots. For beam measurements the neutral plate is resolved first and
the light groups are attached only after all geometry has been made.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import monotonic
import bpy
import cycles_device
from . import proof,dressed as study
from .proof import VIEWS,OUTPUT,audit,compare,rig,meter


def builder():
    files=proof.builder()['files']
    for stem in ('aperture','drawn','sheet','glaze','turning','camber','edge','press','pearl','polish','cloth','dressed'):
        path=Path(__file__).with_name(stem+'.py')
        files[path.name]=sha256(path.read_text(encoding='utf8').encode()).hexdigest()
    data=''.join(v+'  '+k+chr(10) for k,v in sorted(files.items()))
    return dict(files=files,sha256=sha256(data.encode()).hexdigest())


def setup(stage,gate,version,args):
    s,root,info=proof.setup(stage,gate,'fitting',args)
    study.apply(root,version)
    bpy.context.view_layer.update()
    assert info['fixture']==rig.snapshot(s)
    geometry=audit(s,root,stage)
    graph=bpy.context.evaluated_depsgraph_get()
    shade=next(p for p in root.children_recursive if p.get('partId')=='shade').evaluated_get(graph)
    shade.data.calc_loop_triangles()
    geometry['shadeTriangles']=len(shade.data.loop_triangles)
    info.update(version=version,variant=study.TRIALS[version],sources=builder(),geometry=geometry)
    return s,root,info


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
