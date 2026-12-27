"""Close finishes for Cycles. Each object carries its own fabrication axes in mm."""
from library.trial.window import Finish


def clear(frosted=False):
    """Textured reflective veil over the host's emissive glass core."""
    g = Finish('Opal wash' if frosted else 'Clear control')
    clear = g.node('BsdfTransparent',(1,1,1,1)).outputs[0]
    if not frosted:
        g.wire(g.out.inputs['Surface'],clear)
    else:
        frost = g.noise(.26,2)
        g.relief(frost,.014,.45)
        g.finish((.91,.854,.735,1),g.linear(frost,.21,.38),0,.085)
        mix = g.node('MixShader',g.linear(frost,.15,.085),clear,g.bs.outputs[0])
        g.wire(g.out.inputs['Surface'],mix.outputs[0])
    return g.material


def reflector(source,glass=False):
    """Local scattering layer. Read the host's emission socket through a
    single native property link. No Python expression or frame handler.
    """
    g = Finish('Opal glass · envelope' if glass else 'Cream vitreous reflector')
    primary = source.node_tree.nodes['Principled BSDF']
    if glass:
        texture = g.noise(.26,2)
        g.relief(texture,.014,.45)
        g.finish((.80,.852,.89,1),g.linear(texture,.142,.326),0,.19)
        g.put('Coat Roughness',.25)
        g.put('IOR',1.47)
        # A small direct path to the host core remains. Both the front
        # surface and the inner emitter follow the same room dimmer.
        direct = g.node('BsdfTransparent',(1,1,1,1)).outputs[0]
        mix = g.node('MixShader',g.linear(texture,.052,.90),direct,g.bs.outputs[0])
        g.wire(g.out.inputs['Surface'],mix.outputs[0])
    else:
        cloud = g.noise(6.7,2.4)
        tooth = g.noise(.28,2.6)
        g.relief(g.add(tooth,g.mul(cloud,.25)),.023,.46)
        g.finish(g.mix(cloud,(.514,.421,.268,1),(.728,.65,.467,1)),
                 g.linear(tooth,.23,.39),0,.084)
        g.put('Coat Roughness',.37)
    g.put('Emission Color',tuple(primary.inputs['Emission Color'].default_value))
    g.material.cycles.emission_sampling = source.cycles.emission_sampling
    socket = g.bs.inputs['Emission Strength']
    drv = socket.driver_add('default_value').driver
    drv.type = 'AVERAGE'
    var = drv.variables.new()
    var.type = 'SINGLE_PROP'
    var.name = 'dimmer'
    link = var.targets[0]
    link.id_type = 'MATERIAL'
    link.id = source
    link.data_path = 'node_tree.' + primary.inputs['Emission Strength'].path_from_id('default_value')
    return g.material


def _distance(g,value,centre,width):
    return g.linear(g.math('ABSOLUTE',g.add(value,-centre)),-1/width,1,True)


def _brush(g,strength,rotation=.25):
    # Radial-Z gives the circumferential groove direction on every turned
    # part. A quarter revolution puts the long scatter across those cuts.
    tangent = g.node('Tangent',direction_type='RADIAL',axis='Z')
    g.put('Tangent',tangent.outputs[0])
    g.put('Anisotropic',strength)
    g.put('Anisotropic Rotation',rotation)


def _turned(label, *, bell=False, polish=False, steel=False, shaft=False, feature=None, worked=False):
    g = Finish(label)
    h = g.dot(g.object,(0,0,1))
    r = g.node('VectorMath',g.vector('MULTIPLY',g.object,(1,1,0)),
               operation='LENGTH').outputs['Value']
    # r-z space follows a cut over curved shoulders, vertical walls and flats.
    # Do not let a fluted wall break a circumferential line into 24 islands.
    warp = g.noise(4.5,2)
    slow = g.noise(14,3,distortion=.14)
    jitter = g.linear(warp,.062,-.031)
    coords = g.node('CombineXYZ',g.add(h,jitter),g.mul(r,.36 if bell else 1),
                    g.mul(g.dot(g.object,(.62,.78,0)),.023)).outputs[0]
    if shaft:
        coords = g.vector('MULTIPLY',g.object,(1,1,.03))
    ring = g.noise(.385 if bell else .22,1.8,coords)
    brush = g.noise(.116 if bell else .082,1.5,coords)
    patina = g.grain((5.2,5.2,3.8),3.7,.34)
    speck = g.noise(.275,2.4)
    freckle = g.cut(speck,.691,9)
    oxide = g.cut(g.add(patina,g.mul(slow,.49)),.823,5.8)
    if bell:
        # Protected grooves below the retaining nut and at the blue band.
        skirt = _distance(g,h,2.2,2.5)
        crown = _distance(g,r,16.3,4.2)
        land = g.math('MAXIMUM',skirt,crown)
        touch = g.mul(_distance(g,h,8.5,6.8),g.cut(warp,.515,5.1))
        oxide = g.add(g.mul(oxide,.44),g.mul(land,g.linear(speck,.52,.35)))
    else:
        # Exposed rims lose their film before the valleys between them.
        fold = g.linear(g.geo['Pointiness'],-11.2,5.58,True)
        touch = g.linear(g.geo['Pointiness'],9,-4.55,True)
        oxide = g.add(g.mul(oxide,.29),g.mul(fold,g.linear(speck,.54,.24)))
    marks = g.grain((.14,4.8,6.4),2,.24)
    wipe = g.mul(g.cut(marks,.666,9),g.cut(warp,.557,7))
    oxide = g.linear(g.add(oxide,g.mul(freckle,.31)),1,-.03,True)
    if feature in ('knurl','fitting'):
        # A fingertip burnishes the crests. Residue lodges in the flutes
        # below r9.62 and is strongest directly in the r9.48 relief.
        floor = 9.48 if feature=='knurl' else 12.23
        pocket = g.linear(r,-3.6,1+3.6*floor,True)
        oxide = g.linear(g.add(oxide,g.mul(pocket,.68)),1,0,True)
        touch = g.linear(r,3.8,-3.8*(floor+.145),True)
    if feature in ('stop','holder','screw','hem'):
        # Dirt beds in the protected seam. The position is geometric and
        # independent of the light, normals, camera and tessellation.
        if feature == 'stop':
            x = g.math('ABSOLUTE',g.dot(g.object,(1,0,0)))
            y = g.dot(g.object,(0,1,0))
            to_bolt = g.node('CombineXYZ',g.add(x,-6.926),g.add(y,-13.305),0).outputs[0]
            distance = g.node('VectorMath',to_bolt,operation='LENGTH').outputs['Value']
            trace = g.mul(_distance(g,distance,1.76,.59),g.linear(g.noise(.51,2),1.39,.06,True))
            seam = g.math('MAXIMUM',trace,_distance(g,r,11.1,.7))
        elif feature == 'holder':
            seam = g.math('MAXIMUM',_distance(g,h,35.48,1.14),
                          g.math('MAXIMUM',_distance(g,h,39.16,.85),_distance(g,h,59.94,1.02)))
        elif feature == 'hem':
            seam = _distance(g,h,-5.43,.95)
        else:
            seam = _distance(g,r,4.22,.55)
            # A fine, interrupted tool witness beside the slot cheek.
            across = g.math('ABSOLUTE',g.dot(g.object,(-.63654,.77125,0)))
            flank = g.mul(_distance(g,across,.53,.13),_distance(g,r,1.52,1.53))
            wipe = g.add(wipe,g.mul(flank,g.linear(speck,1.32,-.25,True)))
        broken = g.linear(g.add(speck,g.mul(warp,.54)),1.54,-.54,True)
        oxide = g.linear(g.add(oxide,g.mul(seam,broken)),1,0,True)
    clean = g.linear(g.add(touch,g.mul(wipe,.58)),1,0,True)
    oxide = g.mul(oxide,g.linear(clean,-.73,1))
    oxide.node.label = 'Final oxide'
    if steel:
        hues = (.48,.53,.58,1),(.72,.76,.79,1),(.093,.099,.108,1)
    elif feature=='stop':
        hues = (.685,.39,.118,1),(.851,.53,.24,1),(.176,.066,.028,1)
    elif polish:
        hues = (.804,.585,.249,1),(.926,.735,.406,1),(.247,.105,.034,1)
    else:
        hues = (.695,.408,.144,1),(.894,.642,.291,1),(.232,.085,.025,1)
    base = g.mix(g.linear(g.add(slow,clean),.72,-.155,True),*hues[:2])
    metal = g.mix(oxide,base,hues[2])
    ground = .143 if polish else .198 if steel else .202 if bell else .176
    if feature=='gilt':
        ground = .209
    rough = g.add(g.linear(ring,.109,ground),g.linear(brush,.075,-.036))
    rough = g.add(rough,g.add(g.mul(oxide,.244),g.mul(clean,-.059)))
    rough = g.linear(rough,1,0,True)
    if worked:
        from .glaze import polishing
        rough,lap,track = polishing(g,h,r,warp,rough)
    coat = g.linear(g.add(oxide,clean),-.37,.48 if bell else .03 if steel else .246,True)
    g.finish(metal,rough,g.linear(oxide,-.83,1),coat)
    lacquer = g.linear(warp,.125,.157 if bell else .10)
    if worked:
        lacquer = g.add(lacquer,g.linear(track,.137,-.075))
    g.put('Coat Roughness',lacquer)
    g.put('Coat IOR',1.49)
    g.put('Coat Tint',(.995,.981,.936,1))
    # Separate large, shallow hand-forming variation in the lacquer from the
    # grooves in the metal. Noise wavelengths and bump distances are mm.
    fine = g.add(g.mul(ring,.84),g.mul(brush,.28))
    cuts = g.add(g.add(fine,g.mul(wipe,-.65)),g.mul(freckle,-.49))
    g.relief(cuts,.036 if bell else .021,.48)
    outer = g.node('Bump',.33,.038 if bell else .019)
    lacquer_height = g.add(warp,g.mul(speck,.065))
    if worked:
        lacquer_height = g.add(lacquer_height,g.mul(lap,.67))
    g.wire(outer.inputs['Height'],lacquer_height)
    g.put('Coat Normal',outer.outputs[0])
    _brush(g,g.linear(oxide,-.38,.67 if bell else .49 if steel else .43 if polish else .54,True),
           0 if shaft else .25)
    return g.material


def _enamel(label,rgb):
    g = Finish(label)
    swirl = g.grain((6.4,6.4,3.7),2.8,.14)
    peel = g.noise(.48,2.4)
    field = g.mix(swirl,(*(v*.61 for v in rgb),1),(*(v*1.35 for v in rgb),1))
    g.relief(g.add(peel,g.mul(swirl,.35)),.012,.42)
    g.finish(field,g.linear(swirl,.136,.181),0,.75)
    g.put('Coat Roughness',g.linear(peel,.115,.119))
    g.put('Coat IOR',1.51)
    return g.material


def fired_band(kind):
    """Blue glass at the rim or behind the sleeve, in part-local mm.

    The coat supplies the waviness. Pigment stays continuous between the
    lips. Polish and deposit depend on distance to the actual edge lands.
    """
    seams = {'shade':(-4.81,1.61), 'socket':(44,45.72,50.55,53)}[kind]
    g = Finish('Kiln blue · '+kind)
    h = g.dot(g.object,(0,0,1))
    def edge(width):
        x = _distance(g,h,seams[0],width)
        for z in seams[1:]:
            x = g.math('MAXIMUM',x,_distance(g,h,z,width))
        return x
    field = g.grain((6.4,6.4,3.7),2.8,.14)
    pigment = g.mix(field,(.0049,.0171,.0439,1),(.0108,.0378,.0972,1))
    fleck = g.noise(.151,1.8)
    wave = g.noise(.47,1.5,distortion=.11)
    peel = g.noise(.232,1.4)
    wipe = g.grain((1.9,1.9,.45),2.1,.18)
    rim = edge(.15)
    polish = g.mul(g.cut(wipe,.55,6),edge(.26))
    specks = g.linear(g.add(fleck,g.mul(wave,.59)),1.92,-.94,True)
    bed = g.mul(edge(.30),g.mul(specks,g.linear(polish,-.86,1)))
    base = g.mix(g.mul(bed,.82),pigment,(.012,.006,.003,1))
    micro = g.add(g.mul(peel,.46),g.mul(wave,.71))
    meniscus = g.mul(g.mul(rim,rim),-.76)
    g.relief(g.add(g.mul(micro,.52),meniscus),.036,.63)
    g.finish(base,g.linear(field,.136,.181),0,g.linear(bed,-.58,.79))
    coat = g.add(g.linear(peel,.138,.091),g.mul(bed,.209))
    g.put('Coat Roughness',g.linear(g.add(coat,g.mul(polish,-.072)),1,0,True))
    g.put('Coat IOR',1.51)
    return g.material


def _bent():
    # The drawn tube's axis bends. A radial-Z tangent would follow the
    # wrong axis at its crook. Reflect from a worn, isotropic film instead.
    g = Finish('Bent tube · polished by handling')
    skin = g.noise(5.2,3.1,distortion=.28)
    grain = g.noise(.35,2)
    spots = g.cut(g.add(skin,g.mul(grain,.21)),.694,5.3)
    g.relief(g.add(skin,g.mul(grain,.16)),.027,.37)
    g.finish(g.mix(spots,(.783,.511,.224,1),(.276,.106,.032,1)),
             g.add(g.linear(grain,.103,.155),g.mul(spots,.21)),
             g.linear(spots,-.44,1),.29)
    g.put('Coat Roughness',.21)
    return g.material


def _scale():
    # Satin pigment under the pointer. The two outer edges are protected,
    # with a slightly buffed track in the middle of the scale.
    g = Finish('Clutch · satin blue scale')
    r = g.node('VectorMath',g.vector('MULTIPLY',g.object,(1,1,0)),
               operation='LENGTH').outputs['Value']
    path = _distance(g,r,14.4,2.4)
    grain = g.noise(.38,2.2)
    swarf = g.noise(.22,2,g.node('CombineXYZ',r,g.mul(g.dot(g.object,(1,.6,0)),.047),0).outputs[0])
    mask = g.add(g.mul(swarf,.36),g.mul(grain,.21))
    g.relief(mask,.023,.47)
    g.finish(g.mix(g.add(mask,g.mul(path,.42)),(.003,.008,.015,1),(.009,.026,.057,1)),
             g.add(g.linear(swarf,.19,.345),g.mul(path,-.064)),0,.105)
    g.put('Specular IOR Level',.26)
    g.put('Coat Roughness',.36)
    return g.material


def turned_stock(m,finish,trial=None):
    from .study import _hardware
    # Keep the identical ruby, drag and blueing recipes of the two controls.
    mats = _hardware(m)
    mats.update(sheet=_turned('Rolled brass'), brass=_turned('Turned brass'),
                bright=_turned('Lapped edges',polish=True),
                steel=_turned('Slotted steel',steel=True), tube=_bent(),
                stem=_turned('Drawn upright',shaft=True), dial=_scale(),
                knurl=_turned('Clutch · finger polish',feature='knurl'),
                fitting=_turned('Holder · finger polish',feature='fitting'),
                stop=_turned('Cheeks · protected edges',feature='stop'),
                holder=_turned('Holder · mating shoulders',feature='holder',polish=True),
                screw=_turned('Clutch · turned steel',feature='screw',steel=True),
                gilt=_turned('Chased gilt',feature='gilt',polish=True),
                hem=_turned('Bell · return',feature='hem',polish=True),
                ink=_enamel('Kiln blue',(.008,.028,.072)),
                jade=_enamel('Kiln green',(.005,.072,.054)),
                diffuser=reflector(m['bulb'],True),lining=reflector(m['lining']),
                socket_band=fired_band('socket'))
    if trial:
        from .glaze import revise
        revise(mats,trial,finish)
    if 'shade_band' not in mats:
        mats['shade_band']=fired_band('shade')
    # Keep the room material directly on the crown near the socket.
    mats['return'] = m['lining']
    if 'shade' not in mats:
        mats['shade'] = _turned('Bell · radial brush',bell=True) if finish=='brass' else mats[finish]
    return mats
