"""Direct solar sight lines from the four turned treads.

Compare the straight Cycles shadow and an ideal flat refracting surface
using the *same* receiver, source sample and solid scene. No flux, cloud,
wave normal, transmittance or indirect term enters this visibility test.
"""
from argparse import ArgumentParser,Namespace
from collections import Counter
import json
from pathlib import Path
from math import sqrt,sin,radians
import bpy
import numpy as np
from mathutils import Vector
from .. import expose
from ..water import module as water, turned
from .paths import opaque,axis
from .solar import disc

EPS=.0002
WITNESSES=('Limestone','Cobalt rim','Star rule','Dark edge','Tally marks under the tide')


def visibility(scene,record):
    # Hide every volume-only boundary and the water itself. Thin transmissive
    # solids are still counted and reported by name along with opaque ones.
    surface=record['parts']['water']['surface']
    assert scene.objects[surface]
    hidden=[]
    for obj in scene.objects:
        if obj.type!='MESH':
            continue
        if obj.hide_render or obj.name==surface or not any(opaque(m) for m in obj.data.materials):
            obj.hide_set(True)
            hidden.append(obj.name)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    def cast(p,d,distance):
        hit,where,normal,_,obj,_=scene.ray_cast(deps,p,d,distance=distance)
        if hit:
            return obj.name,where,normal
        return None,None,None
    return cast,hidden


def through(d,index):
    # Below the flat surface only the horizontal component scales by eta.
    x,y=d.x/index,d.y/index
    return Vector((x,y,sqrt(1.-x*x-y*y)))


def travel(cast,p,d,index):
    a=through(d,index)
    assert p.z<0 and a.z>0 and abs(a.length-1.)<2.e-6
    h=-p.z/a.z
    who=cast(p+EPS*a,a,h-EPS)[0]
    if who:
        return 'water',who
    who=cast(p+h*a,d,700.)[0]
    return ('air',who) if who else (None,None)


def project(cast,point):
    top=Vector(point)+Vector((0.,0.,.042))
    who,where,n=cast(top,Vector((0.,0.,-1.)),.068)
    if not who or not who.endswith(WITNESSES) or n.z<.99:
        return None,None
    if abs(where.z-point[2])>.016:
        return None,None
    return who,where


def tally(cast,key,n,m,samples,seed):
    centre=axis(key['azimuth'],key['elevation'])
    beams=list(disc(centre,key['angle'],samples))
    rng=np.random.default_rng(seed)
    grid=np.zeros((4,m,n,4),np.uint16)
    levels=[]
    for j,(edge,depth) in enumerate(turned.STAIRS):
        left,right=turned.ENDS[j]
        span=turned.BACK[j]-edge
        types,states=Counter(),Counter()
        stops=[Counter(),Counter()]
        bands=[Counter(),Counter(),Counter()]
        for v in range(m):
            for u in range(n):
                x=left+(u+rng.random())*(right-left)/n
                y=span*(v+rng.random())/m
                who,p=project(cast,turned.point(j,x,y))
                if not who:
                    continue
                types[who]+=1
                layer=(0 if who.endswith(('Cobalt rim','Star rule')) else
                       1 if who.endswith(('Tally marks under the tide','Dark edge')) else 2)
                for d in beams:
                    trace=[travel(cast,p,d,k) for k in (1.,water.IOR)]
                    for b,(where,what) in enumerate(trace):
                        if what:
                            stops[b][where+' / '+what]+=1
                    state=(1 if trace[0][1] else 0)+(2 if trace[1][1] else 0)
                    grid[j,v,u,state]+=1
                    tag=('both','onlySnell','onlyStraight','neither')[state]
                    states[tag]+=1
                    bands[layer][tag]+=1
        total=sum(states.values())
        assert total>n*m*samples*.61 and total==sum(types.values())*samples
        assert sum(stops[0].values())==states['neither']+states['onlySnell']
        assert sum(stops[1].values())==states['neither']+states['onlyStraight']
        entry=dict(depth=depth,examined=n*m,sites=types,rays=total,streams=states,
                   rate={k:round(v/total,6) for k,v in states.items()},
                   mosaic=bands[0],tally=bands[1],limestone=bands[2],
                   straightBlocked=stops[0],refractedBlocked=stops[1])
        levels.append(entry)
        print(j+1,total,entry['rate'],stops[0].most_common(3),flush=True)
    return levels,grid


def test():
    # Compare against an exactly soluble infinite wall transverse to the sun.
    for e in (8.2,37.,82.):
        d=axis(0,e)
        p=Vector((0.,0.,-.35))
        def fake(start,k,length):
            y=(.9-start.y)/k.y
            return ('wall' if 0.<y<=length and start.z+y*k.z<-.14 else None,None,None)
        for k in (1.,water.IOR):
            blocked=travel(fake,p,d,k)[1] is not None
            gold=.9*sqrt(k*k-d.y*d.y)/d.y<.21
            assert blocked==gold
        assert abs(through(d,1.).z-sin(radians(e)))<1.e-6
    assert travel(fake,p,d,1.)[1] is None


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('hour',choices=expose.vault.KEY)
    parser.add_argument('--grid',type=int,nargs=2,default=(61,23),metavar=('X','Q'))
    parser.add_argument('--samples',type=int,default=5)
    parser.add_argument('--seed',type=int,default=814)
    expose.fitting.arguments(parser)
    ns=parser.parse_args()
    test()
    assert ns.samples in range(1,4097) and min(ns.grid)>0 and 'turned' in ns.fit
    args=Namespace(view='inlet',width=1024,seed=1827,samples=1,bounces=5,lamps=['all'],groups=True,
                   without=[],control=[],fit=ns.fit,fittings=ns.fittings,craft=ns.craft)
    s,record=expose.assemble(args,ns.hour)
    cast,hidden=visibility(s,record)
    stats,grid=tally(cast,record['natural'],*ns.grid,ns.samples,ns.seed)
    meta=dict(source=record['source'],natural=record['natural'],fit=record['fit'],craft=ns.craft,
              fittings=ns.fittings,omitted=hidden,grid=ns.grid,samples=ns.samples,seed=ns.seed,
              levels=stats,states=['both','onlySnell','onlyStraight','neither'])
    ns.dest.mkdir(exist_ok=True,parents=True)
    out=ns.dest/f'{ns.hour}-{ns.grid[0]}-{ns.grid[1]}-{ns.samples}-{ns.seed}'
    out.with_suffix('.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    np.save(out.with_suffix('.npy'),grid,allow_pickle=False)


if __name__=='__main__':
    main()
