"""Inner parts only. Geometry and optical distances are measured in mm."""
from library.trial.window import Finish
from scenes.studies.star_glass import machined


def phosphor(label, color, strength, sample=True, coat=.23):
    g = Finish('Glass · '+label)
    g.finish(tuple(.36*x for x in color)+(1,), .28, .04, coat)
    g.put('Coat Roughness',.088)
    g.put('Emission Color', (*color,1))
    g.put('Emission Strength', strength)
    g.material.cycles.emission_sampling = 'AUTO' if sample else 'NONE'
    return g.material


def marble(label, tint, density, slope):
    # A single front refraction on the way to a real, smaller luminous body.
    # No facing mask. The apparent diameter follows the glass curvature.
    g = Finish('Glass · '+label)
    polish = g.linear(g.grain((1.4,.75,2.1),2,.35), .021, slope)
    surface = g.node('BsdfGlass',(1,1,1,1),polish,1.485)
    surface.distribution = 'MULTI_GGX'
    volume = g.node('VolumeAbsorption',(*tint,1),density)
    g.wire(g.out.inputs['Surface'],surface.outputs[0])
    g.wire(g.out.inputs['Volume'],volume.outputs[0])
    return g.material


def light_body(label, colour, power):
    # Isotropic radiance in the body of the mantled source. Across a short
    # chord at the edge this contributes less light than through the centre.
    g = Finish('Glass · '+label)
    for link in list(g.out.inputs['Surface'].links):
        g.tree.links.remove(link)
    source = g.node('Emission',(*colour,1),power)
    g.wire(g.out.inputs['Volume'],source.outputs[0])
    return g.material


def enamel():
    g = Finish('Glass · blued dished star mask')
    metal = g.grain((8,13,16),3.7,.19)
    fleck = g.grain((.31,.27,.39),3.6,.24)
    blue = g.mix(g.linear(metal,1.26,-.20,True), (.008,.021,.081,1), (.021,.112,.227,1))
    g.finish(blue,g.linear(fleck,.16,.234),.34,.265)
    g.put('Coat Roughness',g.linear(fleck,.115,.111))
    g.relief(fleck,.008,.38)
    return g.material


def stocks():
    local = dict(plate=None,figures=None)
    machined.finish(local,detail=True)
    local.update({
        'dome':enamel(),
        'pale':phosphor('frosted silver',(.53,.72,1),.115,False),
        'deep':phosphor('blued collars',(.03,.07,.155),.028,False),
        'cup':phosphor('clearance liner',(.007,.018,.036),0,False),
        'north':marble('ice cover',(.14,.66,.97),.156,.039),
        'south':marble('honey cover',(1,.45,.075),.19,.042),
        'ice':light_body('blue opal',(.055,.37,1),.39),
        'amber':light_body('sunstone',(1,.289,.028),.53),
        'hot':phosphor('limelight',(.97,.991,1),11.2),
        'ember':phosphor('electrum',(1,.87,.61),12.8),
        'route':phosphor('transit fibre',(.49,.82,1),1.22),
        'pip':phosphor('ruling',(.81,.9,1),1.5),
        'fifth':phosphor('fifth',(1,.75,.32),2.1),
        'scatter':phosphor('blind diffuser',(.34,.66,1),2.25),
        'port':phosphor('silver ports',(.72,.86,1),2.27,False),
        'port2':phosphor('electrum ports',(1,.6,.21),1.63,False),
        'port3':phosphor('field ports',(.34,.61,1),.77,False),
    })
    return local
