"""Independent ray test of the T1 profiles. No bpy or render needed."""
from math import acos, cos, degrees, dist, exp, pi, radians, sin, sqrt
from .module import _banks

EYE = (0., -3.4, 1.64)
A, E = radians(25.), radians(8.2)
SUN = (sin(A)*cos(E), cos(A)*cos(E), sin(E))
TARGETS = {
    'first': (7.4, 12.4, 1.18), 'second': (14.5, 32.4, 1.18),
    'third': (22.3, 56.6, 1.18), 'gate': (21.5, 65, 7.4),
    'midHull': (1.8, 14.5, .65), 'keel': (1.8, 14.5, .49),
    'cabin': (1.8, 14.5, 1.12), 'sail': (1.8, 14.5, 1.53),
    'spring': (-3.9, 19, .9), 'beam': (18.6, 56.9, 3.36),
    'nearTower': (34.5, 123, 10.5), 'farTower': (68.4, 194, 11.5),
}


def dot(a, b):
    return sum(u*v for u, v in zip(a, b))


def view(target, origin=EYE):
    return tuple((t-e)/dist(target, origin) for t, e in zip(target, origin))


def segment(bank, target, origin=EYE):
    """Complete the square in 1-|v+t*u|². Clip to the actual sensor ray."""
    u = tuple(d/r for d, r in zip(view(target, origin), bank.radii))
    v = tuple((e-c)/r for e, c, r in zip(origin, bank.centre, bank.radii))
    k = dot(u, u)
    t0 = -dot(v, u)/k
    h = 1-dot(v, v)+k*t0*t0
    if h <= 0:
        return None
    hw = sqrt(h/k)
    left, right = max(-hw, -t0), min(hw, dist(target, origin)-t0)
    if left < right:
        return left, right, h, k
    return None


def tau(bank, target, origin=EYE):
    """Exact only for the smooth forebank. Never substitute for textured mist."""
    assert not bank.texture
    ab = segment(bank, target, origin)
    if not ab:
        return 0.
    a, b, h, k = ab

    def integral(t):
        return bank.extinction*(t*h*h - (2/3)*h*k*t**3 + (k*k/5)*t**5)

    return integral(b)-integral(a)


def quadrature(bank, target, n):
    assert not bank.texture
    step = dist(EYE, target)/n
    direction = view(target)
    xyz = tuple(zip(EYE, direction, bank.centre, bank.radii))
    acc = 0.
    for j in range(n):
        t = (j+.5)*step
        r2 = sum(((e+d*t-c)/r)**2 for e, d, c, r in xyz)
        acc += max(0., 1-r2)**2
    return acc * step * bank.extinction


def sun_only(bank, target, n):
    """Single scatter from a collimated key. Only the forebank is present.

    Green radiance per unit incident green irradiance, sr^-1. Account for
    self-shadow to the source as well as loss en route to the lens.
    """
    assert not bank.texture
    d = view(target)
    mu, g = dot(d, SUN), bank.g
    phase = (1-g*g)/(4*pi*(1+g*g-2*g*mu)**1.5)
    ds = dist(EYE, target)/n
    integral = 0.
    for j in range(n):
        x = tuple(e+(j+.5)*ds*u for e, u in zip(EYE, d))
        r2 = sum(((v-c)/r)**2 for v,c,r in zip(x, bank.centre, bank.radii))
        if r2 >= 1:
            continue
        end = tuple(v+20*u for v, u in zip(x, SUN))
        transmission = exp(-tau(bank, x)-tau(bank, end, x))
        integral += bank.extinction*(1-r2)**2*transmission
    return integral*ds*phase*bank.albedo[1]


def prediction():
    high, low = _banks(False, False), _banks(True, True)
    for settled in (False, True):
        for a, b in zip(_banks(settled, False), _banks(settled, True), strict=True):
            assert a._replace(g=b.g) == b
    assert high[1:] == _banks(True, False)[1:]
    result = {}
    for key, target in TARGETS.items():
        mu = dot(view(target), SUN)
        rec = dict(xyz=target, distance_m=dist(EYE, target), degrees=degrees(acos(mu)))
        if key in ('first', 'second', 'third', 'midHull', 'keel', 'cabin', 'sail'):
            rec['hgOverIsotropic'] = [(1-g*g)/(1+g*g-2*g*mu)**1.5
                                      for g in (high[0].g, low[0].g)]
        for label, banks in (('high', high), ('low', low)):
            names = [b.name for b in banks if segment(b, target)]
            rec[label] = dict(support=names)
            if not any(segment(b, target) for b in banks[1:]):
                depth = tau(banks[0], target)
                q = [quadrature(banks[0], target, n) for n in (1024, 2048)]
                assert max(abs(estimate-depth) for estimate in q) < 1e-7
                rec[label].update(tau=depth, direct=exp(-depth), midpoint=q)
                if key in ('midHull', 'keel', 'cabin', 'sail'):
                    hg = []
                    for g in (high[0].g, low[0].g):
                        profile = banks[0]._replace(g=g)
                        coarse, fine = (sun_only(profile, target, n) for n in (256, 512))
                        assert abs(coarse-fine) < 1e-7
                        hg.append(fine)
                    rec[label]['greenPerIrradiance'] = hg
        result[key] = rec
    assert abs(result['midHull']['high']['tau']-result['midHull']['low']['tau']) < 1e-12
    for target in ('first', 'gate'):
        assert all(result[target][k]['support'] == [] for k in ('high', 'low'))
    for z in (.225, .446, .65, .84, 1.18, 1.65):
        assert not any(segment(b, (7.4, 12.4, z)) for b in high + low)
    for key in ('second', 'third', 'spring', 'beam'):
        assert result[key]['low']['support']
    # Snapshot of the primary assembly's GATE in port.py. The optical exit
    # is 1.56 pupil radii along the centreline. Only test geometric overlap.
    pupil, aim = (14.86, 62.76, 7.77), (20.3, 49., 1.02)
    start = tuple(p+1.56*.271*d for p, d in zip(pupil, view(aim, pupil)))
    patch = next(bank for bank in low if bank.name == 'Lantern reach')
    a, b, _, _ = segment(patch, aim, start)
    result['hostBeam'] = dict(exit=start, aim=aim, chord_m=b-a)
    assert 12.69 < b-a < 12.70
    return result


if __name__ == '__main__':
    import json
    print(json.dumps(prediction(), indent=2))
