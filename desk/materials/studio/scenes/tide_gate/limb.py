"""An illuminated ring world seen through high air.

The outer haze uses the chord through a thin, homogeneous shell. Occlude
the back half where it hits the planet. The phase and radiance palette
are an art direction test and do not imply any measured gas composition.
The same procedural world is visible to the harbour, water and lenses.
"""
from math import sqrt

RADIUS=1.008
# Tint of the dark hemisphere, bright cloud tops, tangent light, normal
# extinction per planetary radius. Everything is scene linear.
COLORS={
    'dawn':((.031,.066,.313),(.813,.647,1.67),(2.81,1.712,2.44),3.7),
    'day':((.018,.117,.676),(.715,1.41,2.66),(1.96,2.39,3.54),3.2),
    'night':((.0007,.0017,.017),(.016,.039,.183),(.229,.346,1.69),3.9)
}


def chord(offset):
    """Dimensionless path from outside to the opaque body or far exit."""
    first=sqrt(max(0.,RADIUS**2-offset**2))
    if offset<=1.:
        return first-sqrt(max(0.,1.-offset**2))
    return 2.*first


def bands(g,normal,lat,roll,source,mood,low,ice):
    """High albedo flecks along the crest of sheared, zonal cloud decks."""
    o,v=g.op,g.vec
    shear=o('MULTIPLY_ADD',roll,.052,lat)
    # Large overhanging ridges and two scales of storm cell. The latitude
    # lives on the unit sphere. The same atmosphere passes behind the rings.
    wind=g.noise(v('MULTIPLY',normal,(2.3,1.76,3.8)),1.78,4.,.56,.54,'Gas currents')
    t=o('MULTIPLY_ADD',wind,.040,shear)
    def wave(f,shift):
        return o('SINE',o('MULTIPLY_ADD',t,f,shift))
    deck=o('MULTIPLY_ADD',wave(116.,1.4),.071,
           o('MULTIPLY_ADD',wave(52.,3.16),.095,o('MULTIPLY_ADD',wave(27.,.361),.104,roll)))
    thin=g.smooth(deck,.537,.727)
    white=g.smooth(deck,.661,.848)
    b=o('MULTIPLY_ADD',thin,.64,o('MULTIPLY',white,.36))
    ambient={'day':.187,'dawn':.265,'night':.091}[mood]
    # The unlit half receives cool ambient sky light, the bright crescent
    # receives an extra directional term. The crescent follows the actual key.
    centre=o('POWER',o('MAXIMUM',source,0.),.79)
    scale=o('MULTIPLY_ADD',centre,.956 if mood!='night' else .337,ambient)
    shade=o('MULTIPLY_ADD',wind,.364,.571)
    tint=v('SCALE',low,shade)
    air=o('MULTIPLY_ADD',b,.882,.061)
    bright=o('MULTIPLY',air,scale,clamp=True)
    return g.mix(bright,tint,ice,'Wind belts in the upper atmosphere')


def surface(g,d,alt,sun,mood,sky,normal,lat,roll,disc,height,discriminant,b,radius,*,storm=False):
    v,o=g.vec,g.op
    low,ice,tint,extinction=COLORS[mood]
    source=v('DOT_PRODUCT',normal,sun)
    # Long belts and two scales of wind erosion. Place the bands in
    # planet space, so their spacing follows the spherical surface.
    sheared=o('MULTIPLY_ADD',roll,.073,lat)
    phase=o('ADD',o('MULTIPLY',o('SINE',o('MULTIPLY',sheared,54.2)),.07),
            o('MULTIPLY',o('SINE',o('MULTIPLY',sheared,24.3)),.14))
    billows=o('ADD',o('MULTIPLY_ADD',roll,1.03,-.08),phase,clamp=True)
    cloud=o('MULTIPLY_ADD',billows,.66,.315)
    fill=o('MULTIPLY',o('MULTIPLY_ADD',roll,.428,.03),.137 if mood!='night' else .103)
    day=o('MULTIPLY',o('POWER',o('MAXIMUM',source,0.),.69),cloud)
    coverage=o('MULTIPLY_ADD',day,.65 if mood!='night' else .39,fill,clamp=True)
    body=g.mix(coverage,low,ice,'Bright side of the gas giant')
    if storm:
        body=bands(g,normal,lat,roll,source,mood,low,ice)
    haze=g.smooth(alt,.018,.315)
    weight=o('MULTIPLY_ADD',haze,.49,.445) if mood!='night' else .997
    rear=g.mix(o('MULTIPLY',disc,weight),sky,body,'Air in front of the planet')
    # Signed radial margin in units of R². Old direct limb term removed.
    margin=o('MULTIPLY',discriminant,1./(radius*radius))
    radicand=o('ADD',margin,RADIUS**2-1.)
    outer=o('SQRT',o('MAXIMUM',radicand,0.))
    one=o('MAXIMUM',o('SUBTRACT',outer,height),0.)
    distance=o('MULTIPLY',one,o('SUBTRACT',2.,disc))
    trans=o('EXPONENT',o('MULTIPLY',distance,-extinction))
    depth=o('MULTIPLY',o('GREATER_THAN',b,0.),o('SUBTRACT',1.,trans),label='Lost to planetary haze')
    level=o('MULTIPLY_ADD',g.smooth(source,-.093,.568),.948,.052)
    glow=v('SCALE',tint,level)
    return g.mix(depth,rear,glow,'Tangent through the upper air')
