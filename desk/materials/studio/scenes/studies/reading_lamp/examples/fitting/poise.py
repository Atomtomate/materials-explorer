"""Filing the weight bar. Seven indexed reaches, also freely adjustable in between."""
from math import atan2,pi,tau
import numpy as np
from scenes.studies.reading_lamp.study import ROD
from scenes.studies.reading_lamp.surfaces import _distance
from .hardware import mesh
from .engraving import Layer

MARKS=range(70,83,2)


def bar(parts):
    """Cut the graduations into the front of the bar. The face of the lock
    meets the middle of a V at each even reach, concealing its far half.
    """
    p=parts['balance.rod']
    n=288
    assert len(p.data.vertices)==n*7
    a=tau*np.arange(n)/n
    # In the rod's frame the camera is closest to this meridian at every
    # angle, since the hinge turns about +Z.
    front=atan2(-ROD.y,-ROD.x)
    arc=3.5*np.abs((a-front+pi)%tau-pi)
    body=[]
    labels=[]
    def ring(h,r,inside=None):
        body.append(np.stack((r*np.cos(a),r*np.sin(a),np.full(n,h)),axis=1))
        labels.append(np.zeros(n,dtype='i') if inside is None else np.asarray(inside,dtype='i'))
    stations=[p.data.vertices[i*n].co.copy() for i in range(7)]
    for v in stations[:-1]:
        ring(v.z,v.x)
    assert abs(stations[-2].z-47.)<.0001 and abs(stations[-1].z-102.)<.0001
    for reach in MARKS:
        end=reach in (70,82)
        neutral=reach==76
        run=3.65 if neutral else 2.85 if end else 1.91
        width=.199 if neutral else .149 if end else .119
        # A rounded end on each score. Keep the 7 mm bar at full diameter
        # beyond the width of the graver and under the weight.
        scale=np.clip((.5*run-arc)/.166,0,1)
        scale=scale*scale*(3-2*scale)
        for t,depth in [(-1,0),(-.8,.009),(-.38,.068),(-.24,.088),
                        (.24,.088),(.38,.068),(.8,.009),(1,0)]:
            inside=(scale+np.roll(scale,-1)>.65)&(-.38<=t<.38)
            ring(reach-22+t*width,3.5-depth*scale,inside)
    ring(stations[-1].z,stations[-1].x)
    ids=np.arange(n*(len(body)-1)).reshape(-1,n)
    other=np.roll(ids,-1,axis=1)
    faces=np.stack([ids,other,other+n,ids+n],axis=-1).reshape(-1,4).tolist()
    count=n*len(body)
    faces.extend((tuple(reversed(range(n))),tuple(range(count-n,count))))
    mesh(p,np.vstack(body).tolist(),faces,[p.active_material,parts['balance.collet'].active_material],
         [*np.ravel(labels[:-1]),0,0],37)


def porcelain(parts):
    """Keep the collar of the sliding weight cool, with a warmer, polished
    return on both protruding brass strips. Soil collects at the strip feet.
    """
    p=parts['balance.weight']
    slot,=[q for q in p.material_slots if 'Kiln blue' in q.material.name]
    g=Layer(slot.material,'Sliding poise · vitreous blue')
    z=g.math('ABSOLUTE',g.h)
    edge=g.math('MAXIMUM',_distance(g,z,3.90,.57),_distance(g,z,5.08,.41))
    rub=_distance(g,z,.37,2.88)
    flow=g.noise(1.81,2.4,distortion=.18)
    grain=g.grain((1.91,1.91,.158),2.16,.22)
    patch=g.mul(edge,g.linear(g.add(grain,g.mul(flow,.57)),1.87,-.93,True))
    clean=g.mul(rub,g.linear(flow,1.86,-.424,True))
    g.put('Base Color',g.mix(g.mul(patch,.69),g.source('Base Color'),(.007,.0031,.0024,1)))
    rough=g.add(g.mul(patch,.132),g.mul(clean,-.064))
    for k in ('Roughness','Coat Roughness'):
        g.put(k,g.linear(g.add(g.source(k),rough),1,0,True))
    b=g.node('Bump',.49,.018)
    g.wire(b.inputs['Normal'],g.source('Coat Normal'))
    g.wire(b.inputs['Height'],g.add(g.mul(grain,.48),g.mul(flow,.92)))
    g.put('Coat Normal',b.outputs[0])
    slot.material=g.material
