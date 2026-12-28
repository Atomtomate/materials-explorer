"""Independent smooth, lossless reference in air. No Blender dependencies."""
import cmath
import json
from math import asin, degrees, cos, sin, sqrt, radians, tau

A, B = .398, .382
N, F, W = 1.52, 1.38, 1.333
D = 550 / (4*F)


def interface(n1, n2, s1):
    """Signed s and p reflection amplitudes below critical incidence."""
    s2 = n1 * s1 / n2
    c1, c2 = sqrt(1 - s1*s1), sqrt(1 - s2*s2)
    s = (n1*c1 - n2*c2) / (n1*c1 + n2*c2)
    p = (n2*c1 - n1*c2) / (n2*c1 + n1*c2)
    return s, p


def power(amplitudes):
    return sum(abs(r)**2 for r in amplitudes) / 2


def coating(angle, wavelength, thickness=D):
    """One smooth external air/film/glass interface. All lengths in nm."""
    s = sin(radians(angle))
    entrance = interface(1, F, s)
    exit_ = interface(F, N, s/F)
    phase = cmath.exp(2j * tau * F * thickness * cos(asin(s/F)) / wavelength)
    return power((a + b*phase) / (1 + a*b*phase) for a,b in zip(entrance,exit_))


def wall(b):
    """A ray with distance of closest approach b to C, before refraction."""
    assert 0 <= b < A
    inside = b / N
    length = sqrt(A*A - inside**2) - sqrt(B*B - inside**2)
    outer = power(interface(1, N, b/A))
    inner = 1 if b >= B else power(interface(N, 1, inside/B))
    return dict(b_mm=b*1000, incidence_deg=degrees(asin(b/A)), path_mm=1000*length,
                R_out=outer, R_in=inner, direct_one_wall=(1-outer)*(1-inner))


def reference():
    samples = [wall(b) for b in (0, .135, .30, .36, .38, .382, .39)]
    angles = []
    for deg in (0, 20, 45, 60, 70):
        bare = power(interface(1, N, sin(radians(deg))))
        assert abs(bare - coating(deg, 550, thickness=0)) < 1e-12
        angles.append(dict(deg=deg, bare=bare,
                           film={str(w): coating(deg, w) for w in (450, 550, 650)}))
    assert abs(coating(0, 550) - ((N-F**2)/(N+F**2))**2) < 1e-12
    assert abs(samples[0]['path_mm'] - 16) < 1e-10
    assert all(r['direct_one_wall'] == 0 for r in samples[-2:])
    return dict(ideal_wall=samples, first_interface=angles,
                outer_incidence_limit_deg=degrees(asin(B/A)),
                bare_air_water=power(interface(1,W,0)),
                bare_water_glass=power(interface(W,N,0)))


if __name__ == '__main__':
    print(json.dumps(reference(), indent=2))
