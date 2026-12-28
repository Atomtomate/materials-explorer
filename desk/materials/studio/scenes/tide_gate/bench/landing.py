"""Direct routes from sample points along the back of the landing."""
from argparse import ArgumentParser,Namespace
from pathlib import Path
from collections import Counter
import json
from math import pi
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .. import expose
from ..quay import A,B,Z,HEAD
from ..dust import module as locker
from . import bracket


V=-3.29


def hosts(s,tree,names,stride):
    plants=s.objects['T0 · Spray garden'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    garden=BVHTree.FromPolygons([plants.matrix_world@v.co for v in plants.data.vertices],
                              [list(p.vertices) for p in plants.data.polygons])
    for xy,name,p,n in bracket.samples(s,tree,names,stride):
        if name=='planting':
            _,_,i,dist=garden.find_nearest(p)
            assert dist<.0001
            mat=plants.data.materials[plants.data.polygons[i].material_index].name
            name='bloom' if mat.endswith(('Marguerite','pollen')) else 'leaves'
        yield name,p,n


def direct(p,n,point,direction,tree):
    d=point-p
    length=d.length
    q=d/length
    theta=(n.dot(q) if n is not None else 1.)
    angle=-direction.dot(q)
    if theta<=0. or angle<=0.:
        return 0.
    if tree.ray_cast(p+.00015*q,q,length-.00021)[0] is not None:
        return 0.
    return theta*angle/(pi*length*length)


def setup(stride):
    args=Namespace(view='inlet',width=1024,seed=1827,samples=1,bounces=4,ev=0.,lamps=['all'],groups=True,
                   without=['air','sky','water','city','ferry','cascade','port','gardens'],control=[],
                   fit=['octant','kite','cartridge'],fittings=['pivots','meridians','valve','stand','reader','cleat'],
                   craft=['sockets','wick','rain','bracket','footlight','petals'])
    s,record=expose.assemble(args,'night')
    bracket.IGNORE.add(locker.PREFIX+locker.MOTES)
    tree,names=bracket.make_tree(s)
    target=list(hosts(s,tree,names,stride))
    lint=[Vector(locker.world(pos)) for pos,*_ in locker.layout()]
    return s,record,tree,target,lint


def land(x,z):
    return HEAD+x*A+V*B+z*Z


def run(ns):
    s,r,tree,target,lint=setup(ns.stride)
    tags=np.asarray([name for name,_,_ in target])
    groups=sorted(set(tags))
    print(Counter(tags),'lint',len(lint))
    out=dict(plane=V,count=Counter(tags),lint=len(lint),cases=[],source=r['source'])
    for k in range(-19,20):
        x=k*.25
        for h in range(1,17):
            z=h*.25
            spot=land(x,z)
            see=sum(direct(p,None,spot,B,tree)>0 for p in lint)
            tile=dict(x=x,z=z,lint=see,world=list(spot),light={})
            v=np.asarray([direct(p,n,spot,B,tree) for _,p,n in target])
            for group in groups:
                value=v[tags==group]
                tile['light'][group]=dict(mean=float(value.mean()),on=int((value>0.).sum()),
                            p50=float(np.median(value)),p95=float(np.quantile(value,.95)))
            out['cases'].append(tile)
    print('Best placement by mean response with no lint hits')
    for name in groups:
        vals=sorted([(t['light'][name]['mean'],t['x'],t['z']) for t in out['cases'] if not t['lint']])
        print(name,[(round(v,5),x,z) for v,x,z in vals[-3:]])
    ns.dest.parent.mkdir(parents=True,exist_ok=True)
    ns.dest.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('dest',type=Path)
    p.add_argument('--stride',type=int,default=5)
    run(p.parse_args())
