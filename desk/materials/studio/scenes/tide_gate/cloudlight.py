"""Redistribute the broad west skylight among narrower openings.

Each spherical lobe has the same analytic integral at every orientation.
Preserve the full solid-angle integral of the original in every colour
channel. An oriented receiver is supposed to see the light change.
"""
from math import cos,sin,pi,exp,radians

WEST=(-134.,32.,.75)
# Aim on the unit sphere. Fractions below allocate integrated RGB energy,
# independently of the angular width of each opening in the cloud field.
BANDS=(
    # A gentle residual field.
    (-134.,32.,.750,(.245,.245,.245)),
    # The warm edge of an opening over the cliff behind the pilot.
    (-156.,28.,.238,(.285,.241,.179)),
    (-149.,28.,.079,(.093,.072,.052)),
    (-144.,30.,.037,(.019,.016,.010)),
    # A cooler patch low on the left through the branches.
    (-78.,33.,.187,(.064,.101,.148)),
    (-69.,29.,.086,(.024,.042,.062)),
    # A high break on the far right. Its reflection follows the crown
    # and the glazed galleries even when the eye leaves the dock.
    (65.,36.,.161,(.105,.110,.096)),
    (57.,33.75,.066,(.066,.062,.047)),
    (60.,31.,.026,(.011,.010,.008)),
    # Blue sky high behind the observer.
    (136.,52.,.196,(.088,.101,.153))
)


def axis(az,el):
    a,e=radians(az),radians(el)
    return (cos(e)*sin(a),cos(e)*cos(a),sin(e))


def area(width):
    # f(d) = exp(-k |d-u|²). On S² use z=d.u and integrate -1..1.
    k=1.583/width**2
    return pi*(1-exp(-4*k))/k


def spectrum(base,amount=1.):
    assert 0.<=amount<=1.
    target=[b*area(WEST[2]) for b in base]
    flux=[0.]*3
    for i,(az,el,width,weights) in enumerate(BANDS):
        if not amount and i:
            break
        rgb=tuple(b*(amount*w+((1-amount) if not i else 0.))*area(WEST[2])/area(width)
                  for b,w in zip(base,weights))
        for k,r in enumerate(rgb):
            flux[k]+=r*area(width)
        yield axis(az,el),width,rgb
    assert max(abs(p-q) for p,q in zip(target,flux))<1.e-10


def sky(g,d,base,colour,amount=1.):
    v,op=g.vec,g.op
    for direction,width,rgb in spectrum(base,amount):
        r=v('DISTANCE',d,direction)
        shape=op('EXPONENT',op('MULTIPLY',op('MULTIPLY',r,r),-1.583/(width*width)))
        colour=v('ADD',colour,v('SCALE',rgb,shape))
    return colour
