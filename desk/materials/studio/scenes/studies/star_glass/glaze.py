"""One blue enamel over cut silver and three turned finishes local to the dial."""
from math import tau
from library.trial.window import Finish
from .machined import _lay, STOCK
from .study import AXIS, CENTER, EAST, ZERO


def _axial(g):
    delta = g.vector('SUBTRACT',g.object,tuple(CENTER))
    z = g.dot(delta,tuple(AXIS))
    x = g.dot(delta,tuple(ZERO))
    y = g.dot(delta,tuple(EAST))
    return z,x,y


def _arc(g,z,x,y,length,width,detail=2):
    # Project onto the equator. No texture seam, including on the rotating rule.
    uvw = g.node('CombineXYZ',g.mul(x,1/length),g.mul(y,1/length),g.mul(z,1/width)).outputs[0]
    return g.noise(1,detail,uvw)


def blue():
    g = Finish('SG · cobalt over turned silver')
    z,x,y = _axial(g)
    distance = g.math('MINIMUM',g.add(z,8),g.linear(z,-1,7.65))
    wave = g.noise(.92,2.1,distortion=.12)
    root = _arc(g,z,x,y,3.8,.18)
    # The turning survives under the polish. Give it a wider, softer reflection
    # than the glaze. No dye, abrasion or tool pattern in the pale graduations.
    _lay(g,.59,True)
    chatter = g.linear(_arc(g,z,x,y,1.8,.56),1.82,-.91)
    path = g.math('COSINE',g.add(g.mul(z,tau/.146),chatter))
    tooth = g.add(g.mul(path,.42),g.linear(root,1.75,-.875))
    g.relief(g.add(tooth,g.mul(wave,.59)),.0031,.57)
    base_rough = g.add(g.linear(tooth,.044,.391),g.linear(wave,.088,-.044))
    # Greater optical depth by the perimeter of the silver blank. Attenuation
    # is approximate, using the Principled coat's angle-dependent tint.
    dome = g.math('SINE',g.mul(g.linear(z,1/15.65,8/15.65,True),tau/2))
    thickness = g.linear(g.add(g.mul(dome,.92),g.mul(wave,.16)),1.12,-.12,True)
    tint = g.mix(thickness,(.014,.028,.083,1),(.043,.115,.319,1))
    g.put('Coat Tint',tint)
    g.put('Coat IOR',1.51)
    # Only an occasional trace of an arc wiped along the two arrises. These
    # predominantly affect the dielectric polish, independent of the substrate.
    border = g.linear(g.add(distance,g.mul(wave,.4)),-.98,1.38,True)
    wipe = _arc(g,z,x,y,2.98,.095,1.6)
    mark = g.mul(border,g.linear(wipe,8.5,-5.43,True))
    pin = g.linear(g.noise(.182,1.2),15,-10.9,True)
    peel = g.noise(.382,2.1)
    finish = g.add(g.linear(peel,.153,.104),g.add(g.mul(border,-.036),g.mul(mark,.158)))
    g.put('Coat Roughness',g.add(finish,g.mul(pin,.186)))
    # Smooth glass above the cut silver. Shared waviness with its own small
    # pits, without the buried metal's circumferential normal.
    flow = g.add(g.mul(wave,.75),g.mul(peel,.22))
    relief = g.add(flow,g.add(g.mul(mark,-.37),g.mul(pin,-.83)))
    bump = g.node('Bump',.72,.013)
    g.wire(bump.inputs['Height'],relief)
    g.put('Coat Normal',bump.outputs[0])
    g.finish((.89,.927,.94,1),base_rough,1.,1.)
    return g.material


def cut(slot, finer=False):
    """Machine the broad bronze cove, polished wires and screw lands separately."""
    g = Finish('SG · reading lip '+slot)
    base, edge, oxide, rough, anisotropy, _ = STOCK[slot]
    z,x,y = _axial(g)
    lay, relief = _lay(g,anisotropy,True)
    trace = (_arc(g,z,x,y,1.56,.126,2.15) if finer else
             _arc(g,z,x,y,2.98,.172,1.5))
    pass2 = _arc(g,z,x,y,1.27,.086,1.75)
    wave = g.noise(1.63,2.9)
    scratch = g.mul(g.linear(pass2,10.2,-6.79,True),g.linear(wave,6.1,-2.62,True))
    film = g.linear(g.add(trace,g.mul(wave,.39)),3.6,-2.41,True)
    if slot=='bronze':
        # The sheltered floor keeps a little more oxide than the two shoulders.
        hollow = g.linear(g.math('ABSOLUTE',g.add(z,-9.345)),-1.34,1,True)
        rub = g.linear(hollow,-.69,.75)
    else:
        crest = g.linear(g.geo['Pointiness'],7.3,-3.59,True)
        rub = g.linear(crest,.54,.32)
    retained = g.mul(film,g.linear(rub,-.62,.65))
    if finer:
        retained = g.mul(retained,.46)
    clean = g.mix(rub,(*base,1),(*edge,1))
    color = g.mix(retained,clean,(*oxide,1))
    drag = g.add(g.mul(retained,.192),g.mul(scratch,.155))
    amplitude = .101 if finer else .191
    body = g.add(g.mul(lay,.04),g.linear(trace,amplitude,-amplitude*.5))
    slope = g.add(g.add(body,drag),g.linear(rub,-.072,rough+.034))
    cuts = g.add(g.mul(relief,.44),g.add(g.mul(trace,.63),g.mul(scratch,-.71)))
    g.relief(cuts,.0042 if finer else .0078,.62)
    g.finish(color,g.math('MAXIMUM',slope,.119),g.linear(retained,-.45,1.))
    return g.material


def apply(root, settings):
    objects = {o['pieceId']:o for o in root.children_recursive if 'pieceId' in o}
    if settings['scale']=='ink':
        objects['equator.face'].data.materials[0] = blue()
    for slot,keys in [('gold',('equator.wire','equator.top-wire','vernier.foot')),
                      ('bronze',('equator.recess',)), ('satin',('vernier.carriage',))]:
        mat = cut(slot)
        for key in keys:
            objects[key].data.materials[0] = mat


def ivory():
    """A pale, opaque frit over a satin silver ground. Smooth coat above both."""
    g = Finish('SG · ivory over silver')
    z,x,y = _axial(g)
    _lay(g,.51,True)
    depth = g.math('MINIMUM',g.add(z,17.45),g.linear(z,-1,-8.44))
    edge = g.linear(depth,-.92,1.,True)
    wave = g.noise(.81,2.1,distortion=.1)
    ground = _arc(g,z,x,y,1.8,.127,2.24)
    soft = g.add(g.mul(wave,.33),g.mul(ground,.67))
    color = g.mix(g.linear(soft,.74,.13,True),(.78,.60,.39,1),(.932,.817,.67,1))
    # A subpixel mixture of opaque enamel and exposed satin ground. The
    # coverage is an approximation, not the conductivity of vitreous enamel.
    metal = g.add(g.linear(ground,.23,.27),g.mul(edge,.20))
    g.relief(g.add(g.mul(ground,.74),g.mul(wave,.26)),.0038,.55)
    g.put('Coat Roughness',g.linear(wave,.137,.071))
    g.put('Coat IOR',1.51)
    ripple = g.node('Bump',.54,.008)
    g.wire(ripple.inputs['Height'],g.add(g.mul(wave,.72),g.mul(g.noise(.285,2),.28)))
    g.put('Coat Normal',ripple.outputs[0])
    g.finish(color,g.linear(ground,.158,.253),metal,1.)
    return g.material


def highlights(root, settings, complete):
    """Four ground shoulders on each applied lozenge and rounded infill edges."""
    from .study import START
    from .lettering import rise, slope
    from .parts import direction
    from .machined import turned
    objects = {o['pieceId']:o for o in root.children_recursive if 'pieceId' in o}
    gold = cut('gold',finer=True) if complete else objects['equator.wire'].data.materials[0]
    if complete:
        objects['vernier.register'].data.materials[0] = ivory()
    objects['vernier.carriage'].data.materials[0] = cut('satin',finer=True)
    for i in range(0,360,10):
        pin = objects['equator.diamond'+str(i)]
        radial = direction(ZERO,EAST,i+5+START)
        along = AXIS.cross(radial)
        high = (AXIS+radial*float(slope(2.1))).normalized()
        axis = along.cross(high)
        centre = CENTER+radial*(166+float(rise(2.1)))+AXIS*2.1
        shape = [(0,-2.06),(1.05,0),(0,2.06),(-1.05,0)]
        # Keep the old base, overall height and tangent plane. A polished land
        # on each side joins the post to the smaller flat table.
        levels = [(-.19,1.),(.008,1.),(.033,.96),(.084,.73),(.092,.69)]
        vertices = [centre+(a*along+b*high)*scale+h*axis
                    for h,scale in levels for a,b in shape]
        faces = [(3,2,1,0),(16,17,18,19)]
        for row in range(4):
            k = 4*row
            faces += [(k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j) for j in range(4)]
        pin.modifiers.clear()
        pin.data.clear_geometry()
        pin.data.from_pydata(vertices,[],faces)
        pin.data.update()
        pin.data.materials[0] = gold
        turned(pin,CENTER,AXIS)
    if settings['scale']=='ink':
        # The fired fill can roll over at its free edge. A tiny Cycles bevel
        # perturbs this finish only. Wall and floor meshes are left intact.
        material = objects['equator.number40'].data.materials[0].copy()
        material.name = 'SG · lapped ivory'
        tree = material.node_tree
        bs = tree.nodes['Principled BSDF']
        bump = bs.inputs['Normal'].links[0].from_node
        edge = tree.nodes.new('ShaderNodeBevel')
        edge.samples = 4
        edge.inputs['Radius'].default_value = .045
        tree.links.new(edge.outputs['Normal'],bump.inputs['Normal'])
        # A weak, warm meniscus at the margins. Geometry normals stay unchanged.
        geo = tree.nodes.new('ShaderNodeNewGeometry')
        dot = tree.nodes.new('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        tree.links.new(edge.outputs['Normal'],dot.inputs[0])
        tree.links.new(geo.outputs['Normal'],dot.inputs[1])
        edge_tint = tree.nodes.new('ShaderNodeMath')
        edge_tint.operation = 'MULTIPLY_ADD'
        edge_tint.use_clamp = True
        tree.links.new(dot.outputs['Value'],edge_tint.inputs[0])
        edge_tint.inputs[1].default_value = -2.7
        edge_tint.inputs[2].default_value = 2.7
        colour = tree.nodes.new('ShaderNodeMixRGB')
        tree.links.new(edge_tint.outputs[0],colour.inputs[0])
        tree.links.new(bs.inputs['Base Color'].links[0].from_socket,colour.inputs[1])
        colour.inputs[2].default_value = (.58,.332,.139,1.)
        tree.links.new(colour.outputs[0],bs.inputs['Base Color'])
        for i in range(0,360,10):
            objects['equator.number'+str(i)].data.materials[0] = material
