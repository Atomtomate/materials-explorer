"""Steam valve, return and feed. Preserve the three interfaces of the original."""
from math import cos, sin, tau, radians

from mathutils import Vector

from ..joinery import X, Y, Z, axes, cubic, roundline
from .metal import screw, union

CENTRE = Vector((-.398, -.127, 1.512))
MOUTH = Vector((-.546, -.127, 1.556))
INLET = Vector((.053, -.26, 1.264))
RAKE = radians(18.)
SPINDLE = Z*cos(RAKE) - Y*sin(RAKE)
RIM = CENTRE + .118*SPINDLE
WHEEL_RADIUS = .061


def wheel(h):
    h.mark("wheel")
    u, v, w = axes(SPINDLE)
    # A raked spindle meets the centre of the casting. Thread runout disappears
    # inside the two nuts. The six lobes follow the six swept spokes.
    h.lathe("turn", CENTRE, [(.038, .026), (.044, .034), (.047, .035),
                             (.05, .035), (.053, .03), (.056, .025), (.061, .023),
                             (.067, .022), (.069, .026), (.072, .026)], 40, w)
    h.pin("oxide", CENTRE+.072*w, CENTRE+.077*w, .021, 28)
    h.pin("gold", CENTRE+.075*w, CENTRE+.087*w, .023, 6, bevel=.00145)
    h.pin("copper", CENTRE+.086*w, CENTRE+.118*w, .0105, 28)
    thread = [CENTRE + w*(.086+.024*i/90) + .0105*(u*cos(a)+v*sin(a))
              for i in range(91) for a in (5*tau*i/90,)]
    h.wire("turn", thread, .00148, 6)
    h.lathe("brass", RIM, [(-.013, .013), (-.009, .019), (-.004, .021),
                            (.004, .021), (.008, .018), (.01, .014)], 36, w)
    h.pin("blue", RIM+.009*w, RIM+.012*w, .015, 32, bevel=.0008)
    screw(h, RIM+.011*w, w, .011, .0057, -.45, 14, .47)

    ring, gauges = [], []
    for i in range(144):
        a = tau*i/144
        s = cos(6*a)
        ring.append(RIM+(WHEEL_RADIUS+.0028*s)*(u*cos(a)+v*sin(a)))
        gauges.append(.008+.0015*s)
    h.wire("brass", ring, gauges, 14, loop=True)
    for sign in (-1, 1):
        rail = [p + sign*.935*r*w for p, r in zip(ring, gauges)]
        h.wire("gold", rail, .00146, 7, loop=True)
    for i in range(6):
        a = tau*i/6
        d, q = u*cos(a)+v*sin(a), -u*sin(a)+v*cos(a)
        spoke = cubic(RIM+.015*d-.003*w, RIM+.035*d+.015*q-.003*w,
                      RIM+.042*d+.003*q, ring[24*i], 11)
        h.wire("turn", spoke, [.0044+.0029*((j-6)/6)**2 for j in range(12)], 10)
        dot = ring[24*i]
        h.pin("gold", dot+.005*w, dot+.0107*w, .0059, 18, .0051)
        h.pin("blue", dot+.0104*w, dot+.0114*w, .00335, 16, bevel=.0004)


def horn(h):
    h.mark("horn")
    # Keep a real bore right through the flare. The last part of the bend is
    # dark copper so a grazing view sees a rim around a recessed throat.
    w = Vector((-.476, 0, .879)).normalized()
    curve = cubic(CENTRE-.058*X, CENTRE-.107*X,
                  MOUTH-.058*w, MOUTH-.026*w, 18)
    h.wire("copper", [CENTRE, *curve], .0145, 20)
    union(h, CENTRE-.057*X, -X, .0145, .033)
    h.lathe("oxide", MOUTH, [(-.029, .015), (-.015, .015),
                              (-.009, .014), (-.009, .011), (-.029, .01)],
            32, w, cap=False, seam=True)
    h.lathe("turn", MOUTH, [(-.025, .0148), (-.022, .017), (-.02, .017),
                             (-.018, .016), (-.012, .0168), (-.007, .019),
                             (-.004, .022), (-.003, .025), (-.0015, .026),
                             (0., .025), (0., .022), (-.001, .020),
                             (-.007, .016), (-.012, .013), (-.018, .012),
                             (-.025, .012)], 40, w, cap=False, seam=True)
    h.band("gold", MOUTH-.002*w, .0257, .00165, w, 44, 8)


def pipework(h):
    h.mark("feed")
    # Match the casting and the gauge by their pipe axes. Keep the lamp
    # junction at U = −263 mm. Roll the two 90-degree elbows continuously.
    path = [(0., .019, 1.482), (-.221, .019, 1.482), (-.28, .019, 1.52),
            (-.334, -.036, 1.52), (-.359, -.127, 1.512), CENTRE]
    h.wire("copper", roundline(path, .044, 10), .018, 24)
    union(h, (-.196, .019, 1.482), X, .018, .043)
    union(h, (-.311, -.012, 1.52), (-.054, -.055, 0), .018, .024)
    # The gauge ends in a 48-sided ring at U = 53 mm. Continue its section
    # to the first union. Bury the transition to the lighter 20-sided sweep
    # inside the hex so the two exposed lips share the same polygon chords.
    h.pin("copper", INLET-.021*X, INLET, .009, 48)
    feed = [INLET-.017*X, (-.086, -.26, 1.264), (-.086, -.26, 1.303), (-.226, -.26, 1.303),
            (-.281, -.26, 1.298), (-.316, -.259, 1.272), (-.316, -.259, 1.233)]
    h.wire("copper", roundline(feed, .021, 11), .009, 20)
    for u,z in ((.034, 1.264), (-.045, 1.264), (-.143, 1.303), (-.205, 1.303)):
        union(h, (u, -.26, z), X, .009, .024)
    h.lathe("turn", (-.316, -.259, 1.197), [(0, .024), (.006, .024), (.011, .017),
                                           (.03, .014), (.036, .015), (.04, .013)], 24)
    union(h, (-.316, -.259, 1.243), Z, .009, .019)
    h.wire("brass", roundline([(.042, -.249, 1.264), (.042, -.249, 1.471),
                               (-.006, -.249, 1.516), (-.043, -.196, 1.516),
                               (-.044, -.15, 1.516)], .023, 10), .0062, 16)
    for z in (1.284, 1.395, 1.437):
        union(h, (.042, -.249, z), Z, .0062, .017)
    h.pin("brass", (.042, -.251, 1.353), (.042, -.18, 1.353), .0096, 12)
    for u in (-.359, .361):
        h.drum("blue", (u, .05), 1.197, 1.266, .038, 28, bevel=.001)
        h.drum("gold", (u, .05), 1.25, 1.266, .042, 28, bevel=.001)
        h.drum("brass", (u, .05), 1.266, 1.288, .028, 6, bevel=.001)
        screw(h, (u, .05, 1.288), Z, .019, .011, u*3, 10)


def valve(h):
    h.mark("valve")
    x, y, z = CENTRE
    h.lathe("turn", (x, y, 1.197), [(0., .04), (.003, .041), (.012, .041),
                                    (.014, .039), (.016, .034), (.018, .032),
                                    (.029, .031), (.034, .024), (.048, .02)], 44)
    h.drum("blue", (x, y), 1.215, 1.225, .033, 40, bevel=.001)
    h.drum("copper", (x, y), 1.244, 1.477, .018, 32)
    for level in (1.26, 1.444):
        union(h, (x, y, level), Z, .018, .036)
    for level in (1.33, 1.338, 1.346):
        h.band("gold", (x,y,level), .018, .0019, Z, 32, 7)
    h.lathe("turn", CENTRE, [(-.054, .029), (-.051, .043), (-.047, .046),
                             (-.042, .046), (-.039, .04), (-.032, .036),
                             (-.028, .038), (-.016, .047), (-.009, .049),
                             (.008, .049), (.019, .045), (.028, .039),
                             (.032, .032), (.04, .027)], 48)
    h.band("oxide", CENTRE-.039*Z, .04, .002, Z, 44, 7)
    h.mark("plug")
    f = CENTRE-.004*Z
    h.pin("brass", f-.034*Y, f-.054*Y, .034, 36, bevel=.002)
    h.pin("oxide", f-.054*Y, f-.057*Y, .03, 32)
    h.pin("gold", f-.057*Y, f-.069*Y, .028, 6, bevel=.0018)
    h.pin("blue", f-.069*Y, f-.071*Y, .021, 32, bevel=.0008)
    screw(h, f-.071*Y, -Y, .016, .007, .27, 16, .55)
    wheel(h)
    horn(h)
    pipework(h)
