"""Fittings on the dry side of the glass. Local U, V, absolute Z."""
from math import cos, sin, tau, pi, sqrt

from ..frame import C
from ..joinery import X, Y, Z, torus
from .metal import screw


def seats(h):
    h.mark("cups")
    for sign in (-1, 1):
        up = sign*Z
        # The compliant side of a continuous liner follows a 398 mm globe.
        # Its tiny allowance covers the chord error of the 96-sided annulus.
        rr = (.159, .152, .145, .138, .131)
        liner = [(sqrt(r*r-u*u), u) for r, radii in ((.4024, rr), (.39835, rr[::-1]))
                 for u in radii]
        h.lathe("seal", C, liner, 96, up, cap=False, seam=True)
        h.lathe("turn", C, [
            (.366, .165), (.367, .169), (.37, .169), (.372, .167), (.375, .165),
            (.383, .155), (.39, .15), (.393, .149), (.395, .15), (.399, .151),
            (.407, .142), (.413, .141), (.414, .138), (.414, .1), (.402, .1),
            (.391, .117), (.379, .134), (.371, .153), (.366, .161)],
            96, up, cap=False, seam=True)
        h.band("gold", C+up*.37, .169, .0026, up, 84, 7)
        h.band("oxide", C+up*.392, .15, .00165, up, 80, 6)
        for i in range(16):
            d = X*cos(tau*(i+.5)/16)+Y*sin(tau*(i+.5)/16)
            n = (.74*d + .673*up).normalized()
            p = C+.382*up+.155*d
            h.pin("oxide", p-.001*n, p+.0019*n, .0071, 14)
            screw(h, p+.0016*n, n, .00495, .0024, i*.47, 6)
        h.lathe("brass", C, [(.4, .103), (.406, .111), (.413, .113), (.433, .097)], 64, up)

    h.mark("bonnet")
    h.lathe("turn", C, [(.410, .134), (.412, .139), (.417, .141), (.421, .141),
                        (.423, .134), (.426, .130), (.447, .13), (.451, .136),
                        (.455, .147), (.459, .149), (.464, .149), (.467, .147),
                        (.468, .139), (.471, .124), (.476, .115), (.479, .114),
                        (.488, .114), (.49, .113), (.495, .105), (.498, .086)], 88)
    h.drum("blue", (0, 0), 2.45, 2.474, .132, 72, bevel=.001)
    for i in range(24):
        d = X*cos(i*tau/24)+Y*sin(i*tau/24)
        if i%3 == 0:
            h.pin("gold", C+d*.129+.437*Z, C+d*.136+.437*Z, .006, 10, .0048)
        else:
            h.pin("gold", C+d*.132+.425*Z, C+d*.132+.45*Z, .0024, 7)
    h.band("oxide", C+.476*Z, .116, .002, Z, 64, 6)
    h.band("gold", C+.492*Z, .111, .0032, Z, 64, 7)
    h.lathe("blue", C, [(.497, .087), (.5, .088), (.506, .078), (.511, .064),
                        (.515, .046), (.519, .039), (.523, .038)], 64)
    h.lathe("turn", C, [(.52, .042), (.522, .046), (.525, .046), (.528, .042),
                        (.529, .031), (.536, .024), (.54, .024)], 48)
    h.sphere("brass", C+.566*Z, .038, 32, 16)
    h.band("gold", C+.566*Z, .038, .0021, Z, 36, 6)
    h.pin("gold", C+.601*Z, C+.626*Z, .009, 16, .0009)

    h.mark("pivots")
    for sign in (-1, 1):
        w = sign*X
        # One shoulder passes into the meridian, then a black isolation ring,
        # a scalloped grip and a separate domed retaining plate.
        h.lathe("brass", C, [(.410, .043), (.415, .056), (.42, .058), (.439, .055),
                             (.44, .047), (.459, .047), (.479, .045)], 48, w)
        h.lathe("turn", C, [(.425, .06), (.426, .066), (.429, .069), (.434, .069),
                            (.437, .066), (.438, .06)], 56, w)
        h.pin("seal", C+.437*w, C+.445*w, .0565, 48, bevel=.0008)
        h.pin("blue", C+.444*w, C+.47*w, .0595, 64, bevel=.002)
        for j in range(24):
            d = Y*cos(tau*j/24)+Z*sin(tau*j/24)
            h.pin("gold", C+.446*w+.059*d, C+.467*w+.059*d, .00265, 8)
        h.lathe("turn", C, [(.467, .059), (.469, .065), (.47, .066), (.474, .066),
                            (.477, .064), (.478, .058), (.48, .055), (.49, .053),
                            (.493, .054), (.496, .059), (.5, .059), (.503, .056),
                            (.505, .044), (.506, .043)], 64, w)
        h.band("oxide", C+w*.486, .054, .00135, w, 52, 6)
        for j in range(8):
            d = Y*cos(tau*j/8)+Z*sin(tau*j/8)
            h.pin("inlay", C+.481*w+.054*d, C+.485*w+.054*d, .0031, 8)
        h.pin("oxide", C+.504*w, C+.5075*w, .044, 48)
        h.lathe("blue", C, [(.507, .041), (.51, .041), (.513, .039),
                            (.515, .031), (.516, .022)], 48, w)
        h.band("gold", C+.514*w, .032, .00155, w, 48, 6)
        h.lathe("turn", C, [(.515, .024), (.5165, .025), (.519, .025),
                            (.521, .023), (.522, .021)], 44, w)
        screw(h, C+.521*w, w, .018, .008, -.6*sign, 20, .48)


def meridians(h):
    h.mark("meridians")
    # Keep both machined sections concentric. The axial rails are continuous.
    for i, (angle, r, w, depth) in enumerate(((0., .43, .013, .0095),
                                               (.803, .45, .009, .0068))):
        x, face = X*cos(angle)+Y*sin(angle), X*sin(angle)-Y*cos(angle)
        outline = [(-.88,-1), (-1,-.82), (-1,.78), (-.88,1), (-.76,1),
                   (-.65,.84), (.65,.84), (.76,1), (.88,1), (1,.78),
                   (1,-.82), (.88,-1)]
        h.lathe("turn", C, [(w*a, r+depth*b) for a,b in outline], 192, face,
                cap=False, seam=True)
        h.lathe("blue", C, [(-w*.68,r+depth*.79), (-w*.68,r+depth*.87),
                             (w*.68,r+depth*.87), (w*.68,r+depth*.79)],
                192, face, cap=False, seam=True)
        if i == 0:
            # Visible face has its own dark hairline below the bright lip.
            h.band("oxide", C+face*w, r-.0042, .00145, face, 192, 6)
            h.band("gold", C+face*w, r+.0047, .0016, face, 192, 6)
        for j in range(96):
            a = tau*j/96
            d = cos(a)*x+sin(a)*Z
            tangent = -sin(a)*x+cos(a)*Z
            k = j%4
            span = (1.24, .51, .82, .51)[k]*w
            h.box("inlay", C+(r+.895*depth)*d+(.62*w-.5*span)*face,
                  (.0013, .004 if not k else .002, span), d, tangent, face)
            if j%12 == 6:
                q = C+d*(r+depth*.84)
                h.pin("gold", q, q+.003*d, w*.76, 12, w*.62)
                h.pin("copper", q+.003*d, q+.0045*d, w*.41, 8)
        # A separate keeper goes around the section, away from the crown.
        for j in (3, 5, 11, 13):
            t = j*tau/16
            d, tangent = cos(t)*x+sin(t)*Z, -sin(t)*x+cos(t)*Z
            p = C + r*d
            h.box("brass", p, (2.26*depth, .025, 2.26*w), d, tangent, face)
            h.pin("oxide", p+w*face, p+(w+.004)*face, .009, 16)
            screw(h, p+(w+.003)*face, face, .0065, .003, j*.71, 7)
    h.mark("gear")
    for r, tube, mat in ((.416, .004, "gold"), (.424, .0028, "brass")):
        h.wire(mat, torus(C, r, .042, pi-.042, 72, X, Y), tube, 9)
    for i in range(1,36):
        d = X*cos(i*pi/36)+Y*sin(i*pi/36)
        h.pin("brass", C+.416*d, C+.426*d, .0019, 6)
    h.mark("equator")
    tilt = (Y-.227*Z).normalized()
    for r, tube, mat in ((.416, .0047, "brass"), (.425, .0024, "gold")):
        h.band(mat, C, r, tube, X.cross(tilt), 180, 9)
    for i in range(16):
        d = X*cos(i*tau/16)+tilt*sin(i*tau/16)
        h.sphere("gold", C+.420*d, .0067, 12, 6)
