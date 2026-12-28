"""Fired field around a repeated set of gilt inlays. All distances in local mm."""
from math import cos,sin,pi
from .engraving import Layer
from scenes.studies.reading_lamp.surfaces import _distance


def distance(g):
    """Distance to the nearest rim in the same angular coordinates as the die.
    Fold the 24 pitches to one quadrant of a compass rose, half a lozenge
    and half a stud. Only a narrow strip outside each raised part is used.
    """
    half_pitch=51*pi/24
    u=g.math('PINGPONG',g.mul(g.a,51),half_pitch)
    v=g.math('ABSOLUTE',g.add(g.h,1.60))
    def squared(x,y):
        return g.add(g.mul(x,x),g.mul(y,y))
    def smaller(x,y):
        return g.math('MINIMUM',x,y)
    def segment(a,b,x=u,y=v):
        dx,dy=b[0]-a[0],b[1]-a[1]
        qx,qy=g.add(x,-a[0]),g.add(y,-a[1])
        dot=g.add(g.mul(qx,dx),g.mul(qy,dy))
        t=g.linear(dot,1/(dx*dx+dy*dy),0,True)
        return squared(g.linear(t,-dx,qx),g.linear(t,-dy,qy))
    star=[(k*3.35*cos(i*pi/8),k*2.77*sin(i*pi/8))
          for i,k in enumerate([1,.226,.52,.226,1])]
    d=segment((1.15,0),(0,.28),g.math('ABSOLUTE',g.add(u,-4.77)))
    for a,b in zip(star,star[1:]):
        d=smaller(d,segment(a,b))
    disk=g.math('SQRT',squared(g.add(u,-half_pitch),v))
    return smaller(g.math('ABSOLUTE',g.add(disk,-.62)),g.math('SQRT',d))


def wetting(parts,mode):
    """Curve the clear reflection around the metal. Leave the engraved
    normal underneath it alone. Heights are nominal bump travel, not mesh.
    """
    slot,=[s for s in parts['shade'].material_slots if
           'Flinqué' in s.material.name or 'Kiln blue · shade' in s.material.name]
    g=Layer(slot.material,'Glass return · '+mode)
    d=distance(g)
    warm=g.noise(1.71,2.4,distortion=.12)
    frit=g.noise(.162,1.8)
    gap=.39 if mode=='ridge' else .238
    flow=g.linear(d,-1/gap,1,True)
    rim=g.mul(flow,flow)
    # A quiet, slightly irregular contact angle. The rise stays below
    # the 32 µm shoulder of the coined points.
    wet=g.mul(rim,g.linear(warm,.78,.56))
    bead=g.node('Bump',.86,.029 if mode=='ridge' else .018)
    g.wire(bead.inputs['Normal'],g.source('Coat Normal'))
    g.wire(bead.inputs['Height'],wet)
    g.put('Coat Normal',bead.outputs[0])
    trapped=g.mul(wet,g.linear(frit,1.87,-.25,True))
    g.put('Base Color',g.mix(g.mul(trapped,.63),g.source('Base Color'),(.002,.003,.006,1)))
    g.put('Coat Roughness',g.linear(g.add(g.source('Coat Roughness'),
                                      g.mul(trapped,.086)),1,0,True))
    slot.material=g.material


def struck(parts):
    """Break the cold white glints on the shallow appliqué facets.
    Polish the crowns. Keep traces of the last anneal beside their feet.
    """
    slot=parts['shade.chasing'].material_slots[0]
    g=Layer(slot.material,'Gilt · struck and burnished')
    h=g.linear(g.h,1/3.21,1.6/3.21)
    radial=g.add(g.r,g.mul(g.h,.25))
    height=g.add(g.linear(radial,1,-51.255),g.mul(g.mul(h,h),.255))
    edge=g.linear(height,-12,1,True)
    gloss=g.linear(height,8.5,-.87,True)
    grain=g.grain((1.03,1.03,.12),2.36,.27)
    low=g.noise(1.91,2.7)
    field=g.add(low,g.mul(grain,.39))
    tint=g.mix(g.linear(field,1.28,-.43,True),(.588,.276,.066,1),(.917,.586,.172,1))
    traces=g.mul(edge,g.linear(low,1.52,-.14,True))
    warm=g.mix(g.linear(g.add(traces,g.mul(gloss,-.32)),.49,.31,True),
               g.source('Base Color'),tint)
    g.put('Base Color',g.mix(g.mul(traces,.54),warm,(.166,.065,.016,1)))
    score=g.linear(grain,.082,-.036)
    rough=g.add(score,g.add(g.mul(edge,.100),g.mul(gloss,-.04)))
    g.put('Roughness',g.linear(g.add(g.source('Roughness'),rough),1,0,True))
    # A separate, faint line left by the die on the facets.
    shallow=g.node('Bump',.46,.008)
    g.wire(shallow.inputs['Normal'],g.source('Normal'))
    g.wire(shallow.inputs['Height'],grain)
    g.put('Normal',shallow.outputs[0])
    slot.material=g.material
