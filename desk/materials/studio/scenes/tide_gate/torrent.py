"""Air carried down from the weir, then swept back toward the bank.

Call build(scene, water) after race.build. The new collection uses the existing
lip, pressure trough, impact tufts and sea as references. All lengths are metres.
"""
from math import cos, exp, sin, sqrt

import bpy
from mathutils import Vector

from . import cascade as C
from . import spring as S
from . import whitewater as W
from .joinery import Hull, collection

_TITLE = 'Torrent • '
_FIELD = 'unscattered_path'
_BUBBLE_RADIUS = .00023
_SIDES = 16

# At each release point (u,t) on the spring, choose a receiving channel and
# offset (dx,dy), initial vertical speed, two radii and air concentration.
_STREAMS = (
    (-.941,.196,0, .134,-.171,.131,.076,.015,.034),
    (-.534,.147,2, .058,-.107,.197,.129,.025,.048),
    (-.279,.138,2, .168,-.046,.093,.057,.014,.036),
    (-.076,.204,3,-.144,-.172,.186,.108,.023,.044),
    ( .079,.118,3, .008,-.199,.263,.048,.011,.049),
    ( .337,.172,3, .035,-.222,.326,.126,.021,.045),
    ( .758,.151,3, .140,-.068,.060,.068,.015,.033),
)
# Air caught in the feet of the streams follows the oblique rebound. Width is
# measured across each half fan. Each pair of offsets starts inside the splash.
_SURGE = (
    (0,(-.036,-.104,.087),(-2.688,-1.63,5.157),.767,.102,.017),
    (0,( .058,-.032,.054),(-1.237,-.858,4.752),.863,.068,.016),
    (1,(-.019,-.132,.071),(-2.478,-1.75,4.844),.791,.139,.028),
    (1,( .115,-.181,.057),(-.831,-1.99,3.985),.846,.066,.016),
    (2,(-.038,-.113,.088),(-1.148,-2.16,3.521),.857,.118,.020),
    (3,(-.019,-.091,.054),(-1.485,-1.66,3.036),.795,.104,.021),
)


def _water():
    """A wet air-water boundary over unresolved bubbles in the current."""
    mat = bpy.data.materials.new(_TITLE+'Aerated water')
    mat.diffuse_color = (.726,.892,.958,1.)
    graph = mat.node_tree
    body = graph.nodes['Principled BSDF']
    # The wet film above the cells receives the narrow sky reflection.
    # A wider lobe describes the corrugated internal boundaries.
    for socket,value in (
        ('Base Color',(.968,.991,1.,1.)),('IOR',1.333),('Roughness',.128),
        ('Coat Weight',.95),('Coat Roughness',.048),('Coat IOR',1.333),
    ):
        body.inputs[socket].default_value = value
    path = graph.nodes.new('ShaderNodeAttribute')
    path.attribute_name = _FIELD
    path.location = (-591,-156)
    graph.links.new(path.outputs['Fac'],body.inputs['Transmission Weight'])
    return mat


def _sweep(h, field, noise, axis, steps, width, thickness, fraction, seed, rising=False):
    """Sweep a stream with a mobile core and two uneven, tapering edges."""
    rings = []
    initial = axis(0.)[1].length
    for i in range(steps+1):
        q = i/steps
        p,v = axis(q)
        side = Vector((-v.y,v.x,0)).normalized()
        up = v.cross(side).normalized()
        grain = noise(3.21*q,seed)
        curl = noise(8.27*q,seed+7.)
        fine = noise(26.*q,seed-5.)
        # After takeoff the section narrows with reciprocal speed. A gentle
        # twist opens the folds as the sheet leaves its neighbours.
        ratio = initial/v.length
        twist = .24*grain+.21*sin(seed+5.73*q)+.045*fine
        x = side*cos(twist)+up*sin(twist)
        y = up*cos(twist)-side*sin(twist)
        if rising:
            size = (.43+1.33*q)*(.036+.964*S._smooth((1.-q)/.405))
            support = (.26+.74*S._smooth((1.-q)/.39))
        else:
            size = (.19+.81*S._smooth(q/.113))*(.145+.855*S._smooth((1.-q)/.16))
            support = .56+.44*S._smooth((1.-q)/.44)
        wr = size*width*ratio**.36*(1.+.376*grain+.242*curl+.117*fine)
        dr = size*thickness*ratio**.64*(1.+.191*grain-.142*curl+.123*fine)
        ring = []
        for j in range(_SIDES):
            u = abs(2.-4*j/_SIDES)-1.
            b = sqrt(max(0.,1.-u*u))*(1. if j<_SIDES/2 else -1.)
            ripple = noise(3.27*u+seed,8.6*q)
            bend = .47*sin(4.3*u+seed+8.*q)+.45*ripple+.29*curl
            ring.append(p+x*(wr*(u+.23*grain+.16*curl)) + y*(dr*(b+bend)))
            # The bubble density varies faster across the stream than along
            # it. The direct remainder falls with the depth through the core.
            load = .67*noise(4.74*u+.73*grain+seed,4.25*q)+.33*noise(8.2*u,12.*q+seed)
            fork = S._smooth(abs(u+.337*grain+.234*curl+.033*fine)/.321)
            density = fraction*(.068+1.78*S._smooth((load+.38*curl+.53)/.811))*support
            density *= .14+.86*fork
            chord = 2*dr*max(.063,abs(b))
            field.append(exp(-.5*chord*3*density/(4*_BUBBLE_RADIUS)))
        rings.append(ring)
    h.stack('water',rings)


def _finish(h,field):
    ob = h.finish()
    ob.data.attributes.new(_FIELD,'FLOAT','POINT').data.foreach_set('value',field)
    ob.data.update()
    return ob


def _receiver(noise,level,index):
    x,y,_ = S._sample(noise,W._channels()[index],1.)[0]
    return Vector((x,y,level(x,y)))


def _streams(group,mats,noise,level):
    h = Hull(group,mats,_TITLE+'Driven foam')
    field,paths = [],[]
    for k,(u,t,channel,dx,dy,vz,width,depth,air) in enumerate(_STREAMS):
        p,n,_,_ = S._sample(noise,u,t)
        p -= .018*n
        target = _receiver(noise,level,channel)+Vector((dx,dy,.084))
        duration = (vz+sqrt(vz**2+2*C.G*(p.z-target.z)))/C.G
        v = (target-p)/duration
        v.z = vz

        def axis(q):
            dt = q*duration
            return S._flight(p,v,dt),v+S._DOWN*dt

        _sweep(h,field,noise,axis,65,width,depth,air,3.714+11.153*k)
        paths.append(dict(start_m=list(p),end_m=list(target),time_s=duration,
                          velocity_m_s=list(v),cluster=channel+1))
    return _finish(h,field),paths


def _feed(group,mats,noise):
    """A line emerging from under the curved vane, upstream of the crest."""
    h = Hull(group,mats,_TITLE+'Through the vane')
    field = []
    u,t = _STREAMS[5][:2]

    def axis(q):
        phase = -.265+(t+.265)*q
        across = u+(.479-u)*(1.-q)
        p,n,_,_ = S._sample(noise,across,phase)
        lift = -.046+.013*S._smooth(q/.59)+.016*S._smooth((q-.86)/.14)
        return p+lift*n,Vector((C.DRIFT-.5*C.WIDTH*(.479-u)/(.265+t),
                                -C.THROW,-2*C.HEIGHT*max(0.,phase)))

    _sweep(h,field,noise,axis,26,.046,.013,.024,81.79)
    return _finish(h,field)


def _rebound(group,mats,noise,level):
    h = Hull(group,mats,_TITLE+'Windblown splash')
    field = []
    for k,(channel,offset,speed,phase,width,thickness) in enumerate(_SURGE):
        p = _receiver(noise,level,channel)+Vector(offset)
        v = Vector(speed)
        duration = phase*v.z/C.G

        def axis(q):
            dt = q*duration
            return S._flight(p,v,dt),v+S._DOWN*dt

        _sweep(h,field,noise,axis,23,width,thickness,.041,43.89+3.717*k,True)
    return _finish(h,field)


def build(scene,water):
    """Add the independent streaks to a dressed spring with the race installed."""
    if 'T0 · Race • Crossing water' not in scene.objects:
        raise ValueError('Install the full race before torrent.build')
    title = _TITLE+'Bubbles from the weir'
    if 'T0 · '+title in scene.collection.children:
        raise ValueError('Add the torrent once in a clean view')
    group = collection(scene,title)
    mats = {'water':_water()}
    noise = S._noise()
    level,stats = S._waterline(scene,water)
    fall,paths = _streams(group,mats,noise,level)
    objects = [_feed(group,mats,noise),fall,_rebound(group,mats,noise,level)]
    return dict(collection=group.name,objects=[o.name for o in objects],lights=0,
                faces=sum(len(ob.data.polygons) for ob in objects),
                receiver=stats['receiver'],paths=paths,rebounds=len(_SURGE))

