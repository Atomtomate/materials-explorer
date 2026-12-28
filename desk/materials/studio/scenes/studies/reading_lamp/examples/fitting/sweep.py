"""More space for the offset. The shaft stays round and upright at both ends."""
import numpy as np
from math import degrees
from .turning import revolved


def centreline():
    """Integrate tangent angles along a constant arc-length interval.
    Quadratic transitions at both ends and the middle make curvature
    continuous. Bisection fixes the exact ratio of throw to height.
    """
    begin,end,dz=1.16,30.14,20.
    dh=end-begin
    count=192
    u=(np.arange(count)+.5)/count
    t=2*np.minimum(u,1-u)
    cut=.16
    ramp=np.where(t<cut,.5*t*t/cut,
        np.where(t>1-cut,1-cut-.5*(1-t)*(1-t)/cut,t-.5*cut))/(1-cut)
    lo,hi=.8,1.51
    for _ in range(45):
        turn=.5*(lo+hi)
        angles=turn*ramp
        a,b=np.cos(angles),np.sin(angles)
        if b.sum()/a.sum()<dz/dh:
            lo=turn
        else:
            hi=turn
    step=dh/a.sum()
    radius=step/np.max(np.diff(angles))
    assert 13<radius<16 and abs(b.sum()*step-dz)<.00001
    points=[(0,begin*i/4,0,1) for i in range(5)]
    points.extend((0,begin+h,-depth,1) for h,depth in
        zip(a.cumsum()*step,b.cumsum()*step))
    points.extend((0,end+(39-end)*i/12,-dz,1) for i in range(1,13))
    return points,radius,degrees(turn)


def shoulder(parts):
    """Provide one shorter, two-step bearing on the underside of the cheek.
    The upper mounting plane, 13.8 mm tube and both cap positions are fixed.
    The six uppermost millimetres are integral with the stationary cheek.
    """
    p=parts['stem.gland']
    stock=list(p.data.materials)
    assert len(stock)==2
    stations=[
        (-20.60,7.23,0),(-20.58,7.30,0),(-20.51,7.42,0),
        (-20.01,8.13,0),(-19.88,8.25,0),(-19.78,8.28,0),(-19.65,8.28,0),
        (-19.59,8.24,0),(-19.49,8.12,0),(-19.46,8.10,0),
        (-19.39,8.10,0),(-19.34,8.14,0),(-19.25,8.24,0),
        (-19.17,8.28,0),(-18.91,8.28,0),(-18.83,8.26,0),
        (-18.26,7.85,0),(-18.15,7.79,1),(-18.03,7.76,1),
        (-17.06,7.78,1),(-16.94,7.81,0),(-16.84,7.86,0),
        (-16.36,8.49,0),(-16.13,8.69,0),(-15.93,8.77,0),
        (-15.62,8.80,0),(-13.00,8.80,0)]
    revolved(p,stations,192,stock)
    tube=parts['stem.crank']
    curve=tube.data=tube.data.copy()
    path,=curve.splines
    points,radius,turn=centreline()
    path.points.add(len(points)-len(path.points))
    for k,point in zip(path.points,points):
        k.co=point
    curve.bevel_resolution=32
    curve.update_tag()


def waist(parts):
    """Alternative cast elbow. Keep full, parallel cylindrical lands at
    both seats. The centre of the web is 1.28 mm slimmer on diameter.
    """
    obj=parts['stem.crank']
    path=obj.data.splines[0].points
    assert len(path)==209
    for i,point in enumerate(path):
        x=np.clip((i-12)/176,0,1)
        point.radius=1.-(.64/6.9)*np.sin(x*np.pi)**2
    obj.data.update_tag()

def hood(parts):
    """Turn a blind and slightly convex back on the stationary cheek.

    Keep the front friction face, the full working diameter and the axle.
    Provide a full-depth bearing behind the end of the cast socket. The
    original flat back ended 0.8 mm ahead of the back of that socket.
    """
    from .hardware import coordinates
    p=parts['pivot.cheek']
    stock=[p.active_material,parts['pivot.plate'].active_material,
           parts['pivot.well'].active_material]
    rings=coordinates(p.data).reshape(-1,288,3)
    nose=[(float(z),float(r),0) for r,_,z in rings[:,0] if z>-10]
    assert len(nose)==8 and nose[-1][0]==-7.5
    # A gentle spherical back. Turn the register and its small relief
    # in the same piece. No extra dial or imitation fasteners.
    arc=62.
    back=[(-31.47+arc-np.sqrt(arc*arc-r*r),float(r),0)
          for r in np.linspace(.225,9.82,42)]
    back.extend([
        (-30.652,10.03,0),(-30.625,10.125,0),(-30.584,10.193,1),
        (-30.526,10.238,1),(-30.407,10.300,0),(-30.366,10.344,0),
        (-30.342,10.391,0),(-30.338,10.456,0),(-30.338,10.539,0),
        (-30.327,10.581,0),(-30.302,10.614,2),(-30.238,10.653,2),
        (-30.217,10.709,2),(-30.215,10.778,2),(-30.227,10.833,0),
        (-30.259,10.882,1),(-30.349,10.96,1),(-30.383,11.027,1),
        (-30.396,11.109,1),(-30.399,11.27,1),(-30.389,11.43,1),
        (-30.351,11.547,1),(-30.255,11.70,0),(-30.22,11.786,0),
        (-30.204,11.885,0),(-30.20,11.994,0),(-30.20,13.50,0)])
    # Tangent quarter-round into a straight bearing. The cap of the
    # mating collar fits entirely within that envelope.
    back.extend([(-27.35-2.85*np.cos(a),13.65+2.85*np.sin(a),0)
                 for a in np.linspace(0,np.pi/2,31)])
    back.extend([(-26.9,16.5,0),(-11.,16.5,0)])
    revolved(p,back+nose,288,stock)
