"""Fittings for the observatory. One unit = 1 mm. X right, Y up, Z to the reader."""
from contextlib import contextmanager
from math import cos, sin, tau, radians
import bpy
from mathutils import Matrix, Vector as V
from studio import ball, box, mesh, solid
from library.materials import stock
from library.trial import window

UP, RIGHT, FRONT = V((0, 1, 0)), V((1, 0, 0)), V((0, 0, 1))
EYE = V((0, 310, 1200))
FOCAL, HORIZON = 1750, 300
WIDTH, HEIGHT = 1672, 940.5


def project(p):
    scale = FOCAL / (EYE.z-p[2])
    return ((WIDTH*.5 + scale*p[0])/WIDTH, (HORIZON + scale*(EYE.y-p[1]))/HEIGHT)


@contextmanager
def section(label):
    """Keep the saved Blender file navigable without coupling transforms to lighting."""
    parent = bpy.context.scene.collection
    group = bpy.data.collections.new(label)
    parent.children.link(group)
    before = set(parent.objects)
    yield
    for ob in list(parent.objects):
        if ob not in before:
            group.objects.link(ob)
            parent.objects.unlink(ob)


def many(label, lines, thickness, mat, closed=False, detail=1):
    """Batch disconnected pen strokes and wires, including tapered strokes."""
    data = bpy.data.curves.new(label, 'CURVE')
    data.dimensions = '3D'
    data.bevel_depth = thickness
    data.bevel_resolution = detail
    data.use_fill_caps = True
    for line in lines:
        sp = data.splines.new('POLY')
        sp.points.add(len(line)-1)
        for p, q in zip(sp.points, line):
            p.co = (*q[:3], 1)
            if len(q) == 4:
                p.radius = q[3]
        sp.use_cyclic_u = closed
    data.materials.append(mat)
    obj = bpy.data.objects.new(label, data)
    bpy.context.collection.objects.link(obj)
    return obj


def wire(label, line, thickness, mat, closed=False):
    return many(label, [line], thickness, mat, closed, 2)


def axial(name, p, axis, profile, mat, count=64, sleeve=False):
    o = window.turn(name, p, axis, profile, mat, count, sleeve)
    o.name = name
    return o


def post(label, a, b, radius, mat, edge=.25, count=36):
    axis = V(b) - V(a)
    h = axis.length
    r = min(.45*h, radius*.45, edge)
    return axial(label, a, axis, [(0, radius-r), (r, radius), (h-r, radius), (h, radius-r)], mat, count)


def circle(p, axis, radius, steps=96):
    axis, u, v = window.basis(axis)
    return [V(p) + radius*(cos(i*tau/steps)*u + sin(i*tau/steps)*v) for i in range(steps)]


def rim(label, p, axis, radius, thick, mat, steps=96):
    return wire(label, circle(p, axis, radius, steps), thick, mat, True)


def grid(label, fn, u, v, mat, smooth=True):
    points = [fn(i/u, j/v) for j in range(v+1) for i in range(u+1)]
    quads = [(a,a+1,a+2+u,a+1+u) for j in range(v) for i in range(u) for a in [j*(1+u)+i]]
    return mesh(label, points, quads, mat, smooth)


def tilt(deg, axis='Y'):
    return Matrix.Rotation(radians(deg), 3, axis)


def make_stock(material, label, builder, *args):
    shader = stock.Surface(label, stock.STOCK[material], 'physical')
    builder(shader, *args)
    return shader.material


def emittance(name, rgb, intensity):
    m = solid(name, rgb)
    inp = m.node_tree.nodes["Principled BSDF"].inputs
    inp['Emission Color'].default_value = (*rgb, 1)
    inp['Emission Strength'].default_value = intensity
    m.cycles.emission_sampling = 'NONE'
    return m


def figured(name, base, peak, scale, gloss=.5, coat=0, metal=0, depth=.1):
    g = window.Finish(name)
    g.material.name = name
    n = g.grain(scale, 3.5, .45)
    d = g.noise(2.4, 2.8)
    shade = g.linear(g.add(n, g.mul(d,.18)), 2.35, -.88, True)
    g.relief(g.add(d, g.mul(n, .5)), depth, .4)
    g.finish(g.mix(shade, (*base,1), (*peak,1)), g.linear(d,.21,gloss-.105,True), metal, coat)
    g.put('Coat Roughness', .16)
    return g.material


def globe_glass():
    """Large flat cuts with partial transmission. The star path remains readable."""
    g = window.Finish('Flint')
    glass = g.node('BsdfGlass', (.68,.82,.996,1), .035, 1.49).outputs[0]
    through = g.node('BsdfTransparent', (.88,.925,.998,1)).outputs[0]
    sheen = g.node('BsdfAnisotropic', (.65,.86,1,1), .058).outputs[0]
    edge = g.node('Fresnel',1.54).outputs[0]
    mix = g.node('MixShader',g.linear(edge,.74,.064,True),through,glass).outputs[0]
    result = g.node('MixShader',g.linear(edge,.82,.078,True),mix,sheen).outputs[0]
    g.wire(g.out.inputs['Surface'], result)
    return g.material


def walnut():
    """Reorient the Explorer timber recipe for a horizontal board and add rubbed wax."""
    g = stock.Surface('reading table', stock.STOCK['wood'], 'physical')
    v = g.node('SeparateXYZ',g.object).outputs
    g.object = g.node('CombineXYZ',v['X'],v['Z'],v['Y']).outputs[0]
    uv = g.mapped(g.record)
    pigment, data = g.record['maps']
    albedo = g.image(pigment, uv)
    bump, roughness, coat = g.packed(data, uv)
    dark = g.node('MixRGB',1,albedo,(.62,.45,.42,1),blend_type='MULTIPLY').outputs[0]
    g.relief(bump,.20,.63)
    g.put('Coat Roughness', .19)
    g.finish(dark, g.linear(roughness,.55,.135), 0, g.linear(coat,.105,.065))
    return g.material


def materials():
    return dict(
        wood=walnut(), oak=window.oak('Shelving', True),
        brass=make_stock('brass','Instrument',stock.metal,.32,.196),
        gold=solid('Polished bead',(.91,.545,.178),1,.153),
        olive=window.alloy('Old brass',(.59,.325,.075),(.11,.053,.014),.258),
        bronze=window.alloy('Gunmetal',(.171,.085,.035),(.064,.037,.021),.31),
        copper=make_stock('copper','Siphon',stock.metal,.26,.218),
        steel=solid('Pewter',(.28,.35,.47),.97,.23),
        leather=make_stock('oxblood','leather',stock.leather,stock.STOCK['oxblood'],.48,.19,False),
        navy=figured('Indigo casein',(.008,.015,.04),(.042,.077,.16),(32,118,100),.46,.06),
        blue=figured('Vitreous cobalt',(.002,.006,.053),(.01,.071,.32),(24,17,14),.236,.52,.264,.04),
        black=solid('Hardened iron',(.01,.014,.025),.46,.33),
        cloth=figured('Indigo silk',(.009,.014,.066),(.043,.061,.215),(14,45,33),.47,.07,0,.15),
        wall=figured('Powdered lapis',(.022,.038,.085),(.078,.127,.247),(75,96,109),.64,.013,0,.68),
        vellum=figured('Laid paper',(.56,.38,.20),(.965,.84,.59),(23,3,36),.79,0,0,.055),
        edge=figured('Fore edge',(.23,.092,.03),(.84,.537,.21),(50,.66,63),.5,0,.12,.17),
        bone=solid('White porcelain',(.872,.831,.791),0,.213,.44),
        ink=solid('Iron gall',(.008,.022,.101),0,.655),
        flint=globe_glass(), glass=window.glazing(),
        star=emittance('Vega',(.17,.335,1),28), dust=emittance('Ephemeris',(.233,.41,1),3.7),
        lining=emittance('Milk glass',(1,.46,.106),0),
        foil=emittance('Illuminated print',(1,.671,.232),.43),
        coal=solid('Print slot',(.003,.002,.006),0,.76),
        flame=emittance('Pilot', (1,.32,.048),11),
        jade=figured('Ivy',(.004,.033,.016),(.109,.201,.031),(15,12,17),.37,.136),
        tea=solid('Darjeeling',(.079,.014,.002),0,.116,.314),
    )
