"""Fired grip on a brass core and the two blue returns at the socket ring."""
from math import tau
import numpy as np
from scenes.studies.reading_lamp.surfaces import _distance
from .hardware import coordinates,mesh
from .turning import revolved
from .engraving import Layer


def fired(material,hand):
    g=Layer(material,'Blue reeds' if hand else 'Porcelain around the key')
    z=g.h
    bath=g.noise(4.4,2.1,distortion=.22)
    low=g.noise(.537,2.3,distortion=.12)
    high=g.noise(.162,1.81)
    if hand:
        crest=g.linear(g.cos(g.mul(g.a,16)),.5,.5)
        polish=g.mul(_distance(g,z,73,23),crest)
        hollow=g.linear(crest,-1,1)
        edge=g.math('MAXIMUM',_distance(g,z,52.92,.516),_distance(g,z,98.68,.514))
        seat=g.mul(hollow,g.linear(bath,1.67,-.208,True))
    else:
        edge=_distance(g,z,44.01,.31)
        for h in (45.54,50.73,52.99):
            edge=g.math('MAXIMUM',edge,_distance(g,z,h,.36))
        polish=g.linear(edge,-1,1)
        seat=g.mul(edge,.83)
    # A thin, uneven layer over the ridges. Recesses retain the deeper
    # cobalt. Where the palm rests, small dull rubs break the high polish.
    palm=g.grain((.124,.142,1.81),1.87,.15)
    glint=g.mul(polish,g.linear(g.add(g.mul(palm,.22),bath),1.63,-.50,True))
    speck=g.mul(g.cut(g.add(high,g.mul(low,.34)),.84,7),seat)
    deposit=g.mul(edge,g.linear(g.add(high,g.mul(low,.63)),1.44,-.64,True))
    lip=g.add(g.mul(deposit,.74),g.mul(speck,.45))
    deep=g.mix(g.mul(seat,.62),g.source('Base Color'),(.0035,.0067,.023,1))
    blue=g.mix(g.mul(glint,.512),deep,(.013,.071,.165,1))
    g.put('Base Color',g.mix(lip,blue,(.021,.009,.002,1)))
    rough=g.add(g.mul(glint,-.065),g.add(g.mul(lip,.156),g.mul(seat,.031)))
    g.put('Specular IOR Level',.205)
    g.put('Roughness',g.linear(g.add(g.source('Roughness'),rough),1,0,True))
    g.put('Metallic',g.linear(glint,.21,.057))
    g.put('Coat Weight',g.linear(lip,-.64,.91,True))
    g.put('Coat Roughness',g.linear(g.add(g.source('Coat Roughness'),rough),1,-.017,True))
    height=g.add(g.mul(low,.51),g.add(g.mul(high,.178),g.mul(bath,.51)))
    body=g.node('Bump',.49,.018)
    g.wire(body.inputs['Normal'],g.source('Normal'))
    g.wire(body.inputs['Height'],g.add(height,g.mul(palm,.44)))
    g.put('Normal',body.outputs[0])
    clear=g.node('Bump',.67,.028)
    g.wire(clear.inputs['Height'],g.add(height,g.add(g.mul(lip,.19),g.mul(speck,-.48))))
    g.put('Coat Normal',clear.outputs[0])
    return g.material


def grip(parts):
    """16 flutes with rounded stops, one bright rail at each end.
    The upper edge used to continue 3 mm into the top collar. Keep
    the existing collars and use their lower and upper bearing planes.
    """
    p=parts['stem.grip']
    slots=[fired(p.active_material,True),parts['foot.inset'].active_material,
           parts['balance.collet'].active_material]
    n=16*24
    a=tau*np.arange(n)/n
    rays=np.array([np.cos(a),np.sin(a),np.zeros(n)]).T
    # A generous valley and a more tightly rounded ridge, softer than
    # straight knurling. Ease each flute into both rounded shoulders.
    arc=.5+.5*np.cos(16*a)
    mould=.71*arc+.29*arc*arc
    xyz,indices=[],[]
    def ring(z,r,mat=0,depth=0):
        radius=r+depth*(mould-1)
        xyz.append(radius[:,None]*rays+np.array((0,0,z)))
        indices.append(mat)
    lip=[(0,6.53,1),(.04,6.65,1),(.13,6.73,1),(.53,6.99,1),
         (1.01,7.23,1),(1.39,7.37,1),(1.67,7.41,1),(1.82,7.41,1),
         (1.93,7.37,1),(2.08,7.26,2),(2.19,7.21,2),(2.51,7.21,2),
         (2.59,7.25,1),(2.66,7.34,1),(2.87,7.54,1),(3.06,7.616,1),
         (3.23,7.65,1),(3.63,7.65,1),(3.86,7.62,1),(4.08,7.546,1),
         (4.22,7.48,1),(4.26,7.44,2),(4.31,7.41,2)]
    low,high=48.6,103.
    for h,r,k in lip:
        ring(low+h,r,k)
    def bead(t,where):
        crown=7.41+.153*np.sin(np.pi*t)*np.sin(np.pi*t)-.047*t
        blend=t*t*(3-2*t)
        ring(where,crown,0,.37*blend)
    for t in np.linspace(0,1,25):
        bead(t,low+4.32+5.1*t)
    for h in np.linspace(low+9.42,high-9.42,19)[1:-1]:
        t=(h-low-9.42)/(high-low-18.84)
        ring(h,7.363-.112*np.sin(np.pi*t)**2,0,.37)
    for t in np.linspace(1,0,25):
        bead(t,high-4.32-5.1*t)
    for j in range(len(lip)-1,-1,-1):
        h,r,_=lip[j]
        ring(high-h,r,lip[max(0,j-1)][2])
    for h,r in ((high,6.14),(49.13,6.14),(49.,6.15),(low,6.26)):
        ring(h,r,1)
    i=np.arange(len(indices)*n).reshape(-1,n)
    j=np.roll(i,-1,axis=1)
    faces=np.stack([i,j,np.roll(j,-1,axis=0),np.roll(i,-1,axis=0)],axis=-1).reshape(-1,4)
    mesh(p,np.vstack(xyz).tolist(),faces.tolist(),slots,np.repeat(indices,n),39)


def socket(parts):
    """True contact planes under the two end lips of the 4.83 mm retainer.
    The fired field no longer continues under the whole button as a
    coincident cylinder. Preserve the stepped crown and cap geometry.
    """
    p=parts['socket']
    slots=list(p.data.materials)
    blue,=[j for j,s in enumerate(slots) if 'Kiln blue' in s.name]
    slots[blue]=fired(slots[blue],False)
    n=256
    v=coordinates(p.data).reshape(-1,n,3)
    old=[(float(row[0,2]),float(row[0,0]),p.data.polygons[i*n].material_index if
          i+1<len(v) else 0) for i,row in enumerate(v)]
    below=[line for line in old if line[0]<44.22]
    above=[line for line in old if line[0]>52.78]
    assert below[-1][2]==blue and above[0][2]==blue
    end=[(0,11.76,blue),(.06,11.782,blue),(.22,11.824,blue),
         (.46,11.862,blue),(.79,11.887,blue),(1.02,11.879,blue),
         (1.22,11.853,blue),(1.35,11.822,blue),(1.41,11.811,blue),
         (1.47,11.82,blue),(1.49,11.846,1),(1.53,11.884,1),
         (1.58,11.91,1),(1.63,11.917,1),(1.68,11.917,1),
         (1.71,11.905,1),(1.72,11.895,1),(1.72,11.72,1)]
    profile=below+[(44+h,r,k) for h,r,k in end if h>=.22]
    profile+=[(52.27-h,r,end[max(0,j-1)][2]) for j,(h,r,_) in
              reversed(list(enumerate(end))) if h>=.22]
    # The upper return is 0.73 longer. Let it rise back onto its original
    # seat, without extending a sharp crease into the enamel.
    profile.extend([(52.42,11.802,blue),(52.66,11.771,blue)])
    profile+=above
    revolved(p,profile,n,slots)
