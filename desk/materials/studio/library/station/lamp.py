"""A rear-mounted signal lamp. All dimensions below are local millimetres."""
import json
from math import cos, pi, radians, sin, sqrt, tau
from pathlib import Path
from types import SimpleNamespace

import bpy
from mathutils import Vector

from library.components import gauge
from library.components.machining import Part, link, polar

SPEC = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8"))
FRAMES = {f["id"]: f["originMm"] for f in SPEC["attachments"]}
CAST = "lampHousing"


def screw(part, x, y, radius, base, angle):
    """Reuse the gauge's recessed screw but turn its washer from this fitting's alloy."""
    alloy = CAST if CAST in part.slots else "hardware"

    def disk(u, v, r, lo, hi, slot, *args):
        part.disk(u, v, r, lo, hi, alloy if slot == "movement" else slot, *args)

    gauge.screw(SimpleNamespace(disk=disk, prism=part.prism), x, y, radius, base, angle)


def _barrel(p):
    p.disk(0, 0, 16.92, 0, .93, "shadow", .17)
    p.lathe(0, 0, [(0, .67), (17.52, .67), (17.86, .92), (18, 1.21),
                    (18, 1.66), (17.95, 1.8), (17.6, 2.03), (17.49, 2.31),
                    (17.37, 2.47), (16.15, 2.61), (15.96, 2.84),
                    (15.52, 3.9), (15.05, 4.1), (12.52, 4.1), (12.5, 2.2), (0, 2.2)], CAST)
    p.bead(0, 0, 17.68, 2.04, .086, "steel")
    p.band(16.04, 12.44, 3.32, 5.55, "shadow", .16)
    p.band(16.28, 15.65, 3.39, 3.8, "steel", .11)
    p.band(16.44, 15.35, 5.06, 5.64, CAST, .18)
    p.knurl(0, 0, 16.11, .38, 84, 3.89, 5.02, CAST)
    # Opposed closure ears, fitted to the hinge and catch on the front rim.
    for sign in (-1, 1):
        p.bar(16.55*sign, 0, 4.35, 6.0, 1.96, 7.66, CAST, .68)
        p.bar(16.6*sign, 0, 4.42, 4.55, 7.63, 8.16, "shadow", .15)
        p.bar(16.5*sign, 0, 4.45, 5.75, 8.15, 9.16, CAST, .26)
        screw(p, 17.43*sign, 0, .83, 9.16, .37 - .74*sign)


def _reflector(p):
    # Polished facets return the hot central button as a fan of narrow glints.
    p.disk(0, 0, 12.6, 2.12, 3.2, "shadow", .09)
    p.lathe(0, 0, [(4.16, 2.57), (12.62, 2.57), (12.62, 8.8),
                    (12.3, 8.8), (11.89, 8.51), (11.04, 7.1),
                    (9.96, 5.97), (8.31, 4.86), (6.6, 4.05), (4.16, 3.37)],
            "steel", n=48, smooth=False)
    p.band(4.79, 3.96, 3.37, 3.85, "shadow", .075)
    p.bead(0, 0, 4.65, 3.89, .126, "steel")
    p.lathe(0, 0, [(0, 3.31), (4.05, 3.31), (4.35, 3.92), (4.45, 4.67),
                    (4.32, 5.52), (4.01, 6.32), (3.4, 7.2), (2.55, 7.87),
                    (1.62, 8.34), (.73, 8.55), (0, 8.6)], "lampCore", n=96)


def _optic(p):
    """Closed pressed glass. Six polished Fresnel steps surround a convex bull's-eye."""
    def lens(r):
        return 6.8 + sqrt(16.25**2 - r*r) - 16.25

    # A shallow fluted concave reverse scatters the silvered reflector.
    section = [(0, 3.46, 0)]
    for i in range(1, 15):
        t = i/14
        section.append((12.07*t, 3.46 - 3.45*t*t, .094*sin(pi*t)))
    section += [(12.23, 0, 0), (12.35, .14, 0), (12.35, 1.02, 0), (12.26, 1.21, 0)]
    for j in range(6):
        outer = 12.16-j*1.41
        for offset, sag in ((0, -.19), (.09, -.2), (.14, -.16), (.56, .06),
                            (1.04, .22), (1.24, .24), (1.3, .18), (1.34, -.12)):
            r = outer-offset
            section.append((r, lens(r)+sag, 0))
    section.extend((3.7*i/14, lens(3.7*i/14), 0) for i in range(14, -1, -1))
    vertices, faces, rings = [], [], []
    rays = [(cos(a), sin(a), cos(40*a)) for a in (i*tau/240 for i in range(240))]
    for radius, z, depth in section:
        start = len(vertices)
        if radius == 0:
            vertices.append((0, 0, z))
            rings.append([start]*len(rays))
        else:
            vertices.extend((radius*x, radius*y, z + depth*c) for x, y, c in rays)
            rings.append([start+i for i in range(len(rays))])
    for a, b in zip(rings, rings[1:]):
        faces.extend(tuple(dict.fromkeys((a[i-1], a[i], b[i], b[i-1]))) for i in range(len(rays)))
    p.mesh(vertices, faces, "lampLens", smooth=True)


def _retainer(p):
    p.band(16.5, 12.54, 5.41, 8.03, CAST, .19)
    p.band(16.87, 16.12, 5.99, 6.82, "steel", .085)
    p.band(16.77, 16.14, 6.18, 6.68, "shadow", .062)
    p.band(16.62, 12.24, 7.92, 8.83, "shadow", .15)
    p.lathe(0, 0, [(12.42, 8.58), (16.26, 8.58), (16.55, 8.74),
                    (16.62, 9.05), (16.47, 9.38), (16.16, 9.55),
                    (14.24, 9.7), (13.73, 9.83), (13.52, 10.18),
                    (13.29, 10.36), (13.12, 10.4), (12.8, 10.4), (12.42, 10.06)], CAST)
    p.bead(0, 0, 15.97, 9.57, .086, "steel")
    # The glass rests on a 9 mm annulus. Allow .04 mm radial clearance at
    # the retaining sleeve so that the optic has a single optical boundary.
    p.band(12.81, 11.99, 8.76, 9, "steel", .054)
    p.band(12.67, 12.39, 9, 10.13, "shadow", .073)
    p.bead(0, 0, 12.5, 10.17, .15, "steel")
    for i, deg in enumerate((-103, 103, 145, -145)):
        screw(p, *polar(radians(deg), 14.82), .71, 9.65, (i*2.519+.43) % pi)
    # A low cast clasp keeps the retaining ring from springing open.
    p.bar(0, -14.84, 5.7, 2.7, 9.51, 10.17, CAST, .22)
    p.bar(0, -14.89, 2.26, 3.68, 10.15, 10.76, "steel", .16)
    screw(p, 0, -15.48, .55, 10.76, -.4)


def _rod(p, path, radius, slot, sides=12):
    """A round section swept normal to a curved rail, including its return bends."""
    vertices, faces = [], []
    axis = Vector((0, 0, 1))
    for i, point in enumerate(path):
        vec = Vector(point)
        tangent = (Vector(path[min(len(path)-1, i+1)])-Vector(path[max(0, i-1)])).normalized()
        axis = (axis - tangent*axis.dot(tangent)).normalized()
        radial = tangent.cross(axis)
        vertices.extend(tuple(vec + radius*(cos(a)*axis + sin(a)*radial))
                        for a in (tau*k/sides for k in range(sides)))
        if i:
            prev = (i-1)*sides
            for j in range(sides):
                a, b = prev+j, prev+(j+1) % sides
                faces.append((a, b, b+sides, a+sides))
    faces.extend((tuple(reversed(range(sides))), tuple(range(len(vertices)-sides, len(vertices)))))
    p.mesh(vertices, faces, slot, smooth=True)


def _visor(p):
    # Pressed weather hood with a rolled edge, side returns and a blackened lining.
    outer, inner, lip = [], [], []
    faces = []
    for i in range(97):
        a = radians(64*(i/48-1))
        crown = (1 - (i/48-1)**2)**1.15
        h = 10.1 + 9.65*crown
        r = 15.06 + 2.03*crown
        for body, delta in ((outer, 0), (inner, -.5)):
            body.extend([(*polar(a, 14.74+delta), 9.48), (*polar(a, r+delta), h)])
        lip.append((*polar(a, r-.21), h))
        if i:
            k = i*2
            faces.append((k-2, k-1, k+1, k))
    n = len(outer)
    bounds = []
    for i in range(0, n-2, 2):
        bounds.extend([(i, i+2, n+i+2, n+i), (i+1, n+i+1, n+i+3, i+3)])
    bounds.extend([(0, n, n+1, 1), (n-2, n-1, 2*n-1, 2*n-2)])
    p.mesh(outer + inner, faces + bounds, CAST, smooth=True)
    p.mesh(inner, [tuple(reversed(f)) for f in faces], "shadow", smooth=True)
    _rod(p, lip, .35, CAST)
    _rod(p, [(x*.995, y*.995, z-.48) for x,y,z in lip], .113, "steel", 8)
    for sign in (-1, 1):
        # The two guards bow out in front of the glass, not through its surface.
        rail = [(sign*(9.25 - .92*cos(a)), 10.57*sin(a), 10.28+5.64*cos(a))
                for a in ((i/48-.5)*pi for i in range(49))]
        _rod(p, rail, .34, CAST)
        for x, y, _ in (rail[0], rail[-1]):
            p.disk(x, y, .89, 9.53, 10.18, "shadow", .11)
            p.disk(x, y, .76, 10.08, 10.45, CAST, .095)
            p.disk(x, y, .52, 10.28, 10.82, "steel", .078)
        x, y = polar(radians(sign*70), 14.91)
        p.disk(x, y, 1.17, 9.51, 10.04, CAST, .11)
        screw(p, x, y, .71, 10.04, .61*sign)


def build(values, mats):
    """Create the reusable lamp in its own local frame. Binding controls the emitted light."""
    power, lens = values["lamp.power"], values["lamp.lens"]
    if type(power) not in (int, float) or not 0 <= power <= 1:
        raise ValueError("lamp.power must be a number in [0,1]")
    if lens not in ("amber", "green", "ruby"):
        raise ValueError("Unknown lamp lens")
    for slot in SPEC["slots"]:
        if not isinstance(mats.get(slot["id"]), bpy.types.Material):
            raise ValueError("Missing material for lamp slot " + slot["id"])
    root = link(SPEC["id"])
    root["componentId"] = SPEC["id"]
    root["lens"], root["power"] = lens, power
    builders = {"barrel": _barrel, "reflector": _reflector, "optic": _optic,
                "retainer": _retainer, "visor": _visor}
    for definition in SPEC["parts"]:
        origin = FRAMES[definition.get("attachment", "mount.back")]
        p = Part(root, definition, origin, mats)
        builders[definition["id"]](p)
        p.finish()
    return root
