"""Compare natural openings for the same sun, at neighbouring bearings.

One shadow query per solid segment. A flat refracting surface is enough to
rank access to the steps, not to estimate their irradiance. Each row also
checks the eye, the ideal sun glint and the actual centres in the air of the
locker. A volume envelope marks a possible contact, never a guaranteed loss.
"""
from argparse import ArgumentParser,Namespace
from collections import Counter
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from .. import expose
from ..water import module as water,turned as T
from ..dust import module as dust
from . import occult,solar
from .paths import axis


def patches(cast,width,height,seed):
    rng=np.random.default_rng(seed)
    answer=[]
    for j,(edge,_) in enumerate(T.STAIRS):
        a,b=T.ENDS[j]
        span=T.BACK[j]-edge
        found=[]
        for i in range(width):
            for k in range(height):
                x=a+(b-a)*(i+rng.random())/width
                y=span*(k+rng.random())/height
                who,p=occult.project(cast,T.point(j,x,y))
                if who:
                    found.append(p)
        assert len(found)>.61*width*height
        answer.append(found)
    return answer


def opening(cast,clouds,eye,lint,flight,a,e,diameter,samples):
    directions=list(solar.disc(axis(a,e),diameter,samples))
    mirror=Vector((eye.x,eye.y,-eye.z))
    cleared={k:[] for k in ('eye','glint','locker')}
    hits={k:Counter() for k in cleared}
    n=np.zeros(len(lint),dtype='i')
    for d in directions:
        for name,p in (('eye',eye),('glint',mirror-d*(mirror.z/d.z))):
            who=cast(p,d,700.)[0]
            if who:
                hits[name][who]+=1
            else:
                cleared[name].append((tuple(p),tuple(d)))
        for i,p in enumerate(lint):
            who=cast(p,d,700.)[0]
            if not who:
                n[i]+=1
                cleared['locker'].append((tuple(p),tuple(d)))
            elif not who.startswith(dust.PREFIX):
                hits['locker'][who]+=1
    cloudy={k:(solar.envelopes(p,clouds) or {}).get('possible',0) for k,p in cleared.items()}
    stairs=[]
    for row in flight:
        blocked=Counter()
        clears=0
        for d in directions:
            for p in row:
                where,what=occult.travel(cast,p,d,water.IOR)
                if where:
                    blocked[where+' / '+what]+=1
                else:
                    clears+=1
        stairs.append(dict(clear=clears,total=len(row)*samples,blocked=blocked,
                           fraction=clears/(len(row)*samples)))
    return dict(azimuth=a,elevation=e,eye=len(cleared['eye'])/samples,
                glint=len(cleared['glint'])/samples,
                locker=dict(sum=int(n.sum()),equivalent=n.sum()/samples,full=int((n==samples).sum()),
                            potential=int((n>0).sum())),obstacles=hits,clouds=cloudy,
                flight=stairs)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--angles',type=float,nargs='+',default=list(np.arange(16.,27.01,.5)))
    parser.add_argument('--heights',type=float,nargs='+',default=[6.5,7.2,8.2,9.,10.,11.,12.,13.])
    parser.add_argument('--pick',nargs=2,type=float,action='append',metavar=('AZIMUTH','ELEVATION'),
                        help='One particular sightline. Repeat for a series of paired coordinates.')
    parser.add_argument('--samples',type=int,default=9)
    parser.add_argument('--grid',type=int,nargs=2,default=(13,5))
    parser.add_argument('--seed',type=int,default=715)
    expose.fitting.arguments(parser)
    ns=parser.parse_args()
    args=Namespace(view='inlet',width=1600,seed=1827,samples=1,bounces=5,lamps=['all'],groups=True,
                   without=[],control=[],fit=ns.fit,fittings=ns.fittings,craft=ns.craft)
    s,record=expose.assemble(args,'dawn')
    assert record['fit']['water'] in ('turned','smalt')
    angle=record['natural']['angle']
    eye=s.camera.location.copy()
    lint=[Vector(dust.world(p)) for p,_,_ in dust.layout()]
    s.objects[dust.PREFIX+dust.MOTES].hide_render=True
    cast,hidden=occult.visibility(s,record)
    flight=patches(cast,*ns.grid,ns.seed)
    clouds=[tuple(o.location)+tuple(o.scale) for o in s.objects if o.type=='MESH'
            and not o.hide_render and o.data.name.startswith('sky • Boundary')]
    print('Flight',list(map(len,flight)),'clouds',len(clouds),flush=True)
    data=dict(source=record['source'],natural=record['natural'],samples=ns.samples,
              grid=ns.grid,seed=ns.seed,craft=ns.craft,fittings=ns.fittings,fit=ns.fit,
              omitted=hidden,clouds=len(clouds),rows=[])
    groups=([(e,[a]) for a,e in ns.pick] if ns.pick else
            [(e,ns.angles) for e in ns.heights])
    for height,angles in groups:
        counts=[]
        for azimuth in angles:
            r=opening(cast,clouds,eye,lint,flight,azimuth,height,angle,ns.samples)
            data['rows'].append(r)
            counts.append(round(25*sum(f['fraction'] for f in r['flight'])))
        print(height,angles,counts,flush=True)
    ns.dest.parent.mkdir(exist_ok=True,parents=True)
    ns.dest.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
