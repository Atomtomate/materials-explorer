"""Removable plates, two external gears, and a separate static spring barrel."""
from math import cos, pi, sin, tau

from .gauge import jewel, screw
from .machining import circle, contour, polar
from .mechanism import FRAMES, JOINTS, SPEC, tooth_path

# Backplates fit on the central shoulder. The right edge follows two pitch circles,
# the left carries a balance and a transverse winding stem.
RIGHT = contour(
    (11.8, 14.4), (19.8, 14.4),
    (24.3, 14.4, 23.9, 12.2, 27.3, 11.6),
    (30.4, 11.1, 32.25, 8.53, 32.85, 6.03),
    (33.48, 3.04, 34.46, -.58, 34.46, -4.42),
    (34.46, -7.58, 32.36, -9.72, 29.78, -10.58),
    (26.89, -11.54, 26.34, -13.94, 22.26, -13.94),
    (11.8, -13.94))
LEFT = contour(
    (-11.6, 14.37), (-19.7, 14.37),
    (-23.45, 14.37, -23.42, 11.51, -26.04, 11.51),
    (-29.45, 11.51), (-31.65, 11.51, -32.26, 10.1, -32.26, 8.62),
    (-32.26, 4.68), (-32.26, 2.64, -34.44, 1.22, -34.44, -2.7),
    (-34.44, -7.05, -30.64, -9.55, -28.15, -10.08),
    (-24.12, -10.86, -24.9, -13.81, -20.55, -13.81), (-11.6, -13.81))
CORNERS = [(-20.94, 11.50), (-21.32, -10.83), (20.25, 11.71), (22.58, -11.43)]
BALANCE = (-26.58, -2.64)
DRIVER = FRAMES["driver.arbor"][:2]
PINION = FRAMES["pinion.arbor"][:2]


def _inset(outline, amount):
    centre = 23 if outline is RIGHT else -23
    return [(centre + (x-centre)*(1-amount), y*(1-amount*.78)) for x, y in outline]


def _plates(p):
    for outline in (LEFT, RIGHT):
        p.prism(outline, .45, 1.64, "movement", .31)
        p.prism(_inset(outline, .025), 1.52, 2.21, "housing", .18)
        p.prism(_inset(outline, .099), 2.14, 2.41, "shadow", .082)
        p.prism(_inset(outline, .122), 2.37, 2.54, "face", .05)
        p.wire(_inset(outline, .076), 2.23, .102, "steel", True)
    for i, (x, y) in enumerate(CORNERS):
        p.disk(x, y, 2.05, 0, .61, "shadow", .12)
        p.disk(x, y, 1.91, 2.39, 2.86, "movement", .084)
        p.disk(x, y, 1.65, 2.8, 3.14, "housing", .085)
        p.bead(x, y, 1.44, 3.13, .086, "steel")
        screw(p, x, y, 1.06, 3.15, .55 + i*1.71)
    for x, y in ((-30.06, 9.65), (30.17, 9.02)):
        screw(p, x, y, .63, 2.56, x-.415*y)


def _etched_edges(p):
    for outline in (LEFT, RIGHT):
        p.wire(_inset(outline, .051), 2.205, .047, "movement", True)
        p.wire(_inset(outline, .164), 2.542, .042, "housing", True)
    # Leaf tips at the base of each plate, below the bearings.
    for sign, x, y in ((-1, -25.8, 8.69), (1, 24.7, -9.14)):
        for i in range(5):
            a = (.16 + i*.27)
            u, v = cos(a)*sign, sin(a)
            scale = 1.04 + .67*sin(i*pi/4)
            leaf = [(x+scale*(u*s-v*t), y+scale*(v*s+u*t))
                    for s, t in ((.09, 0), (.64, .1), (1.21, 0), (.63, -.1))]
            p.prism(leaf, 2.53, 2.65, "housing", .025)


def _caps(p):
    # Closed inspection covers leave the four mounting screws accessible.
    west = contour((-15.5, 8.46), (-28.54, 8.46),
                   (-31.49, 8.46, -30.87, 5.51, -31.23, 3.64),
                   (-31.59, 1.81, -32.73, .22, -32.73, -2.72),
                   (-32.73, -6.21, -29.78, -8.97, -26.41, -8.97),
                   (-24.53, -8.97, -22.91, -7.71, -20.57, -7.71), (-15.5, -7.71))
    east = contour((15.5, 8.94), (25.77, 8.94),
                   (29.14, 8.94, 31.52, 6.7, 31.52, 3.57),
                   (31.52, .21, 32.13, -2.51, 32.13, -5.39),
                   (32.13, -7.42, 30.19, -9.32, 27.81, -9.32),
                   (24.58, -9.32, 22.67, -8.21, 20.31, -8.21), (15.5, -8.21))
    for edge, slot, x0 in ((west, "movement", -23), (east, "steel", 23)):
        p.prism(edge, 2.51, 3.49, slot, .24)
        p.prism([(x0+(x-x0)*.947, y*.947) for x, y in edge], 3.41, 3.67, "housing", .084)
        p.prism([(x0+(x-x0)*.894, y*.894) for x, y in edge], 3.63, 3.89, "movement", .077)
    for x, y, r in [(*BALANCE, 5.76), (25.96, 3.54, 5.09), (27.76, -5.39, 3.48)]:
        p.disk(x, y, r, 3.64, 4.76, "shadow", .22)
        p.disk(x, y, r-.18, 4.61, 5.29, "housing", .22)
        p.disk(x, y, r-.84, 5.23, 5.47, "movement", .1)
        p.disk(x, y, r-1.11, 5.42, 5.56, "face", .043)
        p.bead(x, y, r-1.54, 5.58, .057, "steel")
        p.disk(x, y, 1.53, 5.49, 5.85, "housing", .084)
        screw(p, x, y, 1.06, 5.87, .86*x)
    for x, y in [(-23.3, 6.15), (-28.55, 6.15), (22, -5.94), (23, -2.54)]:
        screw(p, x, y, .69, 3.9, x)


def _gear(p, joint):
    teeth = JOINTS[joint]["teeth"]
    pitch = SPEC["gearPair"]["moduleMm"] * teeth / 2
    r = pitch - .94
    spokes = 6 if joint == "driver" else 5
    metal = "housing" if joint == "driver" else "steel"
    p.rim(0, 0, tooth_path(teeth), r, 0, .88, "movement", .019)
    p.band(r+.28, r-.18, .07, .97, metal, .056)
    p.bead(0, 0, r+.34, .89, .04, "steel" if joint == "driver" else "housing")
    for i in range(spokes):
        a = i*tau/spokes
        c, s = cos(a), sin(a)
        blade = [(u*c-v*s, u*s+v*c) for u, v in
                 ((.44, -.41), (.44, .41), (r*.68, .25), (r+.04, .47),
                  (r+.04, -.44), (r*.75, -.25))]
        p.prism(blade, .06, .83, metal, .065)
    p.disk(0, 0, 1.32 if spokes == 6 else 1.08, -.21, 1.05, "movement", .12, .46)
    p.disk(0, 0, .97, 1.02, 1.21, metal, .042, .45)


def _bridge(p):
    # The whole train sits above deep, dark wells and below the bearing bridges.
    for (x, y), r in ((DRIVER, 5.29), (PINION, 3.64)):
        p.disk(x, y, r, 2.52, 2.93, "movement", .11)
        p.disk(x, y, r-.13, 2.88, 3.16, "shadow", .08)
        p.bead(x, y, r-.18, 3.17, .086, "steel")
        p.disk(x, y, r*.48, 3.14, 3.78, "movement", .115, r*.36)
        p.disk(x, y, 1.55, 3.09, 4.82, "steel", .128)
        p.disk(x, y, .435, 4.74, 7.08, "steel", .044)
    # The posts are outside the addendum circles of the adjacent wheels.
    posts = ((23.36, 10.58), (24.65, -8.97), (31.82, -.59))
    for x, y in posts:
        p.disk(x, y, 1.07, 2.5, 6.93, "movement", .15)
        for z in (2.78, 4.84, 6.51):
            p.disk(x, y, 1.24, z-.12, z+.12, "housing", .068)
    upper = contour(
        (22.12, 10.94), (22.59, 12.36, 24.41, 12.08, 24.63, 10.44),
        (24.83, 8.04, 25.49, 7.05, 27.09, 5.4),
        (28.48, 3.94, 27.03, 1.83, 25.31, 2.56),
        (23.75, 3.24, 24.95, 4.9, 23.64, 7.44),
        (23.13, 8.45, 21.55, 9.34, 22.12, 10.94))
    lower = contour(
        (23.55, -9.76), (24.21, -10.54, 25.32, -10.43, 26.32, -9.19),
        (28.29, -6.75, 31.37, -5.2, 32.78, -1.02),
        (33.17, .19, 31.25, 1.07, 30.51, -.18),
        (29.45, -1.98, 29.04, -3.09, 27.26, -3.75),
        (26.25, -4.17, 26.39, -5.47, 25.34, -6.58),
        (24.22, -7.76, 22.68, -8.74, 23.55, -9.76))
    p.prism(upper, 6.84, 7.74, "steel", .2)
    p.prism(lower, 6.84, 7.74, "movement", .2)
    p.wire(contour((23.64, 9.18), (24.43, 7.61, 24.63, 6.39, 25.42, 5.54)), 7.75, .083, "movement")
    for path in [((25.5, -8.03), (26.93, -6.64)), ((29.9, -3.62), (31.09, -1.8))]:
        p.wire(path, 7.75, .086, "housing")
    for x, y in posts:
        screw(p, x, y, .79, 7.75, y*1.318)
    for (x, y), radius in ((DRIVER, 1.56), (PINION, 1.42)):
        p.disk(x, y, radius, 6.69, 7.91, "housing", .135)
        p.disk(x, y, radius*.86, 7.88, 8.13, "shadow", .072)
        p.bead(x, y, radius*.77, 8.13, .081, "steel")
        jewel(p, x, y, radius*.51, 8.16)


def _stem(p):
    # The crown is turned around X, with a round-wire spring on its spindle.
    y, z = 6.58, 4.98
    for x in (-30.12, -21.61):
        p.bar(x, y, 2.3, 4.4, 2.51, 5.02, "movement", .4)
        p.lathe(y, z, [(1.74, x-1.27), (1.93, x-.95), (1.93, x+.95),
                       (1.74, x+1.27), (0, x+1.27), (0, x-1.27)],
                "housing", horizontal=True)
        for h in (x-.75, x+.75):
            p.lathe(y, z, circle(1.95, h, .126, 8), "movement", horizontal=True)
    p.lathe(y, z, [(.87, -32.7), (.87, -19.3), (0, -19.3), (0, -32.7)], "steel", horizontal=True)
    path = [((i+f) * tau / 32, r) for i in range(32)
            for f, r in ((0, 2.28), (.28, 2.49), (.7, 2.49), (.98, 2.28))]
    p.rim(y, z, path, 1.93, -34.88, -32.72, "housing", .03, horizontal=True)
    p.lathe(y, z, [(.53, -35.48), (1.65, -35.44), (2.1, -35.18), (2.24, -34.93),
                   (2.24, -32.71), (2.1, -32.48), (1.31, -32.39), (1.04, -31.29),
                   (0, -31.29), (0, -35.48)], "movement", horizontal=True)
    p.lathe(y, z, circle(1.55, -35.47, .114, 8), "steel", horizontal=True)
    verts, faces = [], []
    for i in range(265):
        a = i*tau/24
        x = -29 + 6.28*i/264
        for j in range(8):
            b = tau*j/8
            radius = 1.116 + .20*cos(b)
            verts.append((x + .2*sin(b), y + radius*cos(a), z + radius*sin(a)))
            if i:
                k = (i-1)*8
                n = (j+1) % 8
                faces.append((k+j, k+n, k+8+n, k+8+j))
    faces.extend([tuple(reversed(range(8))), tuple(range(len(verts)-8, len(verts)))])
    p.mesh(verts, [face[::-1] for face in faces], "steel", smooth=True)


def _balance(p):
    x, y = BALANCE
    p.disk(x, y, 6.94, 2.44, 3.39, "movement", .19)
    p.disk(x, y, 6.7, 3.28, 3.55, "shadow", .1)
    p.disk(x, y, 6.51, 3.43, 4.79, "housing", .14, 6.07)
    p.bead(x, y, 6.25, 4.78, .115, "steel")
    p.disk(x, y, 5.82, 3.74, 4.08, "face", .086)
    p.disk(x, y, 5.65, 4.35, 5.24, "movement", .153, 4.58)
    p.bead(x, y, 5.55, 5.19, .083, "housing")
    for i in range(12):
        a = tau*i/12 + .15
        dx, dy = polar(a, 5.09)
        p.disk(x+dx, y+dy, .27, 5.21, 5.48, "steel", .068)
        if i % 3 == 0:
            dx, dy = polar(a, 2.56)
            p.bar(x+dx, y+dy, .68, 4.84, 4.21, 4.93, "housing", .097, a)
    spiral = []
    for i in range(413):
        radius, a = 1.2 + i*3.09/412, i*tau/84
        spiral.append((x + radius*cos(a), y + radius*sin(a)))
    p.wire(spiral, 5.59, .117, "steel")
    p.disk(x, y, 1.28, 3.84, 6.25, "movement", .12)
    p.disk(x-4.92, y-2.85, .91, 5.18, 6.27, "housing", .086)
    p.disk(x+4.94, y+3.18, .91, 5.18, 6.27, "housing", .086)
    arm = contour(
        (-32.58, -5.47), (-32.66, -4.31, -30.42, -4.97, -27.82, -1.53),
        (-26.34, .42, -25.35, -1.77, -22.22, 1.17),
        (-21.11, 2.21, -19.81, .02, -21.17, -.48),
        (-24.41, -1.68, -24.11, -4.28, -26.12, -4.09),
        (-28.18, -3.89, -30.12, -5.92, -30.97, -6.47),
        (-31.75, -6.98, -32.51, -6.57, -32.58, -5.47))
    p.prism(arm, 6.17, 7.27, "housing", .19)
    p.disk(x, y, 1.79, 6.09, 7.49, "movement", .142)
    p.bead(x, y, 1.51, 7.46, .098, "steel")
    jewel(p, x, y, .85, 7.51)
    for dx, dy in ((-4.92, -2.85), (4.94, 3.18)):
        screw(p, x+dx, y+dy, .79, 7.27, dx-.33)
    _stem(p)


side_parts = {
    "plates": _plates,
    "plates.caps": _caps,
    "plates.engraving": _etched_edges,
    "movement.driver": lambda p: _gear(p, "driver"),
    "movement.pinion": lambda p: _gear(p, "pinion"),
    "movement.bridge": _bridge,
    "movement.balance": _balance
}
