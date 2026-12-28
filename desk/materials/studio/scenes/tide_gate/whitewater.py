"""An optional crest and impact treatment over the Tide Gate spring.

Call build(scene, water) immediately after spring.replace. Removing this
one collection restores the original. All coordinates and lengths are metres.
"""
from math import sin, cos, pi, tau, exp, sqrt
from random import Random

import bpy
from mathutils import Vector

from . import cascade as C
from . import spring as S
from .joinery import Hull

_TITLE = 'Whitewater • '
_COVER = 'bubble_cover'


def _material(crest):
    """Wet Fresnel interface at the crest, porous spray at the plunge.

    At the foot each of two faces intercepts part of a ray bundle. Resolved
    droplets and the unaltered falling sheet can be seen through the holes.
    """
    label = 'Rolled lip' if crest else 'Ejected water'
    m = bpy.data.materials.new(_TITLE+label)
    m.diffuse_color = (.76,.902,1.,1.)
    tree = m.node_tree
    new, link = tree.nodes.new, tree.links.new
    foam = tree.nodes['Principled BSDF']
    foam.location = (-250,110)
    foam.inputs['Base Color'].default_value = (.962,.984,1.,1.)
    foam.inputs['Transmission Weight'].default_value = .044
    foam.inputs['Roughness'].default_value = .232
    foam.inputs['IOR'].default_value = 1.333
    through = new('ShaderNodeBsdfTranslucent')
    through.location = (-250,380)
    through.inputs['Color'].default_value = (.854,.937,1.,1.)
    bubbles = new('ShaderNodeMixShader')
    bubbles.location = (42,267)
    bubbles.inputs[0].default_value = .235 if crest else .293
    link(foam.outputs[0],bubbles.inputs[1])
    link(through.outputs[0],bubbles.inputs[2])
    if crest:
        wet = new('ShaderNodeBsdfPrincipled')
        wet.inputs['IOR'].default_value = 1.333
        wet.inputs['Roughness'].default_value = .054
        wet.inputs['Base Color'].default_value = (.651,.868,.975,1.)
        wet.inputs['Transmission Weight'].default_value = .821
        wet.location = (60,-220)
        coord = new('ShaderNodeNewGeometry')
        coord.location = (-1000,120)
        grain = new('ShaderNodeTexNoise')
        grain.location = (-790,125)
        grain.inputs['Scale'].default_value = 18.
        grain.inputs['Detail'].default_value = 2.
        link(coord.outputs['Position'],grain.inputs['Vector'])
        bump = new('ShaderNodeBump')
        bump.location = (-510,60)
        bump.inputs['Strength'].default_value = .32
        bump.inputs['Distance'].default_value = .01
        link(grain.outputs['Fac'],bump.inputs['Height'])
        link(bump.outputs['Normal'],wet.inputs['Normal'])
        link(bump.outputs['Normal'],foam.inputs['Normal'])
    else:
        wet = new('ShaderNodeBsdfTransparent')
        wet.location = (63,-100)
    mask = new('ShaderNodeAttribute')
    mask.location = (42,565)
    mask.attribute_name = _COVER
    layer = new('ShaderNodeMixShader')
    layer.location = (391,214)
    link(mask.outputs['Fac'],layer.inputs[0])
    link(wet.outputs[0],layer.inputs[1])
    link(bubbles.outputs[0],layer.inputs[2])
    out = tree.nodes['Material Output']
    out.location = (630,212)
    link(layer.outputs[0],out.inputs[0])
    return m


def _coated(hull, coverage):
    obj = hull.finish()
    field = obj.data.attributes.new(_COVER,'FLOAT','POINT')
    field.data.foreach_set('value',coverage)
    obj.data.update()
    return obj


def _crest(group,noise):
    """A low convex bulge merging into the two faces of the existing roll."""
    h = Hull(group,{'roll':_material(True)},_TITLE+'Overfall')
    nx, nt = 57, 14
    front, back, cover = [], [], []
    for j in range(nt+1):
        q = j/nt
        for i in range(nx+1):
            u = .975*(2*i/nx-1)
            end = .296+.057*sin(6.7*u+.14)+.041*noise(4*u,13.)
            start = -.094+.03*noise(5.1*u,17.)
            t = start+(end-start)*q
            p,n,_,air = S._sample(noise,u,t)
            # The root and trailing edge both sink into the upstream sheet.
            # Unequal roll radii break the bright crest into low scallops.
            open_side = S._smooth((.978-abs(u))/.105)
            bell = sin(pi*q)**.91*open_side
            fold = noise(3.43*u+.29*q,1.37*q-6)
            curls = noise(9.23*u+1.31*q,2.4*q+12.)
            height = .127 + .044*fold + .017*curls
            front.append(p+n*(bell*height-.016))
            back.append(p-.043*n)
            # Pockets of entrained air ride in the curl. A broad clear
            # meniscus remains among them, with a wetter trailing edge.
            foam = .23+.49*bell+.38*fold+.21*curls+.225*air
            cover.append(.032+.893*S._smooth(foam)*open_side*(1-.67*q*q))
    stride, count = nx+1, len(front)
    faces = []
    for j in range(nt):
        for i in range(nx):
            a = j*stride+i
            faces.append((a,a+stride,a+stride+1,a+1))
    faces += [tuple(v+count for v in reversed(face)) for face in faces]
    rim = ([j*stride for j in range(nt)] + [nt*stride+i for i in range(nx)]
           + [j*stride+nx for j in range(nt,0,-1)] + list(range(nx,0,-1)))
    for i,b in enumerate(rim):
        a = rim[i-1]
        faces.append((b,a,a+count,b+count))
    h.mesh('roll',front+back,faces,True)
    return _coated(h,cover+[.35*a for a in cover])


def _channels():
    """Find the ends of the actual split sheet close to the impact zone."""
    spans = []
    run = []
    for j in range(321):
        u = j/160.-1.
        if S._distance(u,.986)>.005:
            run.append(u)
        elif run:
            spans.append((run[0]+run[-1])/2)
            run = []
    if len(spans)!=4:
        raise ValueError('The four receiving channels of this spring have changed')
    return spans


def _burst(hull, cover, noise, curl, path, width, opacity, count):
    """Uneven closed water clusters. Each section has a roughly lobed rim."""
    rings = []
    for j in range(count+1):
        q = j/count
        p = path(q)
        ring = []
        # A scalloped end receding into small isolated beads.
        fade = S._smooth((1.-q)/.43)
        wave = noise(curl, 7*q+.311)
        mean = width*(.36+.84*sin(pi*(.19+.81*q))**.61)*(.754+.334*wave)
        mean *= .16+.84*S._smooth((1.-q)/.21)
        for k in range(10):
            a = k*tau/10.
            variation = noise(2*cos(a)+curl,2*sin(a)+5*q)
            r = mean*(1+.188*sin(3*a+curl+q*7.)+.22*variation)
            x = p.x+r*cos(a)
            y = p.y+.79*r*sin(a)
            ring.append((x,y,p.z))
            # The full traversed envelope has effective interception depth
            # tau. Treat each of its two boundaries as half the column.
            depth = opacity*(.079+.921*fade)*(.96+.46*variation+.24*wave)
            cover.append(1.-exp(-.5*depth))
        rings.append(ring)
    hull.stack('air',rings)


def _impact(group,noise,level):
    """Air drawn into the feet of the four streams and spray across the gaps."""
    foam = Hull(group,{'air':_material(False)},_TITLE+'Froth')
    spatter = Hull(group,{'drops':C._finish('Whitewater • Clumps',(.945,.987,1.),.19,
                                          transmission=.071,scatter=.247)},_TITLE+'Beads')
    rand = Random(15877).uniform
    cover = []
    contacts = []
    # Each tuft starts at the receiver and tapers into the torn sheet.
    for i, (u,height,w) in enumerate(zip(_channels(),(1.09,.901,.69,.542),(.204,.263,.173,.153))):
        x,y,_ = S._sample(noise,u,1.)[0]
        foot = Vector((x,y,level(x,y)))
        contacts.append(foot)

        def wrap(q):
            t = sqrt(1.-q*height/C.HEIGHT)
            p = S._sample(noise,u,t)[0]
            p.y -= .044+.064*sin(pi*q)
            p.z = foot.z+.021+q*height
            return p

        _burst(foam,cover,noise,1.41+4.1*i,wrap,w,1.96,10)

    # Unequal, oblique rebounds break the vertical rhythm. Most of the
    # energy turns towards the exposed bank, away from the ferry.
    fans = (
        # Channel, launch vector, fraction of time to apex, width, optical depth.
        (0,(-2.31,-1.47,4.52),.76,.188,1.83),
        (0,(-1.73,-1.53,3.35),.86,.241,2.09),
        (0,(-.61,-1.49,4.02),.72,.13,1.14),
        (1,(-1.97,-.89,3.74),.69,.216,1.72),
        (1,(1.52,-1.01,3.88),.79,.179,1.31),
        (2,(-.92,-1.79,3.15),.77,.165,1.42),
        (3,(-1.31,-1.52,3.95),.83,.183,1.39),
        (3,(.67,-1.06,2.82),.89,.145,1.49),
    )
    droplets = 0
    for i,(channel,velocity,extent,width,depth) in enumerate(fans):
        origin = contacts[channel].copy()
        origin.z += .036
        v = Vector(velocity)
        end = extent*v.z/C.G

        def lift(q):
            return S._flight(origin,v,end*q)

        _burst(foam,cover,noise,27.3+4.17*i,lift,width,depth,9)
        for j in range(31):
            vel = v + Vector((rand(-.563,.544),rand(-.569,.494),rand(-.742,.821)))
            t = min(rand(.58,1.63)*end,.967*S._landing(origin,vel,level))
            p = S._flight(origin,vel,t)
            if p.z<.099 or p.x>.187 or p.x< -3.316:
                continue
            r = .008+.027*rand(0.,1.)**1.69
            S._drop(spatter,'drops',p,vel+S._DOWN*t,r,rand(1.023,1.752))
            droplets += 1
    return [_coated(foam,cover),spatter.finish()], {
        'contact_m':[[round(v,5) for v in p] for p in contacts],
        'obliqueFans':len(fans),'beads':droplets,
        'meanInterception':round(sum(cover)/len(cover),4),
    }


def build(scene, water, *, crest=True, impact=True):
    """Add either or both contributions. Neither flag edits the host objects."""
    if S._TITLE+'Free sheet' not in scene.objects:
        raise ValueError('Call whitewater.build after spring.replace')
    if not (crest or impact):
        return {'crest':False,'impact':False,'objects':[],'lights':0,'faces':0}
    name = _TITLE+'Lip and rebound'
    if name in scene.collection.children:
        raise ValueError('Build whitewater once per view')
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    noise = S._noise()
    objects, details = [], {}
    if crest:
        objects.append(_crest(group,noise))
    if impact:
        level, stats = S._waterline(scene,water)
        additions,details = _impact(group,noise,level)
        details['receiver'] = stats['receiver']
        objects.extend(additions)
    return {'collection':group.name,'crest':crest,'impact':impact,'lights':0,
            'objects':[obj.name for obj in objects],
            'faces':sum(len(obj.data.polygons) for obj in objects),**details}

