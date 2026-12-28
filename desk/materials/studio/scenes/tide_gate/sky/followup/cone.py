"""Light-path geometry, independent of rendering. Coordinates and distances in metres."""
from math import cos, sin, radians, atan2, pi
import numpy as np


def frame(az=22.5, el=8.2):
    a,e = radians(az),radians(el)
    axis = np.array([sin(a)*cos(e),cos(a)*cos(e),sin(e)])
    x = np.array([cos(a),-sin(a),0])
    return axis,x,np.cross(axis,x)


RHO = radians(.65/2)
EYE = np.array([0.,-3.4,1.64])
MIRROR = EYE * [1,1,-1]


def glint(az=22.5):
    axis,_,_ = frame(az)
    return MIRROR - MIRROR[2]/axis[2]*axis


def prism():
    # The six-sided extrusion in the frozen dust/module.py, in world space.
    a = atan2(.98,3.15)
    corners = [(-.13,-.39),(.13,-.39),(.22,-.336),(.22,-.001),(-.22,-.001),(-.22,-.336)]
    return np.array([(-.98+cos(a)*u-sin(a)*v,-.25+sin(a)*u+cos(a)*v,z)
                     for u,v in corners for z in (.907,1.137)])


def plane(bounds, origins, az=22.5, radius=RHO):
    """Lower bound on local r anywhere along any ray from the convex hull.

    For any listed normal n, n·d >= 0 over the whole cone. Its minimum over
    the origin hull is at a vertex. Divide projected separation by the support
    radius of the ellipsoid to get a bound on r. Sampling fewer normals can
    weaken the certificate but cannot exclude any ray.
    """
    axis, x, y = frame(az)
    t = np.arange(720) * pi/360
    n = sin(radius)*axis + cos(radius)*(np.cos(t[:,None])*x + np.sin(t[:,None])*y)
    pmin = (np.atleast_2d(origins) @ n.T).min(axis=0)
    out = []
    for i, row in enumerate(bounds):
        support = np.linalg.norm(n*row[3:],axis=1)
        separation = pmin - n @ row[:3]
        q = separation/support
        k = int(q.argmax())
        out.append(dict(id=i,lowerR=float(q[k]),marginMetres=float(separation[k]-support[k]),
                        normal=n[k].tolist(),angleDegrees=k*.5))
    return sorted(out, key=lambda a:a["lowerR"])


def closest(p,d,box):
    """Ray parameter at closest approach, local minimum radius, local speed."""
    v = d/box[3:]
    w = (p-box[:3])/box[3:]
    a = (v*v).sum(axis=-1)
    t = -(w*v).sum(axis=-1)/a
    return t, np.linalg.norm(w+t[...,None]*v,axis=-1), np.sqrt(a)


def upper(r,q,peak):
    """Integrate peak × clamp(5(1−r)) along a chord, setting body=1."""
    r = np.clip(r,1e-12,1.)
    def cap(s):
        h = np.sqrt(np.maximum(0.,s*s-r*r))
        return s*h - r*r*np.arcsinh(h/r)
    return peak*5*(cap(1.)-cap(.8))/q


def radial_floor(bounds, p, d, peak):
    """Exact mask integrals bound every sampled ray independently of noise."""
    tau = np.zeros(len(d))
    hits = np.zeros(len(d),dtype=int)
    for box in bounds:
        t,r,q = closest(p,d,box)
        tau += np.where(t>0,upper(r,q,peak),0.)
        hits += (t>0)&(r<1.)
    return np.exp(-tau), hits


def continuous(bounds, origin, peak, nr=128, nt=512):
    """Conservative full-disc average with solid-angle weights, not a ray count."""
    axis,x,y = frame()
    phi = (np.arange(nt)+.5)*2*pi/nt
    edge = np.linspace(0,RHO,nr+1)
    theta = ((edge[1:]+edge[:-1])/2)[:,None,None]
    d = (np.cos(theta)*axis + np.sin(theta)*(np.cos(phi[:,None])*x + np.sin(phi[:,None])*y))
    # Great-circle distance along the meridian, then the longest parallel.
    # This dominates the deviation in the Cartesian unit direction.
    delta = RHO/(2*nr)+sin(RHO)*pi/nt
    tau = np.zeros((nr,nt))
    exact = np.ones_like(tau,dtype=bool)
    for proof in plane(bounds,origin):
        if proof["lowerR"] > 1:
            continue
        row = bounds[proof["id"]]
        _,r,q = closest(origin,d,row)
        # Any hit has its closest point in the box. Bound t by its far Y.
        tmax = (row[1]+row[4]-origin[1])/(axis[1]-RHO)
        err = delta/min(row[3:])
        lower = r-tmax*err
        tau += upper(lower,q-err,peak)
        exact &= lower >= 1
    w = -np.diff(np.cos(edge))/(1-cos(RHO))
    return dict(cells=nr*nt,meanFloor=float(w@np.exp(-tau).mean(axis=1)),
                clearFractionFloor=float(w@exact.mean(axis=1)),minFloor=float(np.exp(-tau.max())))


def protected(az=22.5):
    # Include the 4 × 4 m neighbourhood of the fixed point at sea level.
    square = [glint(az)+[x,y,0] for x in (-2,2) for y in (-2,2)]
    return np.vstack([prism(),EYE,MIRROR,square])
