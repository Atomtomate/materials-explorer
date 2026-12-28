"""A metric staff fixed to the second tread, viewed from the inlet."""
from math import cos, sin, tau

from mathutils import Vector

from ..joinery import X, Y, Z
from ..port import ROD
from .metal import screw

FOOT = Vector((*ROD, 0.))
FRONT = (Vector((0., -3.4, 0.))-FOOT).normalized()
RIGHT = Z.cross(FRONT)
SEAT, PITCH = -.35, .15

# Glyph paths share a 6 x 10 unit cap box. Only multiples of 15 cm occur.
DIGITS = {
    "0": [(3,0),(1,0),(0,2),(0,8),(1,10),(5,10),(6,8),(6,2),(5,0),(3,0)],
    "1": [(0,8),(3,10),(3,0)], "2": [(0,8),(2,10),(5,10),(6,8),(6,7),(0,0),(6,0)],
    "3": [(0,10),(6,10),(2,6),(5,6),(6,4),(6,2),(4,0),(0,0)],
    "4": [(5,0),(5,10),(0,3),(7,3)], "5": [(6,10),(0,10),(0,6),(4,6),(6,4),(6,2),(4,0),(0,0)],
    "6": [(5,10),(2,9),(0,6),(0,2),(2,0),(4,0),(6,2),(6,4),(4,6),(0,6)],
    "7": [(0,10),(6,10),(1,0)], "9": [(1,0),(4,1),(6,4),(6,8),(4,10),(2,10),(0,8),(0,6),(2,4),(6,4)],
}


def bandpoint(x, z, radius=.049):
    a = x/.048
    return FOOT + radius*(FRONT*cos(a) + RIGHT*sin(a)) + Z*z


def label(h, cm, z, ink):
    text = str(cm)
    step = .0032 if len(text) == 3 else .00395
    for i, char in enumerate(text):
        mid = -.009 + (i-(len(text)-1)*.5)*9.4*step
        path = [bandpoint(mid+(x-3)*step, z+(y-5)*step, .04855) for x,y in DIGITS[char]]
        # Short segments follow the enamel instead of cutting through the cylinder.
        for p,q in zip(path, path[1:]):
            d = q-p
            h.pin(ink, p-d*.06, q+d*.06, .00245, 7)
        if char == "1":
            h.pin(ink, bandpoint(mid-.009, z-5*step), bandpoint(mid+.009, z-5*step), .0023, 7)


def staff(h):
    h.mark("staff")
    # Shoulder takes the load over the actual tread. No stone is buried in it.
    h.lathe("stone", FOOT, [(SEAT,.163), (-.34,.164), (-.326,.158), (-.323,.15)], 48)
    h.lathe("turn", FOOT, [(-.323,.142), (-.32,.147), (-.306,.147), (-.3,.141),
                           (-.296,.108), (-.29,.103), (-.281,.094), (-.277,.09),
                           (-.269,.086), (-.263,.084)], 48)
    for i in range(8):
        d = X*cos(tau*i/8)+Y*sin(tau*i/8)
        h.pin("iron", FOOT+d*.124-Z*.298, FOOT+d*.124-Z*.279, .013, 6, bevel=.002)
    h.lathe("blue", FOOT, [(-.263,.083), (-.234,.076), (-.203,.063), (-.181,.056),
                           (-.168,.057), (-.149,.066)], 48)
    h.drum("brass", ROD, -.154, 1.41, .042, 32)
    # One crown stands ABOVE the last graduation. The old twelfth sleeve
    # continued over the finial. Here the last division ends at +135 cm.
    h.lathe("turn", FOOT, [(1.362,.059), (1.372,.062), (1.385,.062), (1.392,.057),
                           (1.402,.05), (1.414,.048), (1.435,.044), (1.446,.051),
                           (1.452,.06), (1.462,.061), (1.468,.056), (1.48,.042),
                           (1.487,.031), (1.5,.026), (1.508,.031)], 48)
    h.drum("blue", ROD, 1.398, 1.444, .052, 48, bevel=.004)
    h.band("oxide", FOOT+Z*1.471, .052, .0031, Z, 40, 6)
    for i in range(10):
        d = X*cos(tau*i/10)+Y*sin(tau*i/10)
        h.pin("gold", FOOT+.051*d+1.399*Z, FOOT+.051*d+1.444*Z, .0035, 7)
    h.sphere("brass", FOOT+1.56*Z, .062, 36, 16)
    h.band("gold", FOOT+1.56*Z, .062, .003, Z, 42, 7)
    h.band("gold", FOOT+1.56*Z, .062, .0028, FRONT, 44, 7)
    h.pin("gold", FOOT+1.617*Z, FOOT+1.647*Z, .016, 18, .001)

    h.mark("marks")
    for j in range(-1, 10):
        z = PITCH*j
        # The zero collar tracks mean level. Keep the two turned edges clear
        # of the engraved enamel and fill the short gaps with dark packing.
        h.lathe("copper" if not j else "turn", FOOT+z*Z,
                [(-.014,.055), (-.011,.058), (-.009,.069), (-.006,.073),
                 (.004,.073), (.008,.069), (.01,.056), (.014,.055)], 40)
        h.band("gold", FOOT+z*Z, .073, .0026, Z, 40, 6)
        if j == 9:
            break
        ink, base = ("blue","white") if j%2 else ("white","blue")
        h.drum(base, ROD, z+.013, z+PITCH-.013, .048, 48, bevel=.0011)
        if j >= 0:
            label(h, 15*j, z+.072, ink)
        for k in range(1,5):
            a = .029 if k in (1,4) else .043
            h.wire(ink, [bandpoint(a+(.071-a)*i/7, z+.03*k, .0483)
                         for i in range(8)], .00265, 6)
    for sign in (-1,1):
        p = FOOT + sign*.052*RIGHT
        h.pin("gold", p-.173*Z, p+1.372*Z, .0052, 12)
        for j in (0, 3, 6, 9):
            screw(h, FOOT+sign*.068*RIGHT+j*PITCH*Z, sign*RIGHT, .006, .008, j*.4, 6)
