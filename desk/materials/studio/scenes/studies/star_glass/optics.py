"""Path-traced crown glass, reverse pigment and the two illuminated fiducials."""
from library.trial.window import Finish
from scenes.trial.workshop import emittance

# Crown index at the helium d line. The selectively absorbing blue colour is
# a design choice. Units here are mm, including the absorption path length.
INDEX = 1.51680
TINT = (.12,.685,.948,1)
DENSITY = .048


def _medium(g):
    volume = g.node('VolumeAbsorption',TINT,DENSITY)
    g.wire(g.out.inputs['Volume'],volume.outputs[0])


def dielectric(s, coated=True):
    # The complete wall is a dielectric, including the old silver bevel.
    # Each material on the same closed boundary sees the same medium.
    for slot,low,spread in [('cover',.014,.016), ('girdle',.022,.028), ('bevel',.054,.05)]:
        g = Finish('SG · crown '+slot)
        haze = g.grain((5.2,6,9),3.2,.22)
        shader = g.node('BsdfGlass',(1,1,1,1),g.linear(haze,spread,low),INDEX)
        shader.distribution = 'MULTI_GGX'
        if coated and slot=='cover':
            # Quarter-wave at 550 nm for a porous silica film in air. Cycles
            # takes thickness in nm, independently of Blender scene units.
            shader.inputs['Thin Film IOR'].default_value = 1.23
            shader.inputs['Thin Film Thickness'].default_value = 550/(4*1.23)
        g.wire(g.out.inputs['Surface'],shader.outputs[0])
        _medium(g)
        s[slot] = g.material
    # The last sector carries the same reverse paint as in the early trials.
    # No light enters the opaque painted cap from the interior.
    back = s['firmament'].node_tree
    absorb = back.nodes.new('ShaderNodeVolumeAbsorption')
    absorb.inputs['Color'].default_value = TINT
    absorb.inputs['Density'].default_value = DENSITY
    back.links.new(absorb.outputs[0],back.nodes['Material Output'].inputs['Volume'])


def cabochon():
    """Backed almandine colour study. The metal cup is actual geometry."""
    g = Finish('SG · claret stone')
    cloud = g.grain((1.21,.56,.87),3.7,.51)
    silk = g.grain((.55,.026,.097),1.9)
    tint = g.mix(g.linear(cloud,2.4,-.78,True), (.66,.002,.023,1),(.98,.039,.18,1))
    glass = g.node('BsdfGlass',(1,1,1,1),g.linear(silk,.046,.023),1.76)
    glass.distribution = 'MULTI_GGX'
    # A scattered component for the fine, diffuse inclusions under the polish.
    returned = g.node('BsdfDiffuse',tint,.29).outputs[0]
    fraction = g.linear(g.add(cloud,g.mul(silk,.27)),.144,.027)
    g.wire(g.out.inputs['Surface'],g.node('MixShader',fraction,glass.outputs[0],returned).outputs[0])
    absorption = g.node('VolumeAbsorption',(.83,.036,.13,1),.612)
    g.wire(g.out.inputs['Volume'],absorption.outputs[0])
    return g.material


def _opal(label, fire, rim, detail):
    # An apparent profile for an internally lit opal bead. The central chord
    # is bright and long. At the limb the rough exterior returns room light.
    g = Finish('SG · '+label)
    if detail:
        color = g.grain((1.05,.64,.96),3.2,.35)
        fleck = g.grain((.093,.082,.08),2.7,.26)
        cloud = g.linear(g.add(color,g.mul(fleck,.24)),2.9,-1.28,True)
        g.finish(g.mix(cloud,(*rim,1),(*fire,1)),.218,0,.36)
        g.put('Coat Roughness',.055)
    else:
        g.finish((*rim,1),.23,0,.24)
        g.put('Coat Roughness',.086)
    cosine = g.math('ABSOLUTE',g.dot(g.geo['Incoming'],g.geo['Normal']))
    limb = g.math('POWER',cosine,3.8)
    core = g.math('POWER',cosine,26)
    g.put('Emission Color',g.mix(limb,(*fire,1),(.98,.94,.79,1)))
    intensity = g.add(g.linear(limb,2.4,.052),g.mul(core,10))
    if detail:
        intensity = g.mul(intensity,g.linear(cloud,.32,.94))
    g.put('Emission Strength',intensity)
    return g.material


def stars(s,detail=False):
    s['primary'] = _opal('cold opal',(.32,.68,1),(.052,.126,.245),detail)
    s['secondary'] = _opal('warm opal',(1,.64,.22),(.26,.087,.019),detail)
    if detail:
        m = Finish('SG · tiny pearl')
        m.finish((.177,.43,.85,1),.18,.19,.3)
        m.put('Emission Color',(.52,.67,1,1))
        m.put('Emission Strength',m.math('ABSOLUTE',m.dot(m.geo['Normal'],m.geo['Incoming'])))
        s['pearl'] = m.material
    s['star'] = emittance('SG · etched sight',(.77,.85,1),1.6)
    s['dust'] = emittance('SG · sidereal track',(.49,.65,1),1.35)
    s['electrum'] = emittance('SG · gilt pinholes',(1,.62,.19),1.38)
    s['starlight'] = emittance('SG · stippled sky',(.51,.81,1),.67)
    s['trace'] = emittance('SG · engraved route',(.94,.59,.22),.55)
    s['silk'] = emittance('SG · coordinates',(.24,.43,.65),.15)
    g = Finish('SG · lapis backing')
    scale = g.grain((30,18,23),4.4,.38)
    powder = g.grain((8,5,11),3.2,.38)
    vein = g.linear(g.add(scale,g.mul(powder,.36)),3,-1.62,True)
    base = g.mix(vein,(.003,.008,.024,1),(.017,.074,.144,1))
    g.finish(base,.42,.13,.06)
    g.put('Emission Color',base)
    g.put('Emission Strength',.41)
    _medium(g)
    s['firmament'] = g.material


def collet(p, pos, number):
    """Four short fingers in two opposing pairs, over a turned star seat."""
    from .parts import Parts
    from .celestial import SIDE, POLE
    from scenes.trial.workshop import UP
    from .machined import turned
    mount = Parts(p.m,p.root,p.group,pos)
    # The bead is held at the equator. The first step follows the surface near
    # the 5.95 mm radius. The bright centre remains completely clear.
    section = [(7.33,-1.42),(7.7,-1.16),(7.7,-.85),(7.36,-.67),(7.36,.1),
               (7.68,.22),(7.68,.49),(7.44,.68),(7.03,.68),(6.81,.41),
               (6.42,.41),(6.26,.78),(6.04,.78),(5.92,.52),(5.92,-.52),
               (5.76,-1.25),(5.98,-1.42)]
    for j in range(4):
        obj = mount.arc('reticle%d.%d'%(number,j),SIDE,UP,j*90+2.6,(j+1)*90-2.6,
                        section,'gold',pitch=1.5)
        turned(obj,pos,POLE)
    # Former rays are now actual clips. The narrow point on each outside edge
    # indicates the sight direction and the inner edge laps onto the bead.
    for j,axis in enumerate([UP,SIDE]):
        verts, faces = [],[]
        for sign in (-1,1):
            u = axis * sign
            v = POLE.cross(u)
            outline = [(5.66,-.28),(5.95,-.49),(7.35,-.65),(7.86,-.42),
                       ((10.8 if j else 9.86),0),(7.86,.42),(7.35,.65),(5.95,.49),(5.66,.28)]
            k,n = len(verts),len(outline)
            for h in (.06,1.58):
                verts.extend(pos+u*x+v*y+POLE*h for x,y in outline)
            for i in range(n):
                b = k+(i+1)%n
                faces.append((k+i,b,b+n,k+n+i))
            faces += [tuple(reversed(range(k,k+n))),tuple(range(k+n,k+2*n))]
        clip = mount.solid('ray%d.%d'%(number,j),verts,faces,'star',.085)
        clip.data.materials[0] = p.m['satin']
