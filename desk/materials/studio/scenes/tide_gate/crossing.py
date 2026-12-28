"""Short wind waves in the open channel, with a quiet strip over the landing.

Retain the five underlying swells. Use an explicit phase slope instead of
a texture gradient where the short waves can be resolved. This changes
the normal on both sides, never the number, position or energy of lamps.
"""
from math import sqrt,tau
from .bench import photons as P

# A slope target over this small fictitious reach. No wind-speed inversion.
SHORT = .136
LONG = .503
SEED = 11417
START = 8.25
END = 12.35
PROFILES = {'fetch':.105,'gust':.146}


def sea(name):
    return P.fan(21,SHORT,LONG,PROFILES[name],SEED)


def build(s,part,name):
    from .focusing import Extend,textures
    bank=sea(name)
    assert part['moving']
    m=s.objects[part['surface']].data.materials[0]
    g=Extend(m)
    geom,=(n for n in g.graph.nodes if n.type=='NEW_GEOMETRY')
    wet,=(n for n in g.graph.nodes if n.type=='BSDF_GLASS')
    before=wet.inputs['Normal'].links[0].from_socket
    o,v=g.op,g.vec
    p=geom.outputs['Position']
    x,y,z=textures(g,p)
    open_water=o('MAXIMUM',g.smooth(y,START,END),g.smooth(x,-.95,-3.15))
    # Keep the quieter surface at very long range. The mesh deliberately
    # filters sub-grid swell towards the distant towers.
    gain=o('MULTIPLY',open_water,g.smooth(y,60.,33.),label='Reach of the wind')
    turn=o('MULTIPLY_ADD',geom.outputs['Backfacing'],2.,-1.)
    slope=(0.,0.,0.)
    for a,kx,ky,w in P.waves(bank,part['seconds']):
        arg=o('ADD',v('DOT_PRODUCT',p,(kx,ky,0.)),w)
        tangent=v('SCALE',(a*kx,a*ky,0.),o('COSINE',arg))
        slope=v('ADD',slope,tangent)
    normal=geom.outputs['Normal']
    norm=v('NORMALIZE',v('ADD',normal,v('SCALE',slope,turn)))
    # Mix as signed vectors. A colour socket would make it easier to
    # accidentally clip the negative slope of a passing wave.
    out=v('NORMALIZE',v('ADD',before,v('SCALE',v('SUBTRACT',norm,before),gain)),
          label='Tangent tilt across the channel')
    g.link(out,wet.inputs['Normal'])
    return dict(name=name,measured='normal model, no mesh displacement',waves=list(bank),
                rmsSlope=sqrt(sum(.5*(a*tau/w)**2 for a,w,*_ in bank)),
                bounds=[START,END,33.,60.],profile='21 components, local tangent slopes',
                shelter=[-.95,-3.15],roughness=wet.inputs['Roughness'].default_value,
                changes='surface normal only',material=m.name)
