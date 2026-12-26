"""Station 3A. A stepped timber plinth, enamel face and two coplanar leather saddles."""
import json
from pathlib import Path

from library.components.machining import Part, contour, link
from library.scenes.hosts import floor
from library.station.lamp import screw

HOST = json.loads(Path(__file__).with_name("host.json").read_text(encoding="utf-8"))
SOCKETS = {s["id"]: s for s in HOST["sockets"]}


def corners(x, y, w, h, cut):
    """Mitred corners on a board of the stated overall width and height."""
    a, b = w/2, h/2
    return [(x+u, y+v) for u, v in ((a-cut, b), (a, b-cut), (a, -b+cut), (a-cut, -b),
                                     (-a+cut, -b), (-a, -b+cut), (-a, b-cut), (-a+cut, b))]


def _plinth(p):
    def slab(w, h, cut, lo, hi, stock, bevel):
        p.prism(corners(0, 0, w, h, cut), lo, hi, stock, bevel)

    slab(143.8, 67, 8.6, -10, -8.17, "shadow", .49)
    slab(147, 70, 9.39, -9.35, -6.75, "wood", .92)
    slab(145, 68, 8.92, -7.14, -5.28, "shadow", .42)
    slab(145.5, 68.5, 9.09, -6.64, -6.08, "hardware", .16)
    slab(146, 69, 9.28, -5.86, -3.1, "wood", 1.05)
    slab(142.8, 65.8, 8.62, -3.48, -2.35, "shadow", .39)
    slab(141.88, 64.88, 8.45, -2.82, -1.7, "hardware", .44)
    slab(139.62, 62.62, 7.76, -2.05, -1, "petrol", .46)
    # A thin bead catches the strip light over the thicker stepped brass edge.
    p.wire(corners(0, 0, 141.08, 64.08, 8.21), -1.76, .23, "hardware", True)
    p.wire(corners(0, 0, 136.18, 59.18, 7.05), -1.0, .165, "hardware", True)
    p.wire(corners(0, 0, 134.48, 57.48, 6.6), -.99, .075, "hardware", True)
    for i, (sx, sy) in enumerate(((1,1), (1,-1), (-1,-1), (-1,1))):
        x, y = 62.37*sx, 23.29*sy
        p.disk(x, y, 3.17, -1.09, -.61, "shadow", .142)
        p.lathe(x, y, [(2.88, -.95), (3.01, -.66), (2.96, -.4), (2.7, -.21),
                        (2.49, -.15), (2.18, -.07), (1.8, -.04), (0, -.04), (0, -.95)],
                "hardware", n=80)
        p.bead(x, y, 2.56, -.166, .095, "steel")
        screw(p, x, y, 1.54, -.022, i*1.93+.673)


def _saddles(p):
    # The lifted central shoulders follow the drum. The side cut remains in
    # place when the simpler gauge constructions omit their lateral works.
    cx, cy, _ = SOCKETS["instrument"]["originMm"]
    arc = contour((0, 22.56), (9.4, 22.56, 10.83, 18.2, 18.23, 18.2),
                  (26.7, 18.2), (30.82, 18.2, 31.52, 13.55, 35.1, 13.27),
                  (36.59, 13.15, 37.41, 12.22, 37.52, 10.67), (37.52, 0))
    right = arc + [(x, -y) for x, y in arc[-2::-1]]
    shape = right + [(-x, y) for x, y in right[-2:0:-1]]

    def saddle(inset):
        return [(cx+x*(1-inset/37.52), cy+y*(1-inset/22.56)) for x, y in shape]

    p.prism(saddle(-.52), -1.06, -.69, "shadow", .13)
    p.prism(saddle(-.2), -.95, -.47, "hardware", .161)
    p.prism(saddle(.2), -.68, -.23, "leatherEdge", .14)
    p.prism(saddle(.51), -.52, 0, "leather", .191)
    p.wire(saddle(1.05), -.021, .076, "hardware", True)

    x, y, _ = SOCKETS["signal"]["originMm"]
    p.disk(x, y, 21.16, -1.08, -.68, "shadow", .135)
    p.disk(x, y, 20.86, -.96, -.46, "hardware", .17)
    p.disk(x, y, 20.41, -.71, -.22, "leatherEdge", .146)
    p.disk(x, y, 20.03, -.53, 0, "leather", .184)
    p.bead(x, y, 19.37, -.02, .087, "hardware")
    p.bead(x, y, 19.72, -.02, .033, "leatherEdge")


def _legends(p):
    for body, x, width in (("STATION  3A", -24, 42), ("SIGNAL", 39, 31.5)):
        y = -24.15
        p.prism(corners(x, y, width+.54, 7.76, 1.86), -1.09, -.59, "shadow", .18)
        p.prism(corners(x, y, width, 7.3, 1.79), -.75, -.03, "hardware", .18)
        p.prism(corners(x, y, width-.9, 6.4, 1.49), -.14, .086, "petrol", .08)
        p.text(body, x, y, .1, 4.77, "ivory", 1.145)
        for side in (-1, 1):
            screw(p, x+side*(width/2-2.67), y, .75, .102, .814*x+.71*side)


def _filigree(p):
    # A pair of engraved leaves at each end of the central divider.
    x = 15.79
    for side in (-1, 1):
        p.wire([(x, side*1.95), (x, side*21.22)], -.991, .141, "hardware")
        p.disk(x, side*21.76, .48, -1.03, -.85, "hardware", .06)
        p.prism([(x+u, side*(25.19+v)) for u, v in
                 ((0, -2.6), (.76, -.39), (0, 2.61), (-.76, -.39))], -1.05, -.74, "hardware", .068)
        for sign in (-1, 1):
            leaf = contour((0, 22.14), (2.06, 21.77, 3.05, 23.4, 4.58, 25.64),
                           (3.06, 25.27, 1.48, 23.91, 0, 22.14))
            p.prism([(x + sign*u, side*v) for u, v in leaf], -1.04, -.834, "hardware", .04)
            p.wire([(x+sign*u, side*v) for u, v in
                    contour((.83, 21.12), (2.66, 21.36, 5.26, 22.73, 7.13, 26.81))],
                   -.98, .075, "hardware")
    p.prism([(x, 1.95), (x+1.24, 0), (x, -1.95), (x-1.24, 0)], -1.06, -.71, "hardware", .089)
    p.disk(x, 0, .57, -.78, -.55, "petrol", .064)
    # Hairlines interrupted at the two legend tablets.
    for a, b in ((-57.9, -46.74), (-1.32, 8.36), (56.2, 58.77)):
        p.bar((a+b)*.5, -24.15, b-a, .32, -1.04, -.857, "hardware", .073)
        for u in (a, b):
            p.disk(u, -24.15, .41, -1.02, -.816, "hardware", .061)


def build(mats):
    root = link("station")
    root["componentId"] = HOST["component"]
    root["instanceId"] = "host"
    slots = [slot["id"] for slot in HOST["slots"]]
    for name, builder in (("plinth", _plinth), ("saddles", _saddles), ("legends", _legends),
                          ("filigree", _filigree)):
        p = Part(root, {"id": "panel."+name, "slots": slots}, (0, 0, 0), mats)
        builder(p)
        p.finish()
    floor(-10, mats["ground"]).parent = root
    return root
