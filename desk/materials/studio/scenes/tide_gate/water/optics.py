"""Spectral samples, not colour matching functions. Lengths m, wavelengths nm."""
from math import cos, exp, hypot, radians, sqrt

NM = (650, 550, 450)
ZERO = (0., 0., 0.)
# Pope & Fry 1997, table 3. Morel & Prieur 1977, table 1 for b only.
PURE_A = (.340, .0565, .00922)
PURE_B = (.00071, .0015, .0035)
# Ambarwulan §3.2.1, January 2009. Dissolved matter, no particles added.
MOUTH_A = tuple(a + .473*exp(-.013*(nm-440)) for nm, a in zip(NM, PURE_A))


def direct(a, b, length):
    return [exp(-(ai+bi)*length) for ai, bi in zip(a,b)]


def sight(x, y, d, n=1.333):
    """Air/water crossing of a flat interface for a submerged point (x,y,-d).
    Returns normalised full-frame (u,v) from top-left and a refracted sun estimate.
    """
    h, dy = 1.64, y+3.4
    r = hypot(x,dy)
    low, high = 0., r
    for _ in range(60):
        t = .5*(low+high)
        if t+d*t/sqrt(n*n*h*h+(n*n-1)*t*t) > r:
            high=t
        else:
            low=t
    xx, yy = x*t/r, dy*t/r
    denom = yy-.012*h
    u = .5+xx*hypot(1,.012)/(1.125*denom)
    v = .5+(h+.012*yy)/(1.125*9/16*denom)
    out = hypot(d,r-t)
    down = d/sqrt(1-(cos(radians(8.2))/n)**2)
    ci, ct = h/hypot(h,t), sqrt(1-(t/(n*hypot(h,t)))**2)
    fr = .5*((ci-n*ct)/(ci+n*ct))**2+.5*((ct-n*ci)/(ct+n*ci))**2
    return dict(uv=[u,v], return_m=out, down_m=down, fresnel=fr)


def probes(edges, skew, a, b):
    rows = []
    for q,depth in edges:
        def point(offset, height=0.):
            x = .9+12.5*4.1/32
            return sight(x,q+skew*(x-.9)-offset,depth-height)
        edge, slab = point(.165, .008), point(.39)
        path = slab['return_m']+slab['down_m']
        rows.append(dict(depth_m=depth, slab=slab, edge=edge,
                         idealDirect=direct(a,b,path)))
    return rows
