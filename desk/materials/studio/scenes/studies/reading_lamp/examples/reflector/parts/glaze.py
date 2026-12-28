"""An alternative for the same burnished surface.

Model a thin second toner over the brushed substrate. The upper interface
and the exposed alloy remain distinct. All distances in millimetres.
"""
from scenes.studies.reading_lamp.examples.fitting.engraving import Layer
from scenes.studies.reading_lamp.surfaces import _distance
from . import tooling


def toner(slot):
    """Three-band Beer attenuation, at mean incidence.

    These coefficients are an explicit warm-clear sample, not a measured
    spectrum. Wear follows the spinning tool. No eye or light term is used.
    """
    g=Layer(slot.material,'Amber toner · second coat')
    s,x,y=tooling.frame(g)
    wave=g.noise(8.76,3.8,distortion=.47)
    texture=g.noise(2.69,2.1,distortion=.24)
    fog=g.noise(.38,2.13)
    # Pad grain bears obliquely to the fine circular cut and fades out.
    stroke=g.add(s,g.mul(g.cos(g.add(g.mul(g.a,4),g.mul(s,.111))),.854))
    u=tooling.feed(g,stroke,x,y,5.67)
    wipe=g.noise(1.42,2.23,u,.103)
    edge=g.math('MAXIMUM',_distance(g,g.h,5.65,2.9),_distance(g,g.h,32.11,.86))
    sheltered=g.math('MAXIMUM',_distance(g,g.h,3.5,1.14),_distance(g,g.h,35.04,2.06))
    # From a little film left on the shoulder to a full layer near a joint.
    body=g.add(g.add(g.mul(wave,1.42),g.mul(texture,.74)),g.mul(wipe,.495))
    film=g.linear(g.add(body,g.add(g.mul(edge,-.593),g.mul(sheltered,.72))),.96,-.693,True)
    depth=g.linear(film,.0078,.00195)
    def transmission(k):
        return g.math('EXPONENT',g.mul(depth,-2*k))
    colour=g.node('CombineColor',*(transmission(k) for k in (3.15,13.7,33.1)))
    under=g.node('MixRGB',1,g.source('Base Color'),colour.outputs[0],blend_type='MULTIPLY')
    g.put('Base Color',under.outputs[0])
    # A local recovery of gloss where the rag has cut back the finish.
    g.put('Coat Weight',g.mul(g.source('Coat Weight'),g.linear(film,.47,.492)))
    g.put('Coat Roughness',g.mul(g.source('Coat Roughness'),g.linear(wipe,.23,.724)))
    g.put('Roughness',g.add(g.source('Roughness'),g.linear(g.add(body,g.mul(edge,-.071)),.054,-.082)))
    # Short interruptions in the polish on the body, measured in the plane
    # of machining. The film only partly follows the pressure underneath.
    mop=g.noise(.414,2.13,u,.063)
    mark=g.mul(g.cut(mop,.598,6.12),g.cut(g.add(texture,g.mul(wipe,.28)),.53,4.63))
    cross=g.add(g.mul(mark,-.31),g.add(g.mul(fog,.121),g.mul(wave,2.6)))
    bump=g.node('Bump',.38,.014)
    g.wire(bump.inputs['Normal'],g.source('Coat Normal'))
    g.wire(bump.inputs['Height'],cross)
    g.put('Coat Normal',bump.outputs[0])
    slot.material=g.material
