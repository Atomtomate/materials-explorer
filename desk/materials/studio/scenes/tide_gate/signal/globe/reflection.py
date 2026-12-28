"""What appears over the blackened ivory? Trace the two first shell reflections."""
import argparse
from collections import Counter
import json
from pathlib import Path

import bpy

from . import rig,trace


def run():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,default=rig.ORIGINAL)
    cli.add_argument('--dest',type=Path,default=rig.DEST/'rays')
    args=cli.parse_args()
    args.dest.mkdir(parents=True,exist_ok=True)
    s,r=rig.prepare(rig.lock(args.root),'night')
    bpy.context.view_layer.update()
    assert r['objects']==230 and r['faces']==684770
    eye=trace.Sensor(s)
    tree=trace.Tree(s)
    dg=bpy.context.evaluated_depsgraph_get()
    tr=s.objects[trace.ROSE].matrix_world
    def subject(o,d):
        p=tr @ (o+d*.00005)
        v=(tr.to_3x3() @ d).normalized()
        ok,q,_,index,obj,_=s.ray_cast(dg,p,v,distance=1.5)
        if not ok:
            return 'open'
        if obj.name.endswith('Oil reader'):
            slot=obj.data.polygons[index].material_index
            return obj.data.materials[slot].name
        return obj.name
    def paths(x,y):
        d=eye.ray(x,y)
        q=tree.through(eye.o,d)
        assert q.exit
        # Branch 1. Reflect straight off the outer window.
        direct=subject(q.entry.p,d.reflect(q.entry.n))
        # Branch 2. Enter the glass, reflect off the inner interface and
        # emerge through the outer window again.
        back=q.dirGlass.reflect(q.exit.n)
        nxt=tree.first(q.exit.p+trace.EPS*back,back)
        assert nxt.obj==trace.SHELL
        out=trace.refract(back,nxt.n,1.52)
        second=subject(nxt.p,out) if out else 'TIR'
        return direct,second
    sets={}
    for scale in (1,2):
        data=[]
        mask=[Counter(),Counter()]
        for y in range(486//scale,530//scale):
            for x in range(374//scale,416//scale):
                px,py=(x+.5)*scale,(y+.5)*scale
                direct,second=paths(px,py)
                inside=(px-395)**2+(py-508)**2<36
                if inside:
                    mask[0][direct]+=1
                    mask[1][second]+=1
                data.append([x,y,int(inside),int(direct.endswith('Warm reading light')),
                             int(second.endswith('Warm reading light'))])
        print('Parent width',2048//scale,mask,flush=True)
        for k in (3,4):
            assert sum(a[k] for a in data)>0
        sets[2048//scale]=dict(inputs=mask,rows=data)
    args.dest.joinpath('mirror.json').write_text(json.dumps(dict(
        device=r['device'],fixture=rig.digest(rig.ROOT/'lock.json'),worker=rig.digest(__file__),
        columns=['x','y','inside','outer','inner'],grids=sets),ensure_ascii=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    run()
