"""First specular return in a miniature prismatic reflector.

Uses the external camera, two surfaces of the crown and one surface of
the bead. The calculation deliberately omits glow, Fresnel loss, roughness,
occlusion by other parts and any subsequent reflections. It is a check
on where rays can go. The actual photographs are separate Cycles renders.
"""
import numpy as np
from . import rays

BALL=5.95
INDEX=1.485
CORE=np.array([0.,0.,-.28])
RIM=.355,3.54
SOURCE=(.68,.846)
DEPTH=2.80
RELIEF=(1.19,1.14)
OFFSET=(.172,-.033)


def section(radius,phi,star,relief=None):
    """Turned profile with six pairs of unequal returns."""
    r=radius
    if relief is None:
        relief=RELIEF[star]
    # Fit the low-amplitude asphere to the ray through the centre of
    # each zone. Its slope rolls off near the outer edge.
    basic=-DEPTH+.0756*r**2-.00204*r**4
    angle=phi+OFFSET[star]+(.032*star-.012)*r
    height=(.024+.016*r)*r
    pleat=np.cos(6*angle)-.182*np.cos(12*angle)
    return basic+relief*(height*pleat+.007*r**2*np.sin(3*angle))


def norm(A):
    return np.sqrt(np.einsum('...i,...i->...',A,A))


def unit(A):
    return A/norm(A)[...,None]


def slope(x,y,i,relief):
    def f(u,v):
        r,phi=np.hypot(u,v),np.arctan2(v,u)
        return relief.section(r,phi,i) if hasattr(relief,'section') else section(r,phi,i,relief)
    d=.0001
    return (f(x,y),(f(x+d,y)-f(x-d,y))/(2*d),(f(x,y+d)-f(x,y-d))/(2*d))


def incoming(star,angle,x,y):
    # The incident direction is that of the ray to the centre of
    # the ball. A parallel incident bundle is used over its aperture.
    centre=(rays.A,rays.B)[star]
    inside,_,_=rays.traverse(centre,angle)
    view=np.stack([rays.X,rays.Y,rays.Z])@unit(inside-centre)
    u=unit(np.cross([0.,1.,0.],view))
    v=np.cross(view,u)
    chord=np.sqrt(BALL**2-x*x-y*y)
    point=x[...,None]*u+y[...,None]*v+chord[...,None]*view
    out=np.sqrt(1.-(x*x+y*y)/(INDEX*BALL)**2)
    d=-view/INDEX-(out-chord/(BALL*INDEX))[...,None]*point/BALL
    return point,d


def spot(star,angle,x,y,relief=None):
    a,d=incoming(star,angle,x,y)
    return receive(star,a,d,relief)


def receive(star,a,d,relief=None):
    """First hit on the ideal surface for rays already inside the ball."""
    radius=getattr(relief,'SOURCE',SOURCE)[star]
    blocked=norm(np.cross(d,CORE-a))<radius
    t=(-DEPTH-a[...,2])/d[...,2]
    for _ in range(8):
        point=a+t[...,None]*d
        shape,gx,gy=slope(point[...,0],point[...,1],star,relief)
        mismatch=point[...,2]-shape
        rate=d[...,2]-gx*d[...,0]-gy*d[...,1]
        t=t-np.clip(mismatch/rate,-1,1)
    n=unit(np.stack([-gx,-gy,np.ones_like(gy)],axis=-1))
    direction=d-2*(n*np.sum(n*d,axis=-1)[...,None])
    v=CORE-point
    b=norm(np.cross(direction,v))
    r=norm(point[...,:2])
    live=(r>=RIM[0])&(r<=RIM[1])&(np.abs(mismatch)<.00001)&(t>0)&(~blocked)
    hit=live&(np.sum(direction*v,axis=-1)>0)&(b<radius)
    return blocked,live,hit


def survey(i,angle,relief=None,step=301):
    """Report fractions in a uniform sample of the visible pupil."""
    xx,yy=np.meshgrid(np.linspace(-5.84,5.84,step),np.linspace(5.84,-5.84,step))
    age=np.hypot(xx,yy)
    inside=age<5.84
    active,seen,light=spot(i,angle,xx[inside],yy[inside],relief)
    assert not np.any(active&seen)
    values=[np.count_nonzero(k)/len(active) for k in (active,seen,light)]
    for a,b in [(1.8,2.8),(2.8,4),(4,5.4)]:
        keep=(age[inside]>=a)&(age[inside]<b)
        values.append(light[keep].mean())
    return np.round(100*np.array(values),2)


if __name__=='__main__':
    print('Percent of aperture. Direct / on mirror / returned / three returned zones.')
    for i,source in enumerate(('cool','warm')):
        for a in (-8,0,8):
            for amp in (0.,RELIEF[i]):
                print(source,a,amp,survey(i,a,amp))
