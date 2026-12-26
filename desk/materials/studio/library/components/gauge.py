"""One local-mm mechanism. The host supplies resolved values, materials and placement."""
from math import cos, pi, radians, sin, tau
import re

import bpy

from .machining import Part, link, polar
from .mechanism import FRAMES, JOINTS, SPEC, active_parts, pose


def screw(p, x, y, radius, base, angle, metal="steel"):
    """Counterbore, shoulder and two solid cheeks separated by a recessed slot."""
    r, z = radius, base
    p.disk(x, y, r*1.25, z-.12*r, z+.04*r, "shadow", .04*r)
    p.disk(x, y, r*1.17, z, z+.13*r, "movement", .035*r, r*.98)
    p.disk(x, y, r*.97, z+.01*r, z+.17*r, "shadow", .05*r)
    for a in (angle, angle + pi):
        path = [(x + r*.95*cos(a + .115 + (pi-.23)*i/16),
                 y + r*.95*sin(a + .115 + (pi-.23)*i/16)) for i in range(17)]
        p.prism(path, z+.13*r, z+.42*r, metal, .075*r)


def jewel(p, x, y, r, base):
    p.lathe(x, y, [(r*1.28, base-.12*r), (r*1.26, base+.16*r), (r*1.15, base+.27*r),
                   (r, base+.29*r), (r*.94, base+.21*r), (r*.94, base-.12*r)], "housing", n=48)
    p.lathe(x, y, [(r, base), (r, base+.29*r), (r*.79, base+.62*r),
                   (r*.44, base+.78*r), (0, base+.78*r)], "jewel", n=12, smooth=False)


def _case(p, level):
    # The rear annulus and the plate feet are coplanar at the host attachment.
    p.disk(0, 0, 18.2, 0, 1.05, "shadow", .22)
    p.lathe(0, 0, [(18.2, .5), (18.9, .62), (19.55, .91), (19.91, 1.27),
                   (20, 1.75), (20, 2.26), (19.82, 2.54), (19.32, 2.72),
                   (18.4, 2.77), (18.1, 2.4), (0, 2.4), (0, .5)], "movement")
    p.band(19.73, 18.75, 2.57, 2.97, "steel", .11)
    p.disk(0, 0, 18.85, 2.36, 7.59, "housing", .28)
    p.band(19.12, 18.78, 3.2, 5.79, "movement", .11)
    p.bead(0, 0, 19.04, 5.78, .16, "housing")
    p.band(19.5, 18.56, 6.09, 6.62, "shadow", .15)
    p.band(19.86, 18.6, 6.53, 7.42, "housing", .23)
    p.band(19.44, 16.38, 7.39, 10.1, "movement", .15)
    if level >= 3:
        p.knurl(0, 0, 19.97, .44, 144, 7.54, 9.88, "housing")
    p.band(19.64, 18.54, 9.81, 10.25, "steel", .11)


def _bezel(p):
    p.lathe(0, 0, [(19.15, 9.97), (19.57, 10.13), (19.64, 10.42),
                   (19.54, 10.86), (19.31, 11.08), (19.11, 11.19),
                   (17.91, 11.25), (17.52, 11.31), (17.28, 11.5),
                   (17.19, 11.78), (17.14, 11.94), (17.02, 12.02),
                   (16.71, 12.02), (16.48, 11.94), (16.39, 11.68),
                   (16.38, 11.46), (16.13, 11.21), (16.13, 9.97)], "housing")
    p.band(16.55, 16.12, 8.06, 11.04, "movement", .09)
    p.band(16.6, 16.0, 11.04, 11.47, "shadow", .085)
    p.band(16.78, 16.08, 11.48, 11.81, "steel", .09)
    p.bead(0, 0, 19.17, 11.145, .083, "movement")
    p.bead(0, 0, 17.52, 11.326, .108, "movement")
    p.bead(0, 0, 16.52, 11.965, .096, "steel")


def _crystal(p):
    # Two distinct spherical surfaces, closing at the retaining lip.
    def cap(r):
        return (96**2 - r**2)**.5 - (96**2 - 16.4**2)**.5
    radii = [16.4 * i / 32 for i in range(33)]
    profile = [(r, cap(r)) for r in radii] + [(r, .85 + cap(r)) for r in reversed(radii)]
    p.lathe(0, 0, profile, "cover")


def _dial(p):
    p.disk(0, 0, 16.6, 7.48, 8.0, "face", .14)
    p.band(16.53, 15.92, 7.92, 8.15, "housing", .064)
    p.bead(0, 0, 15.9, 8.08, .078, "steel")
    p.band(3.12, 2.74, 7.98, 8.13, "movement", .052)
    p.bead(0, 0, 2.83, 8.12, .046, "housing")
    p.disk(0, 0, 1.15, 7.9, 9.07, "steel", .12)


def _stops(p):
    start, stop = radians(-135), radians(135)
    # Keep both luminous ends inside the sight line of the retaining lip.
    p.wire([polar(start + (stop-start)*i/180, 14.74) for i in range(181)], 8.024, .115, "housing")
    for a in (start, stop):
        x, y = polar(a, 13.66)
        p.disk(x, y, 1.29, 7.98, 8.15, "housing", .049)
        p.disk(x, y, 1.06, 8.14, 8.28, "ivory", .044)


def _graduations(p):
    for i in range(1, 50):
        a = radians(-135 + 270*i / 50)
        if i % 5 == 0:
            w, h = (.77, 2.45) if i == 25 else (.52, 2.08)
            p.bar(*polar(a, 15.35-h/2), w, h, 8.02, 8.20, "ivory", .048, a)
        elif i not in (1, 49):
            p.bar(*polar(a, 14.87), .18, .99, 8.0, 8.146, "housing", .034, a)


def _numbers(p):
    for i in range(0, 101, 20):
        x, y = polar(radians(-135 + 2.7*i), 10.77 if i in (0, 100) else 11.7)
        p.text(str(i), x, y, 8.058, 1.72, "ivory")
    p.text("NOCTURNE", 0, 6.7, 8.04, 1.38, "housing", 1.14)


def _hand(p, level):
    # Clearance is measured from the entire swept silhouette, including the tail.
    # This profile faces twelve o'clock at rest. The parent carries the joint.
    if level >= 3:
        p.disk(0, -4.43, 1.04, .08, .67, "housing", .075, .58)
        p.bar(0, -2.35, .59, 2.85, .09, .58, "housing", .088)
    outline = [(-1.04, .18), (-1.24, 3.3), (-1.1, 7.35), (-1.4, 9.1), (0, 14.42),
               (1.4, 9.1), (1.1, 7.35), (1.24, 3.3), (1.04, .18)]
    p.prism(outline, 0, .48, "housing", .105)
    p.prism([(-.96, .64), (-1.01, 3.16), (-.89, 7.68), (-1.13, 9.05),
             (0, 13.99), (1.13, 9.05), (.89, 7.68), (1.01, 3.16), (.96, .64)],
            .45, .68, "pointer", .054)
    p.prism([(-.58, 1.67), (-.6, 7.64), (-.77, 9.05), (0, 13.63),
             (.77, 9.05), (.6, 7.64), (.58, 1.67)], .66, .775, "ivory", .025)
    p.disk(0, 0, 2.39, .03, .81, "movement", .18)
    if level >= 3:
        p.knurl(0, 0, 2.48, .16, 44, .23, .86, "housing")
    p.disk(0, 0, 2.26, .72, 1.14, "housing", .13)
    p.disk(0, 0, 1.92, 1.12, 1.28, "shadow", .047)
    p.bead(0, 0, 1.93, 1.28, .089, "steel")
    if level >= 3:
        p.disk(0, 0, 1.59, 1.27, 1.43, "movement", .04)
        jewel(p, 0, 0, 1.08, 1.43)
    else:
        p.disk(0, 0, 1.08, 1.21, 1.57, "steel", .12)


def _engraving(p):
    # Two nested, intersecting engine-turned lines. Keep them out of the numeral track.
    for sign in (-1, 1):
        p.wire([polar(a, 18.29 + sign*.25*sin(88*a))
                for a in (tau*i/1232 for i in range(1232))], 11.24, .047, "movement", True)
    p.bead(0, 0, 18.85, 11.22, .044, "steel")
    p.bead(0, 0, 17.89, 11.267, .043, "shadow")
    for side in (-1, 1):
        for sign in (-1, 1):
            p.wire([polar(side*a, 9.53 + sign*.2*sin(36*a))
                    for a in (.584 + i*1.72/312 for i in range(313))], 8.015, .048, "housing")
        for a in (.584, 2.304):
            p.disk(*polar(side*a, 9.53), .18, 7.988, 8.1, "housing", .025)
    for r in (3.87, 4.12):
        p.bead(0, 0, r, 8.02, .04, "housing")
    for i in range(8):
        a = i*tau/8
        points = [polar(a+da, r) for da, r in (
            (-.66, .38), (0, 1.57 if i%2 == 0 else .88), (.66, .38), (0, .12))]
        p.prism([(x, y-11.96) for x, y in points], 8.001, 8.134, "housing", .028)
    for side in (-1, 1):
        for i in range(3):
            p.disk(side*(2.14+.68*i), -11.96, .16-.032*i, 8, 8.11, "housing", .024)


def _hardware(p):
    for i in range(8):
        a = tau*(i+.5)/8
        x, y = polar(a, 18.39)
        p.disk(x, y, .88, 11.14, 11.33, "housing", .05)
        screw(p, x, y, .65, 11.33, (i*2.319+.51) % pi)


def set_reading(root, reading):
    """Pose this instance in place. The balance assembly is intentionally static."""
    rotations = pose(reading)
    if root.get("componentId") != SPEC["id"]:
        raise ValueError(f"Expected {SPEC['id']} root")
    for obj in root.children:
        joint = obj.get("jointId")
        if joint:
            obj.rotation_euler.z = radians(rotations[joint])
    root["reading"] = reading
    root["pointerClockwiseDeg"] = -rotations["reading"]


def build(values, mats):
    """Build inside the current scene without modifying any host, camera or world."""
    level = values.get("gauge.construction", 5)
    ornament = values.get("gauge.ornament", "dense")
    label = values.get("gauge.label", "VOLUME")
    reading = values.get("gauge.reading", 65)
    if type(level) is not int or not 1 <= level <= 5:
        raise ValueError("gauge.construction must be an integer in [1, 5]")
    if ornament not in ("sparse", "dense"):
        raise ValueError("gauge.ornament must be sparse or dense")
    if not isinstance(label, str) or len(label) > 12 or re.search(
            r"[\x00-\x1f\x7f-\x9f\u2028\u2029\ud800-\udfff]", label):
        raise ValueError("gauge.label must be a single line of up to 12 characters")
    pose(reading)
    for slot in SPEC["slots"]:
        if not isinstance(mats.get(slot["id"]), bpy.types.Material):
            raise ValueError(f"Missing material for gauge slot {slot['id']}")

    root = link(SPEC["id"])
    root["componentId"] = SPEC["id"]
    root["construction"] = level
    root["ornament"] = ornament
    builders = {
        "case": lambda p: _case(p, level),
        "bezel": _bezel, "dial": _dial, "crystal": _crystal,
        "scale.stops": _stops, "scale.graduations": _graduations, "scale.numbers": _numbers,
        "scale.label": lambda p: p.text(label, 0, -7.45, 8.055,
                                        min(2.06, 11.96/max(1, len(label))), "ivory", 1.1),
        "hand": lambda p: _hand(p, level),
        "engraving": _engraving, "bezel.hardware": _hardware
    }
    if level >= 4:
        from .movement import side_parts
        builders.update(side_parts)
    by_part = {j["part"]: j for j in JOINTS.values()}
    for key, definition in active_parts(level, ornament).items():
        origin = FRAMES[definition.get("attachment", "mount.back")]
        p = Part(root, definition, origin, mats)
        joint = by_part.get(key)
        if joint:
            p.obj["jointId"] = joint["id"]
            if "limitsDeg" in joint:
                limit = p.obj.constraints.new("LIMIT_ROTATION")
                limit.owner_space = "LOCAL"
                limit.use_limit_z = True
                limit.min_z, limit.max_z = map(radians, joint["limitsDeg"])
        builders[key](p)
        p.finish()
    set_reading(root, reading)
    return root
