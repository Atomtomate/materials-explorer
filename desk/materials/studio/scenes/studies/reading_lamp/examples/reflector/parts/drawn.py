"""An angle-specified profile that rolls from lip to dome.

A millimetre tool path is easier to inspect than changes in a grid of
spline control points. The end angles come from the neighbouring tooling.
"""
import numpy as np

TOOLS=np.array([(4,48.76),(7.5,46.6),(11,45.21),(15,43.98),(19,42.38),(22.5,40.44),
                (25.5,38.04),(28.2,34.49),(30.75,29.89),(33,23.91),(34.5,18.3)])


def profile(length=3.46,rake=10.4,ease=1.5,curve=.12,n=2001):
    """Integrate r,z and slope from tangent angles measured from the axis.
    The lower turn has a finite tool radius. At the point of inflection
    its curvature vanishes. The convex dome begins with zero curvature.
    """
    t=np.linspace(0,1,n)
    start=np.arctan((50.38-48.76)/(4-2.35))
    end=np.arctan((18.3-15.46)/(35.28-34.5))
    bottom=np.radians(rake)
    beta=bottom+(start-bottom)*(1-t)**ease
    def segment(alpha):
        a=(alpha[1:]+alpha[:-1])*.5
        return np.r_[0,np.cumsum(np.cos(a))]/(n-1),np.r_[0,np.cumsum(np.sin(a))]/(n-1)
    z,r=segment(beta)
    z=4+length*z
    r=48.76-length*r
    # In-plane ratio of remaining height and radius. Set the progression
    # of tool angle so the upper land arrives without an extra bend.
    slope=(r[-1]-18.3)/(34.5-z[-1])
    lo,hi=.24,4.
    for _ in range(44):
        p=.5*(lo+hi)
        x=t+curve*t*(1-t)*(2*t-1)
        # C2 at the waist for every p, including p under one.
        a=bottom+(end-bottom)*(x**3*(1+.069)**2/(x+.069)**2)**p
        Z,R=segment(a)
        if R[-1]>slope*Z[-1]:
            lo=p
        else:
            hi=p
    l=(34.5-z[-1])/Z[-1]
    assert p>1/3
    h=np.r_[z[:-1],z[-1]+l*Z]
    y=np.r_[r[:-1],r[-1]-l*R]
    assert abs(y[-1]-18.3)<1e-8
    return h,y,-np.tan(np.r_[beta[:-1],a])


def inspect(profiles):
    for name,q in profiles.items():
        h,r,m=profile(*q)
        s=np.r_[0,np.cumsum(np.hypot(np.diff(h),np.diff(r)))]
        a=np.unwrap(np.arctan(-m))
        k=np.gradient(a,s)
        err=np.interp(TOOLS[:,0],h,r)-TOOLS[:,1]
        print(name,'minimum curvature radii',np.round([1/abs(k.min()),1/k.max()],3),'station offsets',np.round(err,2))


CASES=dict(arc=(3.91,8.35,1.66,.814),draw=(5.,6.4,1.72,.87),roll=(3.56,13.4,1.47,.86),round=(3.46,10.4,1.5,.12),thrown=(5.4,14,1.64,.52),low=(3.62,5.25,1.23,.73),
           step=(2.88,12.4,1.64,.83),bow=(6.18,13,1.91,.73),test=(4.6,13,1.62,-.3))

if __name__=='__main__':
    inspect(CASES)
