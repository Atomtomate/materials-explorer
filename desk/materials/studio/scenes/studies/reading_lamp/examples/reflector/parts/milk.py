"""Compare a diffusing outside and a fused, near-Lambertian opal on the
existing bulb. Only the original emitter contributes surface emission.
"""
from library.trial.window import Finish
from scenes.studies.reading_lamp.examples.fitting.engraving import Layer


def etch(slot):
    """Cold polish left on a milky outside. The original, clear glass
    lobe still refracts the inner flash. Direct room light can now reach
    the scattered fraction on the front without twice crossing glass.
    """
    g=Layer(slot.material,'White flash · satin face')
    glass=next(n for n in g.tree.nodes if n.type=='BSDF_GLASS')
    n=glass.inputs['Normal'].links[0].from_socket
    layer=g.noise(4.81,2.7,distortion=.22)
    dust=g.noise(.128,2.08)
    skin=g.add(layer,g.mul(dust,.11))
    g.wire(glass.inputs['Roughness'],g.linear(skin,.083,.073))
    g.finish(g.mix(layer,(.798,.84,.868,1),(.912,.92,.906,1)),.277,0)
    g.put('Normal',n)
    g.put('IOR',1.49)
    fog=g.linear(skin,.145,.388)
    g.wire(g.out.inputs['Surface'],g.node('MixShader',fog,glass.outputs[0],g.bs.outputs[0]).outputs[0])
    slot.material=g.material


def milk(slots,t=.386):
    """Alternative collapsed scattering layer. Use a single pair of
    diffuse transmission and reflection lobes under a Fresnel surface.
    The second boundary transmits without refraction in this thin limit.
    """
    g=Finish('Milky glass · pressed face')
    swirl=g.grain((1.91,1.91,3.12),1.85,.13)
    draw=g.noise(4.9,2.4,distortion=.31)
    frit=g.noise(.15,1.6)
    bump=g.node('Bump',.54,.013)
    g.wire(bump.inputs['Height'],g.add(swirl,g.add(g.mul(draw,1.82),g.mul(frit,.146))))
    n=bump.outputs[0]
    tint=g.mix(draw,(.855,.90,.925,1),(.952,.958,.945,1))
    own=g.node('BsdfDiffuse')
    inside=g.node('BsdfTranslucent')
    for shade in (own,inside):
        g.wire(shade.inputs['Color'],tint)
        g.wire(shade.inputs['Normal'],n)
    g.wire(own.inputs['Roughness'],.29)
    share=g.linear(draw,.084,t-.042,True)
    base=g.node('MixShader',share,own.outputs[0],inside.outputs[0])
    cover=g.node('BsdfAnisotropic')
    g.wire(cover.inputs['Color'],(.989,.995,1,1))
    g.wire(cover.inputs['Roughness'],g.linear(swirl,.124,.088))
    g.wire(cover.inputs['Normal'],n)
    f=g.node('Fresnel',1.49,n)
    g.wire(g.out.inputs['Surface'],g.node('MixShader',f.outputs[0],base.outputs[0],cover.outputs[0]).outputs[0])
    slots[0].material=g.material
    g=Finish('Milky glass · back boundary')
    inner=g.node('BsdfTransparent')
    g.wire(inner.inputs['Color'],(.957,.964,.968,1))
    g.wire(g.out.inputs['Surface'],inner.outputs[0])
    slots[1].material=g.material
