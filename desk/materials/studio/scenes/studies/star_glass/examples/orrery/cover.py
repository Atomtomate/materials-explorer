"""Measure how much of a lamp or smaller point is behind the foreground.

Real triangles, with refraction at both clear surfaces. No opaque-screen
approximation for the shade or the transit wire. The tabulated fraction
uses an ideal spherical outline for each of the target balls.
"""
import numpy as np
from . import rays,returns


def beam(point,radius,angle):
    gate={'angle':angle,'factor':6,'rect':(288,147,226,205)}
    px=rays.project(rays.sight(point,angle)[0],angle,gate['rect'],gate['factor'])
    a,b=np.floor(px).astype(int)
    extent=round(radius*10.)
    y,x=np.mgrid[b-extent:b+extent+1,a-extent:a+extent+1]
    origin,direction,_=returns.beam(0,gate,x,y)
    origin=origin+rays.A-point
    distance=np.linalg.norm(np.cross(direction,origin),axis=-1)
    inside=distance<=radius
    return point+origin[inside],direction[inside],distance[inside]


def coverage(parts,keys,ball,radius,angle,profile=None):
    start,direction,distance=beam(ball,radius,angle)
    screens=[parts['stars.'+key] for key in keys]
    shade=[]
    # Stop at the near surface of the ball. Count a second hit on the
    # same ray only once, including overlap between the wire and a bead.
    depth=np.linalg.norm(start-ball,axis=-1)
    maximum=np.sqrt(depth**2-distance**2)-np.sqrt(radius**2-distance**2)
    for o,d,h in zip(start,direction,maximum):
        shade.append(any(part.tree.ray_cast(o,d,float(h))[0] is not None for part in screens))
    shade=np.array(shade)
    if profile:
        from . import speculum as optic
        rot=np.stack([rays.X,rays.Y,rays.Z])
        q,d=returns.toward(start-ball,direction,5.95,1./optic.INDEX)
        _,_,lit=optic.receive(0,q@rot.T,d@rot.T,profile)
        assert np.any(lit)
        shade=shade[lit]
    return int(shade.sum()),len(shade),round(100.*float(shade.mean()),3)


def report(parts):
    from . import eclipse,folds,margin
    surface=margin if 'stars.tip14' in parts else folds
    guard=['eclipse','shadeFoot0','shadeFoot1']
    transit=['ephemeris']+['minute'+str(i) for i in range(1,26)]
    transit+=[f'division{i}.{s}' for i in range(5,26,5) for s in (-1,1)]
    lamp=rays.point(*eclipse.POS[52])
    readings=[]
    bright=[]
    for angle in (-8,0,8):
        mask=coverage(parts,guard,rays.A,5.95,angle)
        tip=coverage(parts,transit,lamp,eclipse.POINTS[-1][2],angle)
        rays_behind=coverage(parts,guard,rays.A,5.95,angle,surface)
        print('Predicted mirror paths behind the stop',rays_behind)
        print('Shaded pixels, total and percent at',angle,'deg. Main',mask,'crossing',tip)
        readings.append((mask[2],tip[2]))
        bright.append(rays_behind[2])
    (a,p),(b,q),(c,r)=readings
    assert 24>a>b>c>8
    assert bright[0]>bright[1]>4. and bright[2]<1.
    assert 14<b<17 and 42<q<51 and p==r==0
