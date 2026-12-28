"""Inner finishes. No room material is edited. All distances in millimetres."""
from math import tau
from library.trial.window import Finish


def polar(g):
    h=g.dot(g.object,(0,0,1))
    in_plane=g.vector('MULTIPLY',g.object,(1,1,0))
    r=g.node('VectorMath',in_plane,operation='LENGTH').outputs['Value']
    # Across the wall. The brush direction itself is circumferential.
    tangent=g.vector('CROSS_PRODUCT',(0,0,1),in_plane)
    g.put('Tangent',g.node('VectorMath',tangent,operation='NORMALIZE').outputs[0])
    return r,h


def fired(warm=False):
    """Opaque vitreous enamel over sheet metal. The diffuse and glaze faces
    share the broad orange peel. Only the glaze catches fine surface ripples.
    """
    g=Finish('Liner · white vitreous')
    r,h=polar(g)
    bath=g.noise(6.7,2.4,distortion=.19)
    ripple=g.noise(.684,2.12)
    frit=g.noise(.123,1.9)
    trace=g.add(h,g.add(g.mul(r,-.42),g.mul(bath,.144)))
    spin=g.math('SINE',g.mul(trace,tau/.42))
    g.relief(g.add(ripple,g.add(g.mul(frit,.22),g.mul(spin,.044))),.013,.44)
    body=g.mix(bath,(.639,.672,.705,1),(.792,.807,.816,1))
    if warm:
        body=g.mix(bath,(.494,.464,.382,1),(.709,.702,.64,1))
    g.finish(body,g.linear(bath,.145,.287),0,.87)
    g.put('Specular IOR Level',.095)
    g.put('Coat Roughness',g.linear(frit,.132,.11))
    g.put('Coat IOR',1.50)
    veil=g.add(g.mul(bath,2.2),g.add(ripple,g.add(g.mul(frit,.121),g.mul(spin,.031))))
    bump=g.node('Bump',.49,.027)
    g.wire(bump.inputs['Height'],veil)
    g.put('Coat Normal',bump.outputs[0])
    return g.material


def plated(bright=True,tint='nickel'):
    """Anisotropic plated sheet with fine radial tool feed on both lands and rims."""
    g=Finish(('Burnished ' if bright else 'Drawn ')+tint)
    r,h=polar(g)
    bath=g.noise(3.28,3.2,distortion=.22)
    stroke=g.add(g.add(h,g.mul(r,-.58)),g.mul(bath,.052))
    along=g.dot(g.object,(.062,.081,0))
    u=g.node('CombineXYZ',stroke,along,g.mul(r,.076)).outputs[0]
    grit=g.noise(.101,2.5,u,.058)
    skim=g.mul(g.math('SINE',g.mul(stroke,tau/.187)),g.cut(bath,.31,3.3))
    buff=g.add(grit,g.mul(skim,.172))
    colours={'nickel':((.40,.371,.342,1),(.722,.718,.675,1)),
             'aluminium':((.61,.62,.637,1),(.845,.846,.854,1)),
             'brass':((.459,.207,.064,1),(.94,.638,.248,1)),
             'bronze':((.168,.085,.044,1),(.431,.226,.103,1))}
    body=g.mix(g.cut(bath,.132,1.41),*colours[tint])
    g.relief(buff,.0048 if bright else .009,.37)
    g.finish(body,g.linear(g.add(grit,g.mul(bath,.37)),.129,.121 if bright else .27),1)
    g.put('Anisotropic',.53 if bright else .72)
    return g.material


def flashed(t=.63):
    """Diffusely transmitting inner layer. Both lobes respond to incident
    illumination. The shell's own emission is zero even when switched on.
    """
    g=Finish('Opal · fired scattering face')
    field=g.noise(5.43,2.18,distortion=.23)
    grain=g.noise(.109,1.9)
    bump=g.node('Bump',.37,.012)
    g.wire(bump.inputs['Height'],g.add(grain,g.mul(field,.57)))
    scatter=g.node('BsdfTranslucent')
    g.wire(scatter.inputs['Color'],g.mix(field,(.861,.889,.942,1),(.956,.968,.965,1)))
    g.wire(scatter.inputs['Normal'],bump.outputs[0])
    matte=g.node('BsdfDiffuse')
    g.wire(matte.inputs['Color'],(.933,.948,.96,1))
    g.wire(matte.inputs['Roughness'],.32)
    g.wire(matte.inputs['Normal'],bump.outputs[0])
    share=g.linear(field,.106,t-.053,True)
    g.wire(g.out.inputs['Surface'],g.node('MixShader',share,matte.outputs[0],scatter.outputs[0]).outputs[0])
    return g.material


def clear(roughness=.062):
    """Blown outside with the long, weak ripples of a fire-polished skin."""
    g=Finish('Opal · blown outer face')
    gather=g.grain((1.91,1.91,3.12),1.85,.13)
    swirl=g.noise(5.34,2,distortion=.4)
    speck=g.noise(.169,1.6)
    bump=g.node('Bump',.46,.014)
    g.wire(bump.inputs['Height'],g.add(gather,g.add(g.mul(swirl,1.84),g.mul(speck,.054))))
    surface=g.node('BsdfGlass')
    g.wire(surface.inputs['Color'],(.989,.997,.995,1))
    g.wire(surface.inputs['Roughness'],g.linear(gather,.033,roughness-.0165))
    g.wire(surface.inputs['IOR'],1.49)
    g.wire(surface.inputs['Normal'],bump.outputs[0])
    g.wire(g.out.inputs['Surface'],surface.outputs[0])
    return g.material
