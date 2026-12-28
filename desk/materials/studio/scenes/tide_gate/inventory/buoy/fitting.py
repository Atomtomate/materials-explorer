"""Channel marks, in metres in the Mooring lights carrier. No scene edits."""
from math import cos, pi, sin, tau

from mathutils import Vector

from ...joinery import X, Y, Z
from ...port import BUOYS
from ..metal import screw


# One pattern clocked alike at all three stations. Look along the fairway
# between two of the stays, with the opening of the lifting eye above it.
BEARING = -5*pi/8
ALONG = X*cos(BEARING) + Y*sin(BEARING)
ACROSS = Z.cross(ALONG)
START = BEARING + pi/6
STAYS = tuple(X*cos(a) + Y*sin(a) for i in range(6) for a in (START+i*tau/6,))

# Circumference samples on the float, cowl and small fittings, near to far.
DETAIL = ((72, 54, 14), (42, 36, 10), (30, 24, 8))


def _skin(h, p, n, bottom, *runs):
    """Share rings across changes of finish. Each run ends at its last (z,r).

    The tool coordinates come from Casting.lathe. Hull.stack writes one row
    of n quads per interval, then the two end faces.
    """
    profile = [bottom]
    for _, section in runs:
        profile.extend(section)
    start = len(h.faces)
    h.lathe("turn", p, profile, n, angle=START)
    for finish, section in runs:
        stop = start + n*len(section)
        index = h.lookup.setdefault(finish, len(h.lookup))
        h.ids[start:stop] = [index]*(stop-start)
        start = stop
    h.ids[-2:] = [h.lookup[runs[0][0]], h.lookup[runs[-1][0]]]


def _float(h, p, detail):
    n, _, k = detail
    # Rubber rubbing strake at the splash line, rolled deck edge, then the
    # two uninterrupted porcelain bands. The flats take the six sockets.
    _skin(h, p, n, (-.41,.148),
          ("iron", [(-.36,.287), (-.27,.421), (-.21,.467), (-.096,.489),
                    (.035,.496), (.046,.5)]),
          ("seal", [(.05,.511), (.06,.52), (.073,.523), (.086,.52),
                    (.097,.511), (.103,.494)]),
          ("iron", [(.13,.485), (.143,.487)]),
          ("turn", [(.149,.506), (.156,.514), (.163,.516)]),
          ("brass", [(.204,.516)]),
          ("gold", [(.215,.515), (.222,.511), (.224,.507)]),
          ("turn", [(.224,.458)]),
          ("blue", [(.233,.455), (.271,.449), (.315,.439), (.368,.421)]),
          ("white", [(.424,.395), (.483,.362)]),
          ("blue", [(.555,.318), (.627,.273), (.672,.25), (.706,.235)]),
          ("white", [(.741,.215), (.761,.203)]),
          ("brass", [(.761,.267), (.764,.269), (.77,.27), (.778,.269),
                     (.784,.263), (.789,.246)]),
          ("oxide", [(.792,.235), (.8,.235)]),
          ("turn", [(.805,.246), (.817,.282), (.825,.295), (.833,.299),
                    (.84,.299), (.845,.294)]))

    # Bent stays stand clear of the glazed shell. Their tips disappear
    # into the lands of opposed ferrules.
    rail = [(.258,.483), (.277,.483), (.313,.476), (.368,.458),
            (.424,.431), (.483,.398), (.555,.354), (.627,.309),
            (.672,.281), (.706,.261), (.735,.246), (.747,.244)]
    for i, d in enumerate(STAYS):
        foot, head = p+.483*d, p+.244*d
        h.lathe("turn", foot, [(.224,.021), (.227,.023), (.234,.023),
                              (.238,.019), (.262,.019), (.267,.016)], k)
        h.lathe("brass", head, [(.741,.016), (.745,.019), (.755,.019),
                               (.758,.021), (.761,.021)], k)
        h.wire("brass", [p+z*Z+r*d for z,r in rail],
               [.014,.014,.013,.012,.011,.011,.011,.011,.011,.012,.013,.014],
               k-2, soft=True)
        # A radial set screw locks each stay into its foot.
        boss = foot + .25*Z + .014*d
        if k == 14:
            screw(h, boss, d, .009, .01, -.4+i*.83, 7)
        else:
            h.pin("gold", boss, boss+.01*d, .009, 8)


def _lantern(h, p, detail):
    _, n, k = detail
    # Match port.float_lantern exactly, including its mesh density. The
    # mantle material is the existing switchable Buoy mantle on this carrier.
    h.sphere("mantle", p+1.177*Z, .113, 16, 8, (1,1,1.855))
    h.lathe("glass", p, [(.926,.196), (.987,.21), (1.36,.21), (1.436,.191),
                        (1.437,.184), (1.36,.203), (.987,.203), (.926,.189)],
            32, seam=True)

    # The burner lip surrounds the lower pole. Both glass seats have the
    # same polygon phase as the chimney, including its bevel at the top.
    pole = 1.177 - .113*1.855
    _skin(h, p, n, (.844,.287),
          ("iron", [(.853,.284), (.869,.257), (.879,.246), (.886,.245)]),
          ("brass", [(.891,.255), (.903,.259), (.914,.259)]),
          ("turn", [(.918,.255), (.918,.09)]),
          ("oxide", [(.923,.085), (.933,.083)]),
          ("turn", [(.938,.068), (.944,.054), (.956,.049), (.97,.056),
                    (.974,.054), (.974,.046), (pole,.028)]))
    h.lathe("seal", p, [(.918,.174), (.918,.206), (.923,.206), (.926,.201),
                       (.926,.179)], 32, seam=True)
    h.lathe("seal", p, [(1.436,.191), (1.436,.197), (1.443,.203),
                       (1.443,.168), (1.437,.174), (1.437,.184)], 32, seam=True)

    # Hoop borne on the outsides of the rods. The central 420 mm cylinder
    # of flint has no metal in its wall, even at the coarsest tessellation.
    h.lathe("turn", p, [(1.177,.244), (1.177,.249), (1.179,.251),
                       (1.189,.251), (1.191,.249), (1.191,.244)],
            n, angle=START, seam=True)
    for d in STAYS:
        shaft = p + .235*d
        h.lathe("brass", shaft, [(.917,.016), (.932,.016), (.939,.013),
                                (.942,.01), (1.419,.01), (1.422,.013),
                                (1.429,.016), (1.444,.016)], k)
        if k >= 10:
            button = p + 1.184*Z + .25*d
            h.pin("gold", button, button+.004*d, .005, 8, .004)
    _hood(h, p, n, k)


def _hood(h, p, n, k):
    # Rolled drip edge, swept canopy, sheltered vent and overhanging cap.
    _skin(h, p, n, (1.443,.253),
          ("iron", [(1.441,.278), (1.438,.29)]),
          ("turn", [(1.44,.297), (1.446,.3), (1.453,.3), (1.46,.295)]),
          ("brass", [(1.463,.287), (1.475,.251), (1.5,.201),
                     (1.529,.161), (1.562,.131), (1.582,.118)]),
          ("gold", [(1.586,.117), (1.59,.111)]),
          ("iron", [(1.59,.071), (1.62,.071)]),
          ("turn", [(1.62,.115), (1.623,.121), (1.629,.121),
                    (1.635,.115), (1.646,.091), (1.65,.079)]))
    for d in STAYS:
        boss = p + .099*d
        h.pin("copper", boss+1.59*Z, boss+1.62*Z, .009, 8)

    # A single bent bail. Both legs terminate in sockets under the arch.
    for side in (-1, 1):
        root = p + side*.058*ACROSS
        h.lathe("brass", root, [(1.644,.027), (1.656,.028), (1.668,.023)], k)
    # Ease each leg into the arch with vertical tangents at both ends.
    def leg(side):
        steps = (k+1)//3
        return [p + side*(.058+.025*t*t*(3-2*t))*ACROSS + (1.654+.09*t)*Z
                for i in range(steps) for t in (i/steps,)]

    steps = 2*k
    arch = [p + .083*cos(a)*ACROSS + (1.744+.091*sin(a))*Z
            for i in range(steps+1) for a in (pi*i/steps,)]
    h.wire("gold", [*leg(1), *arch, *reversed(leg(-1))], .019, k)


def draw(h):
    stations = [(Vector((*xy, 0.)), detail)
                for xy, detail in zip(BUOYS, DETAIL, strict=True)]
    h.mark("buoys")
    for p, detail in stations:
        _float(h, p, detail)
    h.mark("lanterns")
    for p, detail in stations:
        _lantern(h, p, detail)
