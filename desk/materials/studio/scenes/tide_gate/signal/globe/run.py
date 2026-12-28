"""Tight sensor windows into hatch-3. See GLOBE.md for the matched sequence."""
import argparse
import json
from pathlib import Path
import time

import bpy

from . import rig


def make(expose, tag, args, pinned):
    # Tag order is mood, cut, star switch, seed index, optional intervention.
    mood,cut,mode,index,*change = tag.split('-')
    assert index in ('1','2') and mode in ('on','off','day')
    assert (mood=='day') == (mode=='day')
    assert cut in ('old','prism','dim','paint')
    assert change in ([],['ink'],['metal'])
    seed = rig.FIRST if index=='1' else rig.SECOND
    out = args.dest
    out.mkdir(parents=True,exist_ok=True)
    file = out/(tag+'.json')
    if file.exists():
        raise FileExistsError(f'Use a new folder for {file.name}')
    sources = [Path(__file__),Path(rig.__file__),rig.ROOT/'lock.json']
    t0 = time.monotonic()
    s,record = rig.prepare(expose,mood,mode!='off',seed,args.samples,args.local,pinned)
    record['sensor'] = rig.crop(s,rig.SMALL if args.small else rig.BOX)
    record['tag'] = tag
    if cut != 'old' or change:
        from . import intervention
        sources += [Path(intervention.__file__)]
        if cut!='old':
            from .. import prism
            sources += [Path(prism.__file__)]
        record['changes'] = intervention.apply(s,cut,mode,change)
    gem = s.objects['Signal · Wind rose']
    assert gem.lightgroup=='Star'
    record['gain'] = {m.name:m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value
                      for m in gem.data.materials}
    if mode!='on':
        assert max(record['gain'].values()) == 0.
    if mood == 'day':
        assert not any(s['tide'+k] for k in expose.LIGHTS)
        assert not any(ob.data.energy for ob in s.objects if ob.type=='LIGHT' and ob.data.type!='SUN')
    record['worker'] = {p.name:rig.digest(p) for p in sources}
    # All light groups are present and enabled. Store only two of them and Combined.
    groups = ['Star','Natural']
    expose.compositor(s,out,tag,groups,False)
    s.render.filepath = str(out/(tag+'.png'))
    print('Ready',tag,'in',round(time.monotonic()-t0,2),'s',flush=True)
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Cancelled')
    record['wallIncludingQueue'] = round(time.monotonic()-t0,3)
    files = [tag+'.png',tag+'.exr']+[tag+'-'+group+'.exr' for group in groups]
    record['files'] = {name:rig.digest(out/name) for name in files}
    file.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Saved',tag,record['wallIncludingQueue'],flush=True)
    return record['device']


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('tags',nargs='+')
    cli.add_argument('--dest',type=Path,default=rig.DEST/'frames')
    cli.add_argument('--root',type=Path,default=rig.ORIGINAL)
    cli.add_argument('--samples',type=int,default=36)
    cli.add_argument('--local',action='store_true')
    cli.add_argument('--small',action='store_true')
    args=cli.parse_args()
    expose=rig.lock(args.root)
    pinned=None
    for tag in args.tags:
        pinned=make(expose,tag,args,pinned)


if __name__=='__main__':
    main()
