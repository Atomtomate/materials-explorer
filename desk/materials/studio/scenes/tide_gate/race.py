"""Short slipstreams at the weir and two faster threads crossing the fall.

Add after whitewater.build(scene, water, crest=False). Only new water is
added. The lip, four points of impact, existing spray and sea stay in place.
"""
from math import cos, exp, pi, sin, sqrt, tau

import bpy
from mathutils import Vector

from . import cascade as C
from . import spring as S
from . import whitewater as W
from .joinery import Hull
from .water.optics import PURE_A, PURE_B


_NAME = 'Race • '
_RADIUS = .00055
_THROUGH = 'clear_water'
_SCATTER = 'bubble_interception'
# Start and end are the coordinates across the existing spring and the
# normalised flight times. These very short runs tuck back into the sheet.
_LIP = (
    (-.899,.115,-.827,.224,.036,.012),
    (-.814,.157,-.698,.356,.049,.016),
    (-.362,.101,-.226,.215,.038,.014),
    (-.047,.139, .144,.319,.075,.019),
    ( .476,.096, .604,.247,.057,.015),
    ( .697,.164, .792,.281,.029,.010),
)
# Local point of release, receiving channel, transverse offset from the
# centre of that tuft, vertical launch speed and two section radii.
_JETS = (
    (-.723,.129,2,-.028,-.021,.096,.033),
    (-.197,.228,3,-.034, .423,.049,.019),
)


def _water(entrained):
    """Clear dielectric with a separate loss of direct light to bubbles."""
    mat = bpy.data.materials.new(_NAME+'Water crossing the weir')
    mat.diffuse_color = (.408,.70,.945,1.)
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    tree.nodes.remove(tree.nodes['Principled BSDF'])
    out = tree.nodes['Material Output']
    out.location = (570,40)
    water = add('ShaderNodeBsdfGlass')
    water.location = (-130,35)
    water.inputs['IOR'].default_value = 1.333
    water.inputs['Roughness'].default_value = .051
    loss = add('ShaderNodeAttribute')
    loss.location = (-450,82)
    loss.attribute_name = _THROUGH
    link(loss.outputs['Vector'],water.inputs['Color'])
    if not entrained:
        link(water.outputs[0],out.inputs[0])
        return mat

    # Split the intercepted light into diffuse and transmitted scatter.
    # The remainder continues to use the true refracting boundary.
    foam = add('ShaderNodeBsdfDiffuse')
    foam.location = (-440,-260)
    foam.inputs['Color'].default_value = (.906,.956,.97,1.)
    back = add('ShaderNodeBsdfTranslucent')
    back.location = (-440,-472)
    back.inputs['Color'].default_value = (.822,.953,.994,1.)
    scatter = add('ShaderNodeMixShader')
    scatter.location = (-81,-341)
    scatter.inputs[0].default_value = .352
    link(foam.outputs[0],scatter.inputs[1])
    link(back.outputs[0],scatter.inputs[2])
    mask = add('ShaderNodeAttribute')
    mask.location = (-117,319)
    mask.attribute_name = _SCATTER
    wet = add('ShaderNodeMixShader')
    wet.location = (277,49)
    link(mask.outputs['Fac'],wet.inputs[0])
    link(water.outputs[0],wet.inputs[1])
    link(scatter.outputs[0],wet.inputs[2])
    link(wet.outputs[0],out.inputs[0])
    return mat


def _loss(thickness, fraction):
    """Direct colour and bubble interception per boundary of a thin section."""
    direct = tuple(exp(-.5*(a+b)*thickness) for a,b in zip(PURE_A,PURE_B))
    intercept = 1.-exp(-.5*thickness*3*fraction/(4*_RADIUS))
    return direct,intercept


def _section(h, direct, cover, noise, axis, steps, width, depth, seed, short):
    rings = []
    for i in range(steps+1):
        q = i/steps
        p,v = axis(q)
        side = Vector((-v.y,v.x,0)).normalized()
        up = v.cross(side).normalized()
        grain = noise(10*q,seed)
        pinch = noise(25*q+seed,seed+7.)
        # The local throat and trailing end lie inside the existing liquid.
        edge = (.19+.81*S._smooth(q/.126))*(.15+.85*S._smooth((1.-q)/.144))
        wr = width*edge*(1.+.179*grain+.134*pinch)
        dr = depth*edge*(1.+.213*grain-.138*pinch)
        if not short:
            # At roughly constant cross-sectional shape the section area
            # scales with reciprocal speed. The thin dimension narrows faster.
            ratio = axis(0.)[1].length/v.length
            wr *= ratio**.31
            dr *= ratio**.69
        section = []
        for j in range(12):
            a = tau*j/12.
            x,y = cos(a),sin(a)
            wobble = noise(seed+3.06*x,6.32*q)
            offset = up*(dr*(y+.17*wobble+.097*sin(a*3+9*q+seed)))
            section.append(p+side*(wr*x)+offset)
            # Pockets share the same disturbances as the section and turn
            # around its edges. No view vector or light direction is used.
            streak = .64*noise(seed+1.94*x,4.14*q)+.36*noise(4.5*x,13.4*q+seed)
            pocket = S._smooth((streak+.14*grain+.08*pinch+.106)/.642)
            fraction = (.0018+.063*pocket) if short else (.00089+.029*pocket)
            loss,air = _loss(2*dr*max(.17,abs(y)),fraction)
            direct.extend(loss)
            cover.append(air)
        rings.append(section)
    h.stack('water',rings)


def _finish(h, direct, cover):
    obj = h.finish()
    attrs = obj.data.attributes
    transmission = attrs.new(_THROUGH,'FLOAT_VECTOR','POINT')
    transmission.data.foreach_set('vector',direct)
    weight = attrs.new(_SCATTER,'FLOAT','POINT')
    weight.data.foreach_set('value',cover)
    obj.data.update()
    return obj


def _slips(group,mat,noise):
    h = Hull(group,{'water':mat},_NAME+'Slipping lip')
    direct,cover = [],[]
    for k,(u0,t0,u1,t1,width,depth) in enumerate(_LIP):
        def axis(q):
            t = t0+(t1-t0)*q
            u = u0+(u1-u0)*q+.014*sin(pi*q)*sin(6*q+k)
            p,n,_,_ = S._sample(noise,u,t)
            lift = -.008+(.029+.007*sin(8*q+k))*sin(pi*q)**.84
            tangent = Vector((C.DRIFT+.5*C.WIDTH*(u1-u0)/(t1-t0),
                              -C.THROW,-2*C.HEIGHT*t))
            return p+lift*n,tangent

        _section(h,direct,cover,noise,axis,15,width,depth,3.54*k+.15,True)
    return _finish(h,direct,cover)


def _trajectory(noise, level, spec):
    u,t,channel,offset,vz,_,_ = spec
    p,n,_,_ = S._sample(noise,u,t)
    start = p-.013*n
    x,y,_ = S._sample(noise,W._channels()[channel],1.)[0]
    # The leading edge enters the near face of the contact tuft and stops
    # inside it. The original film continues into the receiving wave below.
    x += offset
    y -= .115
    target = Vector((x,y,level(x,y)+.059))
    duration = (vz+sqrt(vz*vz+2*C.G*(start.z-target.z)))/C.G
    velocity = (target-start)/duration
    velocity.z = vz
    return start, velocity, duration


def _races(group,mat,noise,level):
    h = Hull(group,{'water':mat},_NAME+'Crossing water')
    direct,cover,paths = [],[],[]
    for k,spec in enumerate(_JETS):
        p,v,duration = _trajectory(noise,level,spec)
        def axis(q):
            dt = q*duration
            return S._flight(p,v,dt),v+S._DOWN*dt

        _section(h,direct,cover,noise,axis,93,*spec[-2:],13.19+k*6.43,False)
        paths.append({'start_m':list(p),'speed_m_s':list(v),'time_s':duration,
                      'tip_m':list(axis(1.)[0]),'cluster':spec[2]+1})
    return _finish(h,direct,cover),paths


def build(scene, water, *, carry=True, entrained=True):
    """Optional addition. carry=False keeps the short runs alone."""
    if S._TITLE+'Free sheet' not in scene.objects or 'T0 · Whitewater • Froth' not in scene.objects:
        raise ValueError('Run the spring and impact treatment before race.build')
    if 'T0 · Whitewater • Overfall' in scene.objects:
        raise ValueError('Use whitewater.build(scene, water, crest=False) before race.build')
    name = _NAME+'Cross currents'
    if name in scene.collection.children:
        raise ValueError('Add the crossing water once in a clean view')
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    noise = S._noise()
    mat = _water(entrained)
    objects = [_slips(group,mat,noise)]
    paths = []
    if carry:
        level,_ = S._waterline(scene,water)
        crossing,paths = _races(group,mat,noise,level)
        objects.append(crossing)
    return {'collection':group.name, 'lights':0, 'carry':carry,'entrained':entrained,
            'objects':[ob.name for ob in objects], 'paths':paths, 'slips':len(_LIP),
            'faces':sum(len(obj.data.polygons) for obj in objects)}

