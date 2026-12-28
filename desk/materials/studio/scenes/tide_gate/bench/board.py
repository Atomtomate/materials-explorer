"""Sample the real two opals against the same physical receiver set as landing.py."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from . import bracket,landing
from .. import clockwork,expose
from ..quay import B
from ..paint import palette


def points(o,idx,n=512,seed=1827):
    """Jittered CDF of world triangle area, then uniform within the face."""
    rng=np.random.default_rng(seed+idx)
    faces=[p for p in o.data.polygons if p.material_index==idx]
    assert all(len(p.vertices)==3 and (o.matrix_world.to_3x3()@p.normal).dot(B)>.99999 for p in faces)
    c=np.cumsum([p.area for p in faces])
    w=c[-1]/n
    for i in np.searchsorted(c,(np.arange(n)+rng.random(n))*w):
        a,b,d=[o.matrix_world@o.data.vertices[j].co for j in faces[i].vertices]
        u,v=rng.random(2)
        yield a+(b-a)*((1.-v)*u**.5)+(d-a)*(v*u**.5)


def main(args):
    s,record,_,target,lint=landing.setup(args.stride)
    fixture=clockwork.build(s,palette())
    bpy.context.view_layer.update()
    assert fixture['lit']
    opal=s.objects[fixture['faces']]
    bracket.IGNORE.add(opal.name)
    tree,names=bracket.make_tree(s)
    groups=Counter(tag for tag,p,n in target)
    rays=0
    print(groups)
    total=np.zeros(len(target))
    out=dict(build=fixture,count=groups,seed=args.seed,samples=args.n,lint=len(lint),cases=[])
    for idx,colour in enumerate(fixture['colours']):
        spots=list(points(opal,idx,args.n,args.seed))
        y=float(np.dot([.2126,.7152,.0722],colour))
        areaStrength=y*fixture['areas'][idx]*fixture['power'][idx]
        def eye(view):
            pos,target_view,lens=expose.VIEWS[view]
            e=Vector(pos)
            w=(Vector(target_view)-e).normalized()
            right=w.cross(Vector((0,0,1))).normalized()
            up=right.cross(w)
            def inside(ray):
                bound=w.dot(ray)*18/lens
                return abs(right.dot(ray))<bound and abs(up.dot(ray))<bound*9/16
            return sum(inside(q-e) and landing.direct(e,None,q,B,tree)>0 for q in spots)
        reaches=sum(landing.direct(p,None,q,B,tree)>0 for p in lint for q in spots)
        rays+=len(lint)*len(spots)
        vis=[eye('inlet'),eye('departure')]
        print('Opal',idx,'direct visibility',vis,'lint hits',reaches,'Y x area',areaStrength)
        assert not reaches and vis[0]==0
        flux=np.asarray([sum(landing.direct(p,n,q,B,tree) for q in spots)*areaStrength/len(spots)
                        for tag,p,n in target])
        total+=flux
        out['cases'].append(dict(index=idx,areaY=areaStrength,visible=vis,lintHits=reaches,
                                unitDiffuseY=float(flux.mean())))
    out.update(pathsToLocker=rays,results={})
    for key in groups:
        vs=total[[tag==key for tag,p,n in target]]
        out['results'][key]=dict(on=int((vs>0).sum()),mean=float(vs.mean()),
                           p50=float(np.median(vs)),p95=float(np.quantile(vs,.95)))
        print(key,out['results'][key])
    args.dest.parent.mkdir(parents=True,exist_ok=True)
    args.dest.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('dest',type=Path)
    p.add_argument('--n',type=int,default=512)
    p.add_argument('--stride',type=int,default=4)
    p.add_argument('--seed',type=int,default=1827)
    main(p.parse_args())
