"""All auxiliary circuits off, an isolated jewel and a black ivory control.

The slate exposure keeps the full circuit list. It changes only one diffuse
albedo. The other cases change only the list passed into the frozen assembler.
"""
import argparse
from pathlib import Path
from types import SimpleNamespace

from . import rig,run


def prepare(expose,category):
    assert category in ('dark','alone','slate')
    def assemble(args,mood,pinned):
        args.lamps={'alone':['Star'],'dark':['off'],'slate':['all']}[category]
        s,r=expose.assemble(args,mood,pinned)
        if category=='slate':
            assert all(r['lights'].values())
            m=s.objects['Signal · Witness'].data.materials[0]
            assert m.name=='Signal · Ivory' and m.users==1
            node=next(p for p in m.node_tree.nodes if p.type=='BSDF_DIFFUSE')
            r['formerIvory']=list(node.inputs['Color'].default_value[:3])
            node.inputs['Color'].default_value=(0.,0.,0.,1.)
            r['ivory']=list(node.inputs['Color'].default_value[:3])
        else:
            assert all(v==(category=='alone' and k=='Star') for k,v in r['lights'].items())
            assert not any(ob.data.energy for ob in s.objects if ob.type=='LIGHT' and ob.data.type!='SUN')
            assert not r['parts']['fluids']['pilot']
        r.update(circuitTest=category,circuitWorker=rig.digest(__file__))
        return s,r
    return SimpleNamespace(assemble=assemble,compositor=expose.compositor,LIGHTS=expose.LIGHTS,
                           TOPICS=expose.TOPICS,FABRIC=expose.FABRIC)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('tags',nargs='+')
    cli.add_argument('--root',type=Path,default=rig.ORIGINAL)
    cli.add_argument('--dest',type=Path,default=rig.DEST/'circuits')
    args=cli.parse_args()
    expose=rig.lock(args.root)
    device=None
    for case in args.tags:
        tag,category=case.rsplit('-',1)
        assert tag.split('-')[2]==('off' if category=='dark' else 'on')
        params=SimpleNamespace(dest=args.dest/category,small=False,local=False,samples=36)
        device=run.make(prepare(expose,category),tag,params,device)


if __name__=='__main__':
    main()
