"""An optional broken fall and a spray fan. Call after the model 10 torrent.

All lengths are in metres. Only two objects of that treatment are replaced.
The old objects remain available and their meshes and materials are untouched.
"""
from math import exp, sin, cos, sqrt, tau
from random import Random

import bpy
from mathutils import Vector, Quaternion

from . import cascade as C
from . import spring as S
from . import torrent as T
from . import whitewater as W
from .joinery import Hull, collection

_TITLE = 'Breakers • '
_FIRST = 30
_NR = 66
_DRAFT = Vector((-1.64,-.47,.07))
# Ring at the neck of a wave packet, its half-span and the fraction retained.
# Different releases carry the breaks down the stream at different times.
_NECKS = (
    ((37,6,.31),(50,4,.15)),
    ((35,5,.11),(42,6,.16),(54,4,.24)),
    ((39,5,.17),(49,5,.21),(59,4,.26)),
    ((36,5,.33),(47,7,.14),(57,5,.21)),
    ((34,4,.23),(44,5,.18),(53,6,.11)),
    ((37,6,.09),(48,5,.14),(55,4,.28)),
    ((41,7,.24),(53,6,.32)),
)


def _advect(origin,v0,t,f):
    """Gravity and linear resistance to motion relative to the local draft."""
    integral = (1.-exp(-f*t))/f
    relative = v0-_DRAFT
    p = origin+_DRAFT*t+relative*integral+S._DOWN*((t-integral)/f)
    return p,_DRAFT+relative*exp(-f*t)+S._DOWN*integral


def _launch(noise,level,spec):
    u,t,channel,dx,dy,vz = spec[:6]
    p,n,_,_ = S._sample(noise,u,t)
    p -= .018*n
    target = T._receiver(noise,level,channel)+Vector((dx,dy,.084))
    duration = (vz+sqrt(vz**2+2*C.G*(p.z-target.z)))/C.G
    v = (target-p)/duration
    v.z = vz
    return p,v,duration


def _tumble(group,original,noise,level):
    """Pinch the falling streams below the lip. Both ends remain attached."""
    m = original.data.copy()
    m.name = 'T0 · '+_TITLE+'Torn lengths'
    obj = bpy.data.objects.new(m.name,m)
    group.objects.link(obj)
    field = m.attributes[T._FIELD].data
    launches = []
    for k,spec in enumerate(T._STREAMS):
        p,v,duration = _launch(noise,level,spec)
        for i in range(_FIRST,_NR-2):
            q = i/(_NR-1)
            dt = duration*q
            c = S._flight(p,v,dt)
            velocity = v+S._DOWN*dt
            forward = velocity.normalized()
            transverse = Vector((-v.y,v.x,0.)).normalized()
            outward = forward.cross(transverse)
            rise = S._smooth((i-_FIRST+1)/5.)*S._smooth((_NR-2-i)/6.)
            # Small differences in the lateral discharge speed at successive
            # instants of release. The nominal vertical path remains ballistic.
            swirl = noise(k*7.242+1.6,i*.179)
            chop = noise(i*.36,k*11.74+.78)
            lean = .485*swirl+.144*chop
            # The three closer streams share the right-hand trough.
            freedom = .364 if k in (3,4,5) else 1.
            advected = Vector((lean,-.14+.184*chop,0))*freedom
            displacement = advected*(rise*(dt-duration*.38))
            rotation = Quaternion(forward,rise*(.63*swirl-.35*chop))
            contraction = min(keep+(1.-keep)*S._smooth(abs(i-at)/width)
                              for at,width,keep in _NECKS[k])
            scale = 1.+rise*(contraction*(.927+.135*chop)-1.)
            for j in range(T._SIDES):
                idx = (k*_NR+i)*T._SIDES+j
                vertex = m.vertices[idx]
                d = vertex.co-c
                vertex.co = c+displacement+rotation@d*scale
                # Shorter chords lose fewer rays. Air drawn into a pinched
                # core offsets some of that loss of optical depth.
                field[idx].value = field[idx].value**sqrt(scale)
            if any(i==at for at,width,keep in _NECKS[k]):
                launches.append((c+displacement,velocity+advected,transverse,outward))
    m.update()
    return obj,launches


def _ball(h,p,v,r,stretch):
    """A closed parcel elongated along the velocity. Eight smooth facets."""
    z = v.normalized()
    x = z.orthogonal().normalized()
    y = z.cross(x)
    ring = [p+x*r,p+y*r,p-x*r,p-y*r]
    pts = ring+[p-z*(stretch*r),p+z*(stretch*r)]
    faces = [(4,(j+1)%4,j) for j in range(4)]
    faces += [(j,(j+1)%4,5) for j in range(4)]
    h.mesh('water',pts,faces,True)


def _parcel(h,cover,p,v,r,stretch,depth):
    """Unresolved droplets with one half of the optical depth per face."""
    _ball(h,p,v,r,stretch)
    cover.extend([1.-exp(-.5*depth)]*4)
    cover.extend([1.-exp(-.14*depth),1.-exp(-.21*depth)])


def _streamlets(h,launches,level,rand):
    """Water released where the falling core narrows. Related drops share a kick."""
    count = 0
    for start,velocity,across,out in launches:
        for sign in (-1,1):
            speed = velocity+sign*rand(.54,1.52)*across+out*rand(.08,.86)
            life = min(.169,.842*S._landing(start,speed,level))
            for j in range(7):
                t = life*(j+rand(.35,.91))/7.
                v = speed+across*rand(-.14,.14)+out*rand(-.19,.15)
                p,v = _advect(start,v,t,rand(.21,.88))
                if p.z<.104 or p.x>.035:
                    continue
                r = rand(.013,.029)*(1.-.49*j/7.)
                _ball(h,p,v,r,rand(1.37,2.52))
                count += 1
    return count

# The six returning paths inherited from the earlier crest, plus jets carried
# over the existing openings. These issue from the same four impact points.
_FANS = tuple((channel,off,speed) for channel,off,speed,*_ in T._SURGE)+(
    (0,( .015,-.076,.071),(-1.632,-2.678,5.852)),
    (1,(-.038,-.052,.065),(  .698,-2.054,6.214)),
    (1,(-.013,-.089,.094),(-3.084,-1.558,4.946)),
    (2,(-.084,-.103,.081),(-1.631,-1.514,5.856)),
    (2,( .019,-.099,.075),(  .568,-1.925,4.162)),
    (3,(-.032,-.066,.062),( -.713,-1.615,5.041)),
)


def _impact(spray,drops,cover,noise,level,rand):
    """Ejected groups separate under drag. The fine fraction spreads first."""
    grains = 0
    roots = []
    for k,(channel,off,velocity) in enumerate(_FANS):
        origin = T._receiver(noise,level,channel)+Vector(off)
        roots.append(list(origin))
        base = Vector(velocity)
        side = Vector((-base.y,base.x,0.)).normalized()
        for packet in range(10):
            # One bundle contains drops of different inertia. Sample its
            # leading tip, lower bank and occasional far side of the apex.
            phase = (packet+rand(.08,.85))/10.
            age = (.057+1.12*phase)*base.z/C.G
            spread = rand(-.94,.97)
            speed = base+side*spread+Vector((rand(-.54,.46),rand(-.55,.18),rand(-.71,.89)))
            for j in range(10):
                small = j<4
                v = speed+Vector((rand(-.51,.61),rand(-.55,.55),rand(-.52,.62)))
                t = age*rand(.74,1.17)
                drag = rand(.79,1.98) if small else rand(.25,.91)
                p,v = _advect(origin,v,t,drag)
                if p.x< -3.48 or p.x>.035 or p.z<.178:
                    continue
                stretch = rand(1.05,1.78)
                if small:
                    # Each porous parcel is the expanding envelope of a fixed
                    # quantity of fine droplets. Depth falls as area grows.
                    initial = rand(.028,.053)
                    expansion = 1.+t*rand(.69,1.73)
                    r = initial*expansion*(.18+.82*S._smooth((p.z-.14)/.23))
                    load = rand(.67,1.49)/expansion**2
                    _parcel(spray,cover,p,v,r,stretch,load*1.12)
                else:
                    r = .009+.026*rand(0.,1.)**2*(1.-.52*phase)
                    _ball(drops,p,v,r,stretch)
                    grains += 1
    return roots,grains


def build(scene,water):
    """Install once after torrent.build in a clean assembly."""
    name = _TITLE+'Returning spray'
    if 'T0 · '+name in scene.collection.children:
        raise ValueError('Install the breakers once per view')
    fall = scene.objects.get('T0 · '+T._TITLE+'Driven foam')
    fan = scene.objects.get('T0 · '+T._TITLE+'Windblown splash')
    if not fall or not fan or fall.hide_render or fan.hide_render:
        raise ValueError('Run the model 10 torrent first')
    if len(fall.data.vertices)!=len(_NECKS)*_NR*T._SIDES:
        raise ValueError('The geometry of the original streamers has changed')
    bead = scene.objects['T0 · Whitewater • Beads'].data.materials[0]
    air = scene.objects['T0 · Whitewater • Froth'].data.materials[0]
    noise = S._noise()
    level,stats = S._waterline(scene,water)
    rand = Random(51347).uniform
    group = collection(scene,name)
    body,release = _tumble(group,fall,noise,level)
    drops = Hull(group,{'water':bead},_TITLE+'Detached water')
    spray = Hull(group,{'water':air},_TITLE+'Fine spray')
    cover = []
    shed = _streamlets(drops,release,level,rand)
    roots,grains = _impact(spray,drops,cover,noise,level,rand)
    mist = W._coated(spray,cover)
    items = (body,drops.finish(),mist)
    sources = (fall,fan)
    for old in sources:
        old.hide_render = old.hide_viewport = True
    faces = sum(len(o.data.polygons) for o in items)
    return dict(collection=group.name,objects=[o.name for o in items],
                replaced=[o.name for o in sources],faces=faces,
                netFaces=faces-sum(len(o.data.polygons) for o in sources),
                lights=0,materials=0,receiver=stats['receiver'],roots_m=roots,
                falling=shed,rebound=grains,parcels=len(cover)//6)

