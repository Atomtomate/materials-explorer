"""Sample the finite solar disc for the sheltered lint and test the cloud envelope.

The unit ellipsoids bound nonzero density. An intersection alone gives no
brightness prediction. Use maximum density only for a conservative bound.
"""
from argparse import ArgumentParser,Namespace
from collections import Counter
import json
from math import sqrt,sin,cos,pi,radians
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from .. import expose
from ..dust import module as dust
from ..sky.module import BANK,PEAK
from .paths import visible_shells,trace,axis,sun


def disc(direction,diameter,n):
    # Equal-solid-angle golden spiral about the central ray.
    a = direction.cross(Vector((0,0,1))).normalized()
    b = direction.cross(a).normalized()
    k = 1.-cos(radians(diameter*.5))
    for j in range(n):
        u = 1.-k*(j+.5)/n
        t = pi*(3.-sqrt(5.))*j
        yield direction*u+sqrt(1.-u*u)*(cos(t)*a+sin(t)*b)


def envelopes(paths,boxes=BANK):
    if not paths:
        return None
    p,d = [np.array([row[k] for row in paths]) for k in (0,1)]
    longest = np.zeros(len(p))
    minimum = np.ones(len(p))
    contact = {}
    for i,bank in enumerate(boxes):
        loc = np.array(bank[:3])
        scale = np.array(bank[3:])
        w,v = (p-loc)/scale,d/scale
        a = (v*v).sum(axis=1)
        t = -(w*v).sum(axis=1)/a
        r = np.linalg.norm(w+t[:,None]*v,axis=1)
        chord = 2*np.sqrt(np.maximum(0,(1-r*r)/a))
        # The radial mask vanishes at r=1 and rises no faster than 5(1-r).
        optical = chord*PEAK*np.clip(5*(1-r),0,1)
        longest+=chord
        minimum*=np.exp(-optical)
        if (chord>0).any():
            contact[i]=dict(rays=int((chord>0).sum()),minRadius=float(r.min()),
                            maxChord_m=float(chord.max()),peakDepthBound=float(optical.max()))
    return dict(count=len(p),possible=int((longest>0).sum()),clouds=contact,
                meanTransmittanceFloor=float(minimum.mean()),minTransmittanceFloor=float(minimum.min()))


def sample(scene,bank,a,e,diameter,n):
    inside=[q for q in bank if q[0].startswith(dust.PREFIX)]
    outside=[q for q in bank if not q[0].startswith(dust.PREFIX)]
    directions=list(disc(axis(a,e),diameter,n))
    result,cleared=[],[]
    stops=Counter()
    for i,(p,_,_) in enumerate(dust.layout()):
        origin=Vector(dust.world(p))
        internal=complete=0
        for direction in directions:
            if trace(inside,origin,direction,4.)[0]:
                continue
            internal+=1
            hit,_=trace(outside,origin,direction)
            if hit:
                stops[hit]+=1
            else:
                complete+=1
                cleared.append((tuple(origin),tuple(direction)))
        if internal:
            result.append(dict(index=i,cabinet=internal,clear=complete))
    # Use the actual installed cloud volumes, including an alternate layout or clear sky.
    clouds = [o for o in scene.objects if o.type=='MESH' and not o.hide_render and
              o.data.name.startswith('sky • Boundary')]
    assert all(o.rotation_euler.to_matrix().is_identity for o in clouds)
    boxes = [tuple(o.location)+tuple(o.scale) for o in clouds]
    centre=sun(scene,bank,a,e)
    return dict(centre=centre,samples=n,diameter=diameter,anyPart=len(result),
                sunlit=sum(r['clear']>0 for r in result),full=sum(r['clear']==n for r in result),
                geometricEquivalent=sum(r['clear'] for r in result)/n,otherBlockers=stops,
                clouds=len(boxes),envelope=envelopes(cleared,boxes),byFleck=result)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--samples',type=int,default=197)
    parser.add_argument('--angles',type=float,nargs='+',default=[22.5,25.])
    expose.fitting.arguments(parser)
    opts=parser.parse_args()
    args=Namespace(view='inlet',width=1600,seed=1827,samples=1,bounces=4,
                   lamps=['all'],groups=True,without=[],control=[],fit=opts.fit,fittings=opts.fittings,craft=opts.craft)
    s,record=expose.assemble(args,'dawn')
    deps=bpy.context.evaluated_depsgraph_get()
    bank=list(visible_shells(s,deps))
    key=record['natural']
    paths=dict(source=record['source'],values=[])
    for angle in opts.angles:
        q=sample(s,bank,angle,key['elevation'],key['angle'],opts.samples)
        print({k:v for k,v in q.items() if k!='byFleck'},flush=True)
        paths['values'].append(q)
    opts.dest.write_text(json.dumps(paths,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
