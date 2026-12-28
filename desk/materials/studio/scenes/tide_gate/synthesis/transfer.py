"""Geometric checks between benches. Pure Python. No renderer or cache needed."""
import ast
import json
from math import acos, cos, degrees, exp, hypot, radians, sin, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EYE = (0, -3.4, 1.64)
PITCH = 0.012


def literal(file, name):
    """Use only the data declarations, without importing Blender."""
    tree = ast.parse((ROOT / file).read_text(encoding="utf-8"))
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            target = stmt.targets[0]
            if isinstance(target, ast.Name) and target.id == name:
                return ast.literal_eval(stmt.value)
            if isinstance(target, ast.Tuple):
                for i, t in enumerate(target.elts):
                    if isinstance(t, ast.Name) and t.id == name:
                        return ast.literal_eval(stmt.value.elts[i])
    raise ValueError(f"{name} missing from {file}")


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def add(a, b, scale=1):
    return tuple(x + scale*y for x, y in zip(a, b))


def unit(v):
    length = hypot(*v)
    return tuple(x/length for x in v)


def direction(bearing, elevation):
    a, e = radians(bearing), radians(elevation)
    return (sin(a)*cos(e), cos(a)*cos(e), sin(e))


def project(v):
    """Perspective, unshifted 32 mm, horizontal 36 mm, full 16:9 gate, top left."""
    x, y, z = v
    denom = (y + PITCH*z) * 36/32
    return (.5 + x*hypot(1, PITCH)/denom, .5 + (PITCH*y-z)*16/(9*denom))


def clearance(bank, origin, ray):
    """Minimum radius on a forward ray in each unit-ellipsoid coordinate system."""
    def radius(box):
        p = [(c-x)/r for c, x, r in zip(box[:3], origin, box[3:])]
        d = [v/r for v, r in zip(ray, box[3:])]
        t = max(0, dot(p, d)/dot(d, d))
        return hypot(*add(p, d, -t))
    return min((radius(box), i) for i, box in enumerate(bank))


def sun_case(bank, bearing, elevation, radius):
    d = direction(bearing, elevation)
    mirror = (*EYE[:2], -EYE[2])
    glint = add(mirror, d, EYE[2]/d[2])
    test = direction(bearing-.30, elevation)
    offset = degrees(acos(dot(d, test)))
    assert offset < radius
    phase = {}
    targets = literal('air/paths.py', 'TARGETS')
    for key in ('midHull', 'third'):
        mu = dot(d, unit(add(targets[key], EYE, -1)))
        # Phase density relative to isotropic. The same incoming sunlight
        # can receive a different angular weight without a change in extinction.
        phase[key] = {str(g):(1-g*g)/(1+g*g-2*g*mu)**1.5 for g in (.68,.87)}
    return dict(bearing=bearing, elevation=elevation, sunRadius_deg=radius,
                glintXY_m=glint[:2], glintUV=project(add(glint, EYE, -1)),
                phaseRelativeToIsotropic=phase,
                probeBearing=bearing-.30, probeOffset_deg=offset,
                eyeCentre=clearance(bank, EYE, d), mirrorCentre=clearance(bank, mirror, d),
                eyeProbe=clearance(bank, EYE, test), mirrorProbe=clearance(bank, mirror, test))


def through(eye, ray, outer, inner, index, plane):
    """Transmit the primary ray through the near wall of a smooth concentric shell."""
    p = eye
    for radius, eta in ((outer, 1/index), (inner, index)):
        b = dot(p, ray)
        t = -b-sqrt(b*b - dot(p, p) + radius*radius)
        assert t > 0
        p = add(p, ray, t)
        n = unit(p)
        ci = -dot(ray, n)
        ct = sqrt(1 - eta*eta*(1-ci*ci))
        ray = add(tuple(eta*x for x in ray), n, eta*ci-ct)
        assert abs(hypot(*ray)-1) < 1e-10
    return add(p, ray, (plane-p[1])/ray[1])


def scale_marks():
    sphere = literal('signal/module.py', 'CENTRE')
    assert sphere == literal('glass/module.py', 'CENTRE')
    outer, inner, index = (literal('glass/module.py', k) for k in ('OUTER','INNER','CROWN'))
    plane = literal('signal/module.py', 'SCALE')/1000
    cx, cy, cz = add(sphere, EYE, -1)
    distance = hypot(cx, cy)
    u = (cy/distance, -cx/distance, 0)
    v = (cx/distance, cy/distance, 0)
    eye = (0, -distance, -cz)

    def film(q):
        return project(add(add((0, 0, q[2]), u, q[0]), v, q[1]))

    for mm in (-174, -224):
        mark = (mm/1000, plane, 0)
        raw = unit(add(mark, eye, -1))
        assert hypot(*add(through(eye, raw, outer, inner, 1, plane), mark, -1)) < 1e-10
        hit = through(eye, raw, outer, inner, index, plane)
        # Find the camera ray that reaches the original mark. Fixed-point solve
        # on the initial aim point in the scale plane, for this weak deviation.
        aim = mark
        for _ in range(10):
            q = unit(add(aim, eye, -1))
            end = through(eye, q, outer, inner, index, plane)
            aim = add(aim, add(mark, end, -1))
        assert hypot(*add(mark, end, -1)) < 1e-9
        yield dict(mark_mm=mm, errorIfBareRay_mm=1000*hypot(*add(hit, mark, -1)),
                   bareUV=film(raw), shellUV=film(q))


def main():
    bank = literal('sky/module.py', 'BANK')
    a, e, _, diameter, _ = literal('vault.py', 'KEY')['dawn']
    cases = [sun_case(bank, angle, e, diameter/2) for angle in (25, a)]
    u0, v0 = cases[0]['glintUV']
    u1, v1 = cases[1]['glintUV']
    fast, slow = literal('signal/clock.py','STORED_S')
    fractions = {str(w): w*exp(-60/fast)+(1-w)*exp(-60/slow)
                 for w in (literal('signal/clock.py','FAST_WEIGHT'), .5)}
    results = dict(sun=cases, shift1600_px=[1600*(u1-u0),900*(v1-v0)],
                   ivory=list(scale_marks()), storedFractionAt60s=fractions)
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
