"""An astronomical sight set into the brass arm of the east tide gate.

The barrel is a real opening pointing at one bearing of the sky. Every
view, reflection and shadow sees the same metal. No light is added.
"""
from math import cos,sin,radians,tau,tan
from mathutils import Vector
from .joinery import Y,axes
from .transit import arm,knob

# Surveyed against the line between the dock and the eastern foundation.
# The opening stays bolted to these coordinates when the eye or sun moves.
CENTRE=(26.02982022,64.41,12.10676858)
AZIMUTH,ELEVATION=21.,8.2
HALF_LENGTH=.506
INNER=.563
OUTER=.859
SIDES=56


def bearing():
    a,e=radians(AZIMUTH),radians(ELEVATION)
    return Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e))).normalized()


def build(h,outer,crest):
    # The outer foot and the smaller upper arm terminate in the same boss.
    origin=Vector(CENTRE)
    u,v,d=axes(bearing())
    L=HALF_LENGTH
    # Ascend the outer barrel, then return down the interior. Closed cross
    # sections leave no cap across the bore.
    h.lathe('brass',origin,[(-L,OUTER-.048),(-L+.056,OUTER),
                             (L-.056,OUTER),(L,OUTER-.048),(L,.629),
                             (L-.083,INNER),(.278,INNER),(-.278,INNER),
                             (-L+.083,INNER),(-L,.629)],
            SIDES,d,cap=False,soft=False,seam=True)
    for sign in (-1,1):
        cap=origin+sign*L*d
        h.band('gold',cap,.805,.045,d,SIDES,7)
        h.band('gold leaf',cap,.636,.038,d,SIDES,7)
        # Star blue enamel visible as an annulus on both faces.
        h.lathe('blue',cap,[(-.012,.768),(.012,.768),(.012,.666),(-.012,.666)],
                SIDES,d,cap=False,soft=False,seam=True)
        for i in range(12):
            q=tau*i/12
            at=cap+.719*(u*cos(q)+v*sin(q))
            h.pin('pearl' if i%3 else 'gold leaf',at,at+sign*.042*d,.036 if i%3 else .055,7)
    for t in (-.343,.343):
        h.band('gold',origin+t*d,OUTER,.034,d,48,7)

    # Flared shoes on the two ends carry the casting clear of the aperture.
    def spoke(point,width):
        off=point-origin
        along=d.dot(off)
        radial=(off-along*d).normalized()
        foot=origin+min(.297,max(-.297,along))*d+.777*radial
        h.pin('brass',foot,point,width,12,width*.87,bevel=.024)
    arm(h,1,outer,-20,47.5,.427,.424)
    arm(h,1,crest,55.25,79,.238,.309,ivory=False)
    for s in (-1,1):
        spoke(outer(47.29,s*.272),.178)
        spoke(crest(55.47,s*.141),.123)
    # A thin stay reinforces the outer joint. It has its own bearing.
    small=origin+u*.536+v*.606
    fixed=outer(40,-.182)
    h.pin('gold',fixed,small,.091,10)
    knob(h,fixed-.363*Y,.123)
    projected=(INNER*cos(tau/(2.*SIDES)))
    cone=tan(radians(.65*.5))*((origin-Vector((0,-3.4,1.64))).length+L)
    assert projected-cone>.134
    return dict(axis=list(d),centre=CENTRE,radius=INNER,margin=projected-cone,sourceCount=0)
