"""One-bounce sensitivity to upstream wave crests. Requires NumPy, no Blender.

A forward ray is counted on each ideal receiving plane whose footprint it hits.
Compare the same incident weight with and without a horizon test on the surface.
No blur, per-tread normalization, camera, or propagation through bulk water.
For later maps, pass a dawn-*.json report generated at wave time zero. With
--brief, compute the centre and two grids plus six solar disc directions.
"""
from math import asin, atan2, cos, radians, sin, sqrt, tan, tau
import argparse
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from transfer import literal

SEA = 'water/module.py'
WAVES = literal(SEA,'SWELL') + literal('bench/photons.py','RIPPLES')
STAIRS = literal(SEA,'STAIRS')
SKEW = literal(SEA,'SKEW')
IOR = literal(SEA,'IOR')
KEY = literal('vault.py','KEY')


def sampled(a, e, du, dv):
    # u increases toward the sun. v is perpendicular to it. Restrict deposits
    # to the same padded launch rectangle as maps-r2, but extend the horizon
    # search beyond it by the maximum possible height difference / tan(e).
    sa, ca, se, ce = sin(a), cos(a), sin(e), cos(e)
    x0, x1, y0, y1 = .72-1.95, .72+4.48+1.95, 2.28-1.95, 2.28+5.6+1.95
    assert min(sa,ca,se,ce)>0
    reach = 2*sum(abs(t[0]) for t in WAVES)/tan(e)+du
    u = np.arange(x0*sa+y0*ca+du/2, x1*sa+y1*ca+reach, du)[None,:]
    rows = np.arange(x0*ca-y1*sa+dv/2, x1*ca-y0*sa, dv)
    flux = np.zeros((2,len(STAIRS)))
    for i in range(0,len(rows),32):
        v = rows[i:i+32,None]
        x, y = u*sa+v*ca, u*ca-v*sa
        z, sx, sy = [np.zeros_like(x) for _ in range(3)]
        for amp,wavelength,bearing,phase in WAVES:
            k = tau/wavelength
            kx, ky = k*sin(bearing), k*cos(bearing)
            theta = kx*x+ky*y+phase
            g = amp*np.cos(theta)
            z += amp*np.sin(theta)
            sx += kx*g
            sy += ky*g
        height = z-u*tan(e)
        behind = height < np.maximum.accumulate(height[:,::-1],axis=1)[:,::-1]
        inv = 1/np.sqrt(1+sx*sx+sy*sy)
        c = (se-ce*(sx*sa+sy*ca))*inv
        use = (x>x0)&(x<x1)&(y>y0)&(y<y1)&(c>0)
        t = np.sqrt(IOR*IOR-1+c*c)
        s = ((t-c)/(t+c))**2
        p = ((t-IOR*IOR*c)/(t+IOR*IOR*c))**2
        weight = (1-(s+p)/2)*c/(se*inv)
        f = (t-c)*inv
        dx,dy = (ce*sa-f*sx)/(se+f),(ce*ca-f*sy)/(se+f)
        use &= (dx*dx+dy*dy<12)
        last = -1.
        for j,(end,depth) in enumerate(STAIRS):
            X,Y = x-(z+depth)*dx, y-(z+depth)*dy
            q = Y-SKEW*(X-.9)
            mask = use&(X>.9)&(X<5)&(q>=last)&(q<end)&(Y>2.45)
            flux[0,j] += weight[mask].sum()
            flux[1,j] += weight[mask & behind].sum()
            last = end
    return flux*du*dv


def disc(a,e,r,radial=2,azimuthal=6):
    # Equal areas in solid angle. Alternate a half-step between neighbouring rings.
    for j in range(radial):
        w = 1-(1-cos(r))*(j+.5)/radial
        for k in range(azimuthal):
            phi = tau*(k+.5*(j%2))/azimuthal
            h = sqrt(1-w*w)
            x, y = h*cos(phi), h*sin(phi)
            yield a+atan2(x,w*cos(e)-y*sin(e)), asin(w*sin(e)+y*cos(e))


def bound(mood):
    a,e,_,diameter,_ = KEY[mood]
    a,e,r = radians(a),radians(e),radians(diameter/2)
    span = asin(sin(r)/cos(e))
    # |cos(theta + delta)| <= |cos(theta)| + |delta|, also <= 1.
    slope = sum(abs(A)*tau/L*min(1., abs(cos(b-a))+span) for A,L,b,_ in WAVES)
    return dict(maxDirectionalSlope=slope,minimumSunSlope=tan(e-r))


def summary(flux):
    incident, blocked = flux
    assert (incident>0).all() and (blocked>=0).all() and (blocked<=incident).all()
    return dict(fractions=(blocked/incident).tolist(),pooled=blocked.sum()/incident.sum())


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('map',nargs='?',type=Path)
    parser.add_argument('--brief',action='store_true')
    args=parser.parse_args()
    az,el,_,diameter,_ = KEY['dawn']
    if args.map:
        raw=args.map.read_bytes()
        m=json.loads(raw)
        assert [m['key'][i] for i in ('azimuth','elevation','angle')]==[az,el,diameter]
        WAVES=m['waves']
        STAIRS=m['stairs']
        SKEW=m['skew']
        assert len(STAIRS)==4 and 0<SKEW<1
        assert all(len(v)==4 and v[1]>0 for v in WAVES)
    a,e,r=radians(az),radians(el),radians(diameter/2)
    result = dict(day=bound('day'),dawn=bound('dawn'),bearing=az,elevation=el,diameter=diameter,
                  steps_m=[t[1] for t in STAIRS],amplitudes=len(WAVES))
    if args.map:
        result.update(map=args.map.parent.name+'/'+args.map.name,receipt=sha256(raw).hexdigest(),
                      stairs=STAIRS,skew=SKEW)
    for label,tilt in [('centre',e)] + ([] if args.brief else [('lower',e-r),('upper',e+r)]):
        result[label] = summary(sampled(a,tilt,.002,.006))
    result['coarse'] = summary(sampled(a,e,.004,.012))
    for rings in ((1,) if args.brief else (1,2)):
        paths = disc(a,e,r,rings,6)
        total = sum(sampled(az,el,.004,.012) for az,el in paths)
        result['disc'+str(6*rings)] = summary(total)
    print(json.dumps(result,indent=2))
