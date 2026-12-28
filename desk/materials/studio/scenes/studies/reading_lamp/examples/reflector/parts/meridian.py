"""A restrained second former for the exterior bell. Units in mm."""
import numpy as np
from numpy.polynomial import Polynomial


def fair(outer,degree=9,strength=1.):
    """Fit sag in the tangent/normal frame of the meridian chord.

    The end points and both tangent lines are fixed. Fit the intervening
    turning gauges while penalizing changes to curvature along the chord.
    The spin axis is local z. Tangents join existing lands above and below.
    """
    intervals=np.array(outer,dtype=float)
    start,stop=intervals[0],intervals[-1]
    axis=stop-start
    L=np.linalg.norm(axis)
    axis=axis/L
    perp=np.array([-axis[1],axis[0]])
    t=(intervals-start)@axis/L
    y=(intervals-start)@perp
    def tangent(d):
        return L*perp@d/(axis@d)
    lo=tangent(start-[2.35,50.38])
    hi=tangent([35.28,15.46]-stop)
    base=Polynomial([0,lo,-2*lo-hi,lo+hi])
    # Evenly scaled basis on t in [0,1] with fixed end tangents.
    ramp=Polynomial([0,1])
    terms=[ramp**2*(1-ramp)**2*(2*ramp-1)**i for i in range(degree-3)]
    def select(p):
        return np.r_[p(t),p.deriv(3)(np.linspace(0,1,160))*strength/L**3]
    coeff=np.linalg.lstsq(np.array([select(p) for p in terms]).T,
                          np.r_[y,np.zeros(160)]-select(base),rcond=None)[0]
    sag=base+sum(k*p for k,p in zip(coeff,terms))
    height=start[0]+ramp*L*axis[0]+sag*perp[0]
    radius=start[1]+ramp*L*axis[1]+sag*perp[1]
    return height,radius


def trace(outer,samples,degree=9,strength=1.):
    h,r=fair(outer,degree,strength)
    t=np.linspace(0,1,samples)
    slope=r.deriv()(t)/h.deriv()(t)
    return h(t),r(t),slope


if __name__=='__main__':
    outer=[(4,48.76),(7.5,46.6),(11,45.21),(15,43.98),(19,42.38),(22.5,40.44),(25.5,38.04),(28.2,34.49),(30.75,29.89),(33,23.91),(34.5,18.3)]
    z,g=np.array(outer).T
    for degree in (7,9,11,13):
        for strength in (.2,1.,2.,5.,8.,12.,16.):
            h,r,m=trace(outer,3025,degree,strength)
            assert np.all(np.diff(h)>0)
            a=np.arctan(-m)
            ds=np.hypot(np.gradient(h),np.gradient(r))
            k=np.degrees(np.gradient(a)/ds)
            rate=abs(np.gradient(k)/ds)
            err=np.interp(z,h,r)-g
            inflections=np.sum(np.sign(k[1:])!=np.sign(k[:-1]))
            peaks=np.sum(np.sign(np.diff(k)[1:])!=np.sign(np.diff(k)[:-1]))
            print(degree,strength,inflections,peaks,*np.round([k.min(),k.max(),rate.max(),max(abs(err))],3),np.round(err[1:-1],2))
