"""One convex sweep. The first 1.65 mm above the enamel is the draw land.

The land is allowed to continue the rail. In every prior die it was
pushed in with a straight 44.47° return, roughly twice the side bevel.
No frame, light, view, screen position or image enters the geometry.
"""
import numpy as np
from . import drawn

ANGLE=np.degrees(np.arctan((50.4775-50.38)/.26))


def profile(rake=ANGLE,curve=.15,lead=.72,n=4001):
    """Integrate an increasing tangent from the short land to the crown.

    A cubic change of parameter controls the shoulders of the spinner's
    former. The linear part of the tangent controls how early the wall
    begins to round. The exponent is fitted to the upper bearing ring.
    """
    t=np.linspace(0,1,n)
    start=np.radians(rake)
    end=np.arctan((18.3-15.46)/(35.28-34.5))
    radius=50.38-(4.-2.35)*np.tan(start)
    ratio=(radius-18.3)/(34.5-4.)
    x=t+curve*t*(1-t)*(2*t-1)
    lo,hi=.01,16.
    for _ in range(48):
        p=(lo+hi)*.5
        a=start+(end-start)*(lead*x+(1-lead)*x**p)
        theta=(a[1:]+a[:-1])*.5
        u,v=np.cos(theta),np.sin(theta)
        if v.sum()>ratio*u.sum():
            lo=p
        else:
            hi=p
    assert .999<=p<15.9,(rake,curve,lead,p)
    step=(34.5-4.)/u.sum()
    z=4.+np.r_[0,np.cumsum(u)]*step
    r=radius-np.r_[0,np.cumsum(v)]*step
    assert abs(r[-1]-18.3)<1e-8
    return z,r,-np.tan(a)


CASES=dict(round=(ANGLE,.05,.68),broad=(ANGLE,.54,.67),soft=(ANGLE,-.26,.78),
           stem=(18,.07,.85),drop=(18,.62,.77),high=(18,.86,.89),
           touch=(22,.44,.55),slip=(24,.28,.50))


def metric(model,data):
    from . import field
    h,r,m=data
    s=np.r_[0,np.cumsum(np.hypot(np.diff(h),np.diff(r)))]
    k=np.gradient(np.arctan(-m),s)
    err=np.interp(drawn.TOOLS[:,0],h,r)-drawn.TOOLS[:,1]
    result=field.trace(data,size=88)
    def hits(light):
        found=[]
        for z,runs in result[light].items():
            for a,b in runs:
                found.append(np.r_[z,(np.asarray(a)+b)/2,abs(a[0]-b[0])])
        return np.array(found)
    q=hits('Rim.001')
    p=q[:,1:3]
    b=hits('Desk sky')
    d=hits('Vault')
    print(model,'radius range',np.round([1/k.max(),1/k.min()],2),'delta',np.round(err,2))
    print('  right',len(q),'low/middle/high',p[[0,len(p)//2,-1]].round(1).ravel(),'bar',round(q[:,3].mean(),2),
          'sweep angle',np.round(np.degrees(np.arctan2(-np.diff(q[:,2]),-np.diff(q[:,1])))[::max(1,len(q)//5)],1),
          'sky',len(b),'vault',len(d))


if __name__=='__main__':
    for m in ['arc','fair']:
        from . import field
        metric(m,field.from_die(m))
    for model,args in CASES.items():
        metric(model,profile(*args))
