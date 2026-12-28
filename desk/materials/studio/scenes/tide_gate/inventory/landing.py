"""Fender straps, caps and a mooring cleat in the landing's plank axes."""
from math import copysign, cos, sin, tau

from mathutils import Vector

from ..joinery import X, Y, Z
from ..quay import A, B
from .metal import screw

FOOT = Vector((-.39,.349,0.))
PILES = ((-2.32,.972,1.29),(-2.656,1.175,1.078),(-4.27,3.51,1.401))
STUDS = [FOOT+sa*.089*A+sb*.05*B for sa in (-1,1) for sb in (-1,1)]
BED, PASSAGE, TURN = .804, .874, .064


def shoe(h, finish, profile):
    # A rounded rectangular plan. Each lip rolls over the previous casting.
    def side(x):
        return copysign(abs(x)**.51,x)
    shape = [.128*side(cos(i*tau/56))*A+.083*side(sin(i*tau/56))*B for i in range(56)]
    h.stack(finish,[[FOOT+d*s+z*Z for d in shape] for z,s in profile])


def horns(h):
    # Swept in the long direction of the boards. Blend from the oval palm
    # to each curved horn. The underside is one continuous bearing surface.
    sections = [
        (0.,.935,.038,.029),(.017,.935,.037,.028),(.033,.934,.034,.025),
        (.046,.933,.031,.023),(.056,.933,.029,.0215),(.069,.934,.026,.02),
        (.081,.936,.024,.019),(.096,.940,.0225,.018),(.113,.946,.021,.0177),
        (.126,.951,.021,.018),(.134,.954,.0215,.019),(.141,.956,.022,.0195),
        (.147,.957,.021,.019),(.152,.958,.0195,.0175),(.157,.959,.016,.014),
        (.160,.959,.011,.010),(.162,.959,.006,.005),(.1627,.959,.0025,.002)]
    rings = []
    sweep = [(-x,z,b,d) for x,z,b,d in reversed(sections[1:])]+sections
    sides = 28
    for x,z,b,d in sweep:
        rings.append([FOOT+x*A+z*Z+b*cos(a)*B+d*sin(a)*Z
                      for i in range(sides) for a in (i*tau/sides,)])
    start = len(h.faces)
    h.stack("brass",rings)
    # Burnish just the lower lands where a turn of line draws tight.
    metal = h.lookup.setdefault("gold",len(h.lookup))
    for j,(x,z,b,d) in enumerate(sweep[:-1]):
        if .044 <= abs((x+sweep[j+1][0])*.5) <= .125:
            for i in range(17,25):
                h.ids[start+j*sides+i] = metal
    # A recessed seal on top of the palm remains out of the rope path.
    h.lathe("turn", FOOT, [(.96,.016),(.963,.017),(.965,.017),(.966,.015)], 32)
    h.pin("blue", FOOT+.965*Z, FOOT+.9666*Z, .0131, 28, bevel=.00055)
    screw(h, FOOT+.966*Z, Z, .0083, .0037, -.39, 10, .45)


def cleat(h):
    h.mark("cleat")
    shoe(h,"seal",[(BED,.953),(.8046,.969),(.808,.969)])
    shoe(h,"iron",[(.807,.963),(.808,.992),(.81,1.),(.814,1.),(.816,.989),(.818,.969)])
    shoe(h,"brass",[(.817,.953),(.818,.976),(.820,.976),(.822,.958),(.824,.901)])
    shoe(h,"gold",[(.815,.991),(.8156,.996),(.8166,.991),(.817,.978)])
    for i,base in enumerate(STUDS):
        h.lathe("oxide",base,[(.823,.0175),(.824,.018),(.826,.018),(.827,.0155)],22)
        h.pin("turn", base+.826*Z,base+.831*Z, .0144, 6, bevel=.001)
        screw(h,base+.83*Z,Z,.0094,.0049,.52+i*.91,8,.42)
    # Leave room for a 50 mm line in the waist below the crutch.
    h.lathe("brass", FOOT, [(.823,.057),(.826,.059),(.83,.057),(.833,.052),
                            (.835,.049),(.838,.044),(.841,.04),(.846,.035),
                            (.852,.032),(.862,.030),(.881,.030),(.89,.031),
                            (.9,.035),(.906,.039),(.912,.043),(.922,.046),
                            (.931,.037),(.935,.032)], 44)
    h.band("gold",FOOT+.832*Z,.0535,.00195,Z,48,7)
    h.band("oxide",FOOT+.837*Z,.046,.00165,Z,44,7)
    horns(h)


def fender(h,x,y,top,sides):
    p = Vector((x,y,top))
    h.lathe("pier",p,[(-1.74-top,.151),(-top,.14),(-.32,.134),(-.055,.129),
                      (-.027,.128),(-.02,.121)],sides)
    for k,z in enumerate((-.256,-.086)):
        b = p+z*Z
        r = .134-.003*k
        h.lathe("iron",b,[(-.007,r-.005),(-.006,r+.003),(-.003,r+.01),
                          (.003,r+.012),(.031,r+.012),(.037,r+.009),
                          (.04,r+.004),(.041,r-.004)],sides)
        h.band("gold", b+.033*Z,r+.011,.0029,Z,sides,6)
        for j in range(10):
            a = (j+.5*k)*tau/10
            d = X*cos(a)+Y*sin(a)
            head = b+.016*Z+d*(r+.01)
            h.pin("brass", head-.004*d, head+.006*d, .0084, 9, .0056, .0014)
    h.lathe("brass",p,[(-.029,.124),(-.028,.133),(-.024,.139),(-.018,.139),
                        (-.015,.137),(-.012,.133),(-.007,.132),(-.004,.126),
                        (.002,.109),(.008,.066),(.01,.048)],sides)
    h.band("oxide",p-.012*Z,.132,.0025,Z,sides,6)
    h.band("gold",p+.002*Z,.108,.0028,Z,sides,7)
    h.lathe("turn",p,[(.009,.041),(.012,.042),(.016,.039),(.018,.032)],24)
    h.pin("oxide",p+.017*Z,p+.019*Z,.027,24)
    screw(h,p+.018*Z,Z,.022,.011,x,9)


def landing(h):
    h.mark("posts")
    for args,sides in zip(PILES,(40,28,20)):
        fender(h,*args,sides)
    cleat(h)
