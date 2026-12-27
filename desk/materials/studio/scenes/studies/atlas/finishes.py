"""All sheet and edge finishes are local. Images are generated and packed in memory."""
import bpy
import numpy as np
from library.trial.window import Finish
from scenes.trial.workshop import solid
from . import rag

STOCK = {
    'ivory': ((.269, .158, .078, 1), (.825, .686, .464, 1)),
    'oat': ((.219, .093, .034, 1), (.694, .489, .284, 1)),
}


def impression(side, values, *, study_stock=True):
    """Use the earlier E/F response only for a matched stock comparison."""
    from . import plates
    ink = plates.make(side, values['plate'], values['detail'])
    label = '{} {} {}'.format(values['plate'], values['detail'], 'verso' if side < 0 else 'recto')
    page = bpy.data.images.new(label, *ink.size, alpha=False)
    page.colorspace_settings.name = 'sRGB'
    # Convert the top-down engraving to Blender's bottom-up pixel order.
    rgba = np.asarray(ink.convert('RGBA'))[::-1].astype('f')
    rgba *= 1 / 255
    page.pixels.foreach_set(rgba.ravel())
    page.update()
    page.pack()

    g = Finish('Rag paper')
    g.material.name = 'Atlas · ' + label
    uv = g.node('TexCoord').outputs['UV']
    formation = bpy.data.images.new('Rag · ' + label, *rag.SIZE, alpha=study_stock)
    formation.colorspace_settings.name = 'Non-Color'
    if study_stock:
        formation.alpha_mode = 'CHANNEL_PACKED'
    packed = rag.packed(side, study_stock=study_stock)
    formation.pixels.foreach_set(packed[::-1].ravel())
    formation.update()
    formation.pack()
    pulp = g.node('TexImage', uv, image=formation, extension='EXTEND')
    pulp.name = 'Rag formation'
    if study_stock:
        pulp.interpolation = 'Cubic'
    tone, age, tooth = g.node('SeparateColor', pulp.outputs[0]).outputs[:3]
    base = g.mix(tone, *STOCK[values['paper']])
    base = g.mix(age, base, (.14, .056, .013, 1))
    dye = g.node('TexImage', uv, image=page, extension='EXTEND').outputs[0]
    if study_stock:
        # In a 13.6 mm field the 6 samples/mm pulp map is already visible.
        # Let the felt texture continue through its sampling limit.
        felt = g.grain((.18,.076,.085),2,.35)
        thread = g.grain((.061,.147,.48),1.6,.41)
        tuft = g.linear(g.add(felt,thread),.061,-.026,True)
        base = g.mix(tuft,base,(.184,.086,.036,1))
        tooth = g.add(tooth,g.mul(g.add(felt,g.mul(thread,.65)),.048))
    albedo = g.node('MixRGB', 1, base, dye, blend_type='MULTIPLY').outputs[0]
    # The ink and the shallow impression use the same UV, even on the shoulder.
    intensity = g.node('RGBToBW', dye).outputs[0]
    height = g.mul(tooth, 2) if study_stock else tooth
    g.relief(g.add(height, g.mul(intensity, .071)), .205, .68)
    g.put('Specular IOR Level', .23 if study_stock else .135)
    g.put('Diffuse Roughness', .43)
    g.put('Thin Wall', True)
    # Thin Wall uses the sheet's scattering response under backlight. Dense
    # ink masks it on the same UV as the albedo. The guard has a blank margin.
    scatter = pulp.outputs['Alpha'] if study_stock else .056
    g.put('Subsurface Weight', g.mul(intensity, scatter))
    g.put('Sheen Weight', .027)
    g.put('Sheen Tint', (.53,.296,.122,1))
    rough = (g.add(g.linear(tooth, .21, .56), g.mul(age, -.06)) if study_stock else
             g.add(g.linear(tooth, .24, .69), g.mul(age, -.127)))
    g.finish(albedo, rough)
    return g.material


def cut(paper, loose=False):
    g = Finish('Cut rag')
    g.material.name = 'Atlas · Cut ' + paper
    fiber = g.grain((.83, .21, .92), 2, .18)
    floc = g.grain((7.7, 1.5, 6), 2.2, .5)
    tint = g.node('Attribute', attribute_name='Pulp').outputs['Fac']
    tone = g.linear(g.add(tint, g.add(g.mul(fiber,.61), g.mul(floc,.36))), 1., -.45, True)
    _, high = STOCK[paper]
    g.relief(fiber, .083, .59)
    dark = (.278, .131, .045, 1)
    light = (high[0]*1.09, high[1]*1.04, high[2]*.92, 1)
    g.put('Diffuse Roughness', .49)
    g.put('Specular IOR Level', .19)
    g.put('Sheen Weight', .049)
    if loose:
        # Two rough interfaces on each of five loose leaves. Allow diffuse
        # skylight to enter narrow cavities underneath the front lip.
        g.put('Thin Wall', True)
        g.put('Subsurface Weight', g.linear(floc, .073, .41))
    else:
        g.put('Thin Wall', True)
        g.put('Subsurface Weight', .189)
    g.finish(g.mix(tone, dark, light), .742)
    return g.material


def skin(cover, *, detailed=True):
    """Waxed binding leather in local millimetres. False retains the H proof."""
    g = Finish('Atlas · ' + cover)
    if not detailed:
        dark, light = (((.024,.003,.004,1), (.245,.032,.018,1)) if cover=='oxblood'
                       else ((.003,.009,.021,1), (.033,.078,.147,1)))
        stain = g.grain((18, 7, 18), 3.1, .32)
        crush = g.grain((2.1, .7, 2.3), 3.1, .63)
        cells = g.node('TexVoronoi',g.object,feature='DISTANCE_TO_EDGE')
        cells.inputs['Scale'].default_value = .64
        grain = g.linear(cells.outputs['Distance'], 7.4, 0, True)
        raised = g.add(g.mul(grain,.48), crush)
        rubbed = g.linear(g.add(g.mul(raised,.48),stain), 2.52, -1.79, True)
        g.put('Coat Roughness', .29)
        g.relief(raised, .167, .6)
        g.finish(g.mix(rubbed, dark, light), g.linear(rubbed, -.23, .6), 0, .15)
        return g.material

    if cover == 'oxblood':
        dark, light, rub = (.034,.0034,.004,1), (.214,.022,.014,1), (.365,.104,.046,1)
    else:
        dark, light, rub = (.003,.008,.021,1), (.035,.072,.149,1), (.123,.157,.194,1)
    dye = g.grain((18, 8, 21), 3, .31)
    flex = g.grain((2.9, 1.15, 3.2), 2.2, .38)
    grain = g.grain((.45, .32, .53), 2.4, .17)
    drag = g.grain((3.7, .52, 4.1), 2, .32)

    # Short branching valleys. The two sets cross and fade independently as
    # the leather stretches around the board, keeping the crowns unoutlined.
    def crease(field, centre, slope, broken):
        distance = g.math('ABSOLUTE', g.add(field, -centre))
        return g.mul(g.linear(distance, -slope, 1, True), g.cut(broken, .41, 6.2))

    long = crease(flex, .487, 27, grain)
    short = crease(g.grain((.83,.56,.94), 1.8, .26), .52, 22, drag)
    folds = g.math('MAXIMUM', long, g.mul(short, .72))
    folds.node.label = 'Broken creases'

    # Isolated pore centres. In a plane through a seed the maximum diameter
    # is 2 × .225 / 7.1 mm. Most intersections with the surface are smaller.
    seeds = g.node('TexVoronoi', g.object, feature='F1')
    seeds.inputs['Scale'].default_value = 7.1
    pits = g.linear(seeds.outputs['Distance'], -1/.225, 1, True)
    pits.node.label = 'Follicles'

    # The boards turn over at |x| = 184 and |z| = 151 around a 4.5 mm
    # mid-plane. Keep the recessed gilt field quieter than the rounded lips.
    x,y,z = g.node('SeparateXYZ',g.object).outputs
    end = g.cut(g.math('ABSOLUTE',z), 144.6, .33)
    side = g.cut(g.math('ABSOLUTE',x), 177.6, .33)
    lip = g.cut(g.math('ABSOLUTE',g.add(y,-4.5)), 2.26, .89)
    exposed = g.mul(lip, g.math('MAXIMUM',end,side))
    polish = g.mul(exposed, g.cut(g.add(dye,g.mul(drag,.43)), .49, 3.4))
    polish.node.label = 'Burnished returns'
    scuff = g.mul(polish, g.cut(g.add(drag,g.mul(grain,.32)), .79, 5.7))
    scuff.node.label = 'Rubbed through'

    tone = g.add(g.linear(dye, 1.46, -.69), g.add(g.mul(flex,.51), g.mul(grain,.28)))
    hollows = g.add(g.mul(folds,.62), g.mul(pits,.32))
    tint = g.linear(g.add(tone, g.mul(hollows,-.46)), 1, 0, True)
    pigment = g.mix(g.mul(scuff,.72), g.mix(tint,dark,light), rub)
    surface = g.add(g.mul(grain,.71), g.mul(flex,.86))
    height = g.mul(g.add(surface, g.mul(hollows,-1)), g.linear(polish,-.27,1))
    g.relief(height, .081, .64)
    g.put('Specular IOR Level', .38)
    g.put('Coat Roughness', g.linear(polish,-.13,.37))
    rough = g.add(g.linear(polish,-.165,.485), g.add(g.mul(hollows,.19), g.mul(scuff,.14)))
    g.finish(pigment, rough, 0, g.linear(polish,.095,.044))
    return g.material


def bookcalf(cover):
    """Turned case leather. All pieces share coordinates in book millimetres."""
    from library.materials import stock
    grain_mm = stock.STOCK['saddle']['mapping']['grainMm']
    if cover == 'oxblood':
        dye = stock.STOCK['oxblood']
        body, nap = dye['linearRGB'], dye['napRGB']
    elif cover == 'indigo':
        body, nap = (.018, .037, .082), (.123, .157, .194)
    else:
        raise ValueError('Unknown cover: ' + str(cover))
    g = Finish('Atlas · Book calf · ' + cover)
    x, y, z = g.node('SeparateXYZ', g.object).outputs

    def absolute(field):
        return g.math('ABSOLUTE', field)

    def band(distance, radius):
        return g.linear(absolute(distance), -1/radius, 1, True)

    # The stock panel map includes a pressed border. Make the height and
    # roughness here so that marks follow the binding, including its turns.
    # Warp the three axes independently. Varying compression loses some
    # boundaries altogether and leaves others stretched across a fold.
    fold = g.grain((9.6, 4.2, 12.5), 3, .46)
    pressure = g.grain((1.72, .87, 1.4), 2.3, .18)
    warp = g.noise(1.13, 2.1).node.outputs['Color']
    bent = g.vector('ADD', g.object, g.vector('MULTIPLY', warp, (.89, .62, .78)))
    stretched = g.vector('MULTIPLY', bent, (.85, 1.08, 1.03))
    cells = g.node('TexVoronoi', stretched, feature='DISTANCE_TO_EDGE')
    cells.inputs['Scale'].default_value = 1 / grain_mm
    valleys = g.linear(cells.outputs['Distance'], -7.3, 1, True)
    grain = g.mul(valleys, g.cut(pressure, .29, 3.55))
    grain.node.label = 'Compressed grain'

    # Shallow transverse cracks and much smaller isolated follicles.
    pull = g.grain((4.6, .64, .75), 2, .37)
    cracks = g.mul(band(g.add(pull, -.49), .041), g.cut(fold, .39, 5.7))
    pores = g.node('TexVoronoi', g.object, feature='F1')
    pores.inputs['Scale'].default_value = 6.25
    pits = g.linear(pores.outputs['Distance'], -4.5, 1, True)
    tooth = g.grain((.23, .125, .17), 1.7)

    # Ease the pressed grain across the shoulder. The leather is stretched
    # thin over the back, while the finer pores continue across the fold.
    ax, az = absolute(x), absolute(z)
    ramp = g.linear(ax, -1/11, 27/11, True)
    tension = g.mul(g.mul(ramp, ramp), g.linear(ramp, -2, 3))
    tension.node.label = 'Tension across the back'

    # The dark flex follows the working hinge at |x| = 17. Basing it on
    # depth into the rounded corner exaggerated each impressed gold line.
    # A second rubbed crest follows the asymmetric grip in cover.back().
    terminal = g.cut(az, 145.4, .21)
    offset = g.add(ax, g.linear(pressure, 1.24, -17.62))
    grip = g.add(ax, g.linear(g.mul(x, z), .025/151, -.849*17))
    web = g.mul(band(grip, 1.45), terminal)
    ridge = g.math('MAXIMUM', band(g.add(offset, -.28), 1.57), g.mul(web, .64))
    hollow = g.mul(band(g.add(offset, 1.36), 1.76), g.cut(pull, .282, 3.81))
    hollow.node.label = 'Dark flex beside the shoulder'
    end = g.math('MAXIMUM', g.cut(az, 146, .37), g.cut(ax, 179, .37))
    lip = g.mul(end, g.cut(absolute(g.add(y, -4.5)), 2.21, .86))
    lip = g.mul(lip, g.cut(ax, 17.5, .15))

    # Repeated handling flattens the high points. Abrasion breaks through
    # that polish in a narrow, discontinuous strip down the joint.
    reach = g.math('MAXIMUM', ridge, g.mul(lip, .74))
    rubbed = g.mul(reach, g.cut(g.add(fold, g.mul(pull, .38)), .466, 4.7))
    rubbed.node.label = 'Waxed returns and shoulders'
    fibres = g.add(g.add(pull, g.mul(tooth, .64)), g.mul(pressure, .67))
    torn = g.mul(g.math('MAXIMUM', ridge, g.mul(lip, .23)), g.cut(fibres, 1.17, 5.7))
    torn.node.label = 'Exposed nap'
    polish = g.mul(rubbed, g.linear(torn, -1, 1))

    compressed = g.mul(grain, g.linear(tension, -.15, .245))
    creases = g.mul(cracks, g.linear(tension, -.065, .17))
    fissures = g.add(compressed, g.add(creases, g.mul(pits, .116)))
    crown = g.add(g.mul(pressure, .61), g.mul(tooth, .118))
    height = g.add(crown, g.mul(fissures, -1))
    g.relief(g.mul(height, g.linear(polish, -.34, 1)), .193, .74)
    stain = g.add(g.linear(fold, 1.83, -.638), g.mul(pressure, .72))
    stain = g.add(stain, g.mul(hollow, -.19))
    tint = g.linear(fissures, -1.32, stain, True)
    dyed = g.mix(tint, stock.rgba(body, .19), stock.rgba(body, 1.62))
    pigment = g.mix(g.mul(torn, .87), dyed, stock.rgba(nap))
    rough = g.add(g.linear(pressure, .43, .23), g.mul(fissures, .49))
    rough = g.add(rough, g.add(g.mul(polish, -.17), g.mul(torn, .18)))
    g.put('Sheen Weight', g.mul(torn, .13))
    g.put('Coat Roughness', g.linear(polish, -.14, .35))
    g.finish(pigment, rough, 0, g.linear(polish, .081, .039))
    return g.material


def liner():
    """Warm woven reinforcement inside the hollow, with a folded return."""
    g = Finish('Atlas · Back lining')
    pulp = g.grain((1.2,.53,1.9),3,.14)
    fibres = g.grain((.103,.133,.65),2)
    cross = g.grain((.41,.11,.119),1.8)
    shade = g.linear(g.add(pulp,g.mul(fibres,.66)),1.44,-.74,True)
    g.relief(g.add(fibres,g.mul(cross,.7)),.072,.66)
    g.put('Specular IOR Level',.16)
    g.finish(g.mix(shade,(.051,.022,.009,1),(.157,.069,.025,1)),.83)
    return g.material


def binding(m, values, *, detailed=True):
    leather = bookcalf(values['cover']) if detailed else skin(values['cover'])
    return dict(hide=leather, foil=m['gold'], shade=m['olive'], edge=cut(values['paper']),
                back=liner(),
                linen=solid('Atlas · Unbleached thread', (.92, .664, .362), 0, .69),
                silk=solid('Atlas · Indigo thread', (.009, .021, .084), 0, .41, .12))
