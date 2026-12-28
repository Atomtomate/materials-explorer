"""Matched 288 px subwindows at native model-4 pixel scale. One FIFO turn per frame."""
import argparse
import json
from pathlib import Path
import time

import bpy

from . import fixture
from .. import kite


def shot(expose,tag,out,device,marks=False):
    mood,form,mode,index,*opt=tag.split('-')
    assert index in ('1','2') and mode in ('day','on','off')
    assert (mood=='day')==(mode=='day') and opt in ([],['opaque'])
    file=out/(tag+'.json')
    if file.exists():
        raise FileExistsError(file)
    start=time.monotonic()
    s,r=fixture.assemble(expose,mood,mode!='off',1827 if index=='1' else 7643,device)
    fixture.settle(s,r,form,bool(opt))
    r.update(tag=tag,sensor=fixture.crop(s),worker={Path(p).name:fixture.digest(p)
        for p in (fixture.__file__,kite.__file__,__file__)})
    if marks:
        # 54 × 36 around both physical samples, with the original sensor and
        # camera intact. Binary fractions avoid an ambiguous last pixel.
        assert mood=='night'
        s.render.use_border=True
        s.render.use_crop_to_border=True
        s.render.border_min_x,s.render.border_max_x=7/32,13/32
        s.render.border_min_y,s.render.border_max_y=14/32,18/32
        r['border']=[147,170,54,36]
    groups=r['lightgroups'] if mood=='day' else ['Star','Natural']
    expose.compositor(s,out,tag,groups,False)
    s.render.filepath=str(out/(tag+'.png'))
    print('Ready',tag,flush=True)
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Cancelled')
    r['wallIncludingQueue']=round(time.monotonic()-start,3)
    files=[tag+'.png',tag+'.exr']+[tag+'-'+group+'.exr' for group in groups]
    r['files']={name:fixture.digest(out/name) for name in files}
    file.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Saved',tag,r['wallIncludingQueue'],flush=True)
    return r['device']


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('tags',nargs='+')
    cli.add_argument('--root',type=Path,default=fixture.DEST/'frozen')
    cli.add_argument('--dest',type=Path)
    cli.add_argument('--marks',action='store_true',help='Only repeat the two native measuring sites')
    args=cli.parse_args()
    if args.dest is None:
        args.dest=fixture.DEST/('marks' if args.marks else 'frames')
    args.dest.mkdir(parents=True,exist_ok=True)
    expose=fixture.lock(args.root)
    device=None
    for tag in args.tags:
        device=shot(expose,tag,args.dest,device,args.marks)


if __name__=='__main__':
    main()
