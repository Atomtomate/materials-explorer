"""An optional pressure pulse through the falling water. Install after breakers.

Motion and bubble interception are attached to the liquid in world metres.
No other geometry, lighting, atmosphere or camera participates in this pass.
"""
from math import cos, exp, sin, sqrt
from statistics import fmean

import bpy
from mathutils import Vector

from . import cascade as C
from . import spring as S
from . import torrent as T
from . import whitewater as W
from .joinery import collection
from .water.optics import PURE_A, PURE_B


_PREFIX = 'Cataract • '
_TINT = 'film_path'
_SOURCES = (
    'Spring • Free sheet',
    'T0 · Spring • Breaking rims',
    'T0 · Race • Crossing water',
    'T0 · Breakers • Torn lengths',
    'T0 · Whitewater • Froth',
    'T0 · Breakers • Fine spray',
    'T0 · Breakers • Detached water',
)
_RADIUS = .00023
_s = S._smooth


def _age(z):
    return sqrt(max(0.,1.-z/C.HEIGHT))


def _wave(x,y,z):
    """Pass a shallow corrugation along the face of the free fall."""
    t = _age(z)
    free = _s((21.33-y)/.33)*_s((3.994-z)/.105)*_s((z-.4)/1.07)*_s((-x-.69)/.63)
    phase = 1.+t*38+1.23*sin(x*3.51-.93*t)+.47*sin(x*10.+2.61*t)
    return free*.022*(.35+sin(phase))*(.815+.17*cos(x*9.56))


def _load(x,y,z,noise):
    """A rolling patch of entrained air shears across time of release."""
    t = _age(z)
    launch = _s((C.LIP[1]-.06-y)/.36)
    wash = launch*_s((z-.87)/1.19)
    u = (x-C.LIP[0]-C.DRIFT*t)/(.5*C.WIDTH*(1.-.228*t*t))
    a = u-.86*t+.064*sin(7.*t)+.083*noise(4.21*u,4.62*t)
    pocket = noise(3.55*a-.664,4.82*t)
    fold = noise(8.43*a-.88,5.72*t+5.33)
    fine = noise(18.74*a+1.29*t,13.63*t)
    crest = .69*sin(7.43*t+.491+1.58*pocket)+.31*cos(5.36*a-.187)
    load = .51*pocket+.32*fold+.17*fine+.429*crest
    active = _s((load+.268)/.759)
    return wash,active


def _film(old):
    """Use the host surface with a local, two-boundary water loss estimate."""
    mat = old.copy()
    mat.name = _PREFIX+'Water in the turn'
    tree = mat.node_tree
    body = tree.nodes['Principled BSDF']
    path = tree.nodes.new('ShaderNodeAttribute')
    path.attribute_name = _TINT
    path.label = 'Half chord through the film'
    path.location = (-494,273)
    tree.links.new(path.outputs['Vector'],body.inputs['Base Color'])
    return mat


def _sheet(mesh,noise):
    mat = mesh.materials[0]
    base = tuple(mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3])
    mesh.materials[0] = _film(mat)
    mesh.attributes.new(_TINT,'FLOAT_VECTOR','POINT')
    tint = mesh.attributes[_TINT].data
    air = mesh.attributes[S._AIR].data
    vertices = mesh.vertices
    count = len(vertices)//2
    front,back = ([],[]),([],[])
    for i in range(count):
        p,q = vertices[i].co,vertices[i+count].co
        depth = (p-q).length
        wash,active = _load(*p,noise)
        # One half chord at either interface. Pure water supplies the
        # direct remainder, the wet and backlit bubble lobes stay in place.
        direct = [exp(-.5*(a+b)*depth) for a,b in zip(PURE_A,PURE_B)]
        fraction = .00015+.00825*active**1.8
        intercept = 1.-exp(-.5*depth*3.*fraction/(4.*_RADIUS))
        # A chord that crosses the broken skin can leave the dense core.
        # Keep the host core loss in the remaining closed pockets.
        open_path = wash*(1.-(1.-intercept)**2)
        residual = [x+open_path*(y-x) for x,y in zip(base,direct)]
        for k,pair in ((i,front),(i+count,back)):
            tint[k].vector = residual
            prev = air[k].value
            air[k].value = prev+(1.-prev)*intercept*wash
            if wash>.75 and p.z>2.66:
                pair[0].append(prev)
                pair[1].append(air[k].value)

    def means(pair):
        return [round(fmean(values),5) for values in pair]
    return dict(turnVertices=len(front[0]),frontAir=means(front),backAir=means(back))


def _lengths(mesh,noise):
    """Open small clear windows as air escapes into the broader sheet."""
    field = mesh.attributes[T._FIELD].data
    for v in mesh.vertices:
        x,y,z = v.co
        wash,active = _load(x,y,z,noise)
        if wash:
            q = _age(z)
            dash = noise(8.13*x-6.57*q,11.38*q+8.41)
            hold = _s((.54*active+.68*dash+.093)/.83)
            ratio = .21+.98*hold
            a = field[v.index]
            a.value = a.value**(1.+wash*(ratio-1.))


def _flare(x,y,z):
    """The low rebound spreads out of the sheltered side of the trough."""
    pulse = _s((x+2.55)/.76)*_s((19.38-y)/.77)*_s((z-.20)/.63)*_s((2.02-z)/1.14)
    bank = _s((-x-.103)/.63)
    dx = .395*pulse*(.45+.55*max(-1.,min(1.,(x+1.65)*1.56)))*bank
    return Vector((dx,-.317*pulse,0.)),pulse


def _tufts(mesh):
    for v in mesh.vertices:
        delta,pulse = _flare(*v.co)
        v.co += delta
        if pulse:
            f = mesh.attributes[W._COVER].data[v.index]
            f.value = 1.-(1.-f.value)**(1./(1.+.54*pulse))


def _packets(mesh,porous):
    """Carry each parcel as a unit. Dilute fine spray as its section grows."""
    vertices = mesh.vertices
    cover = mesh.attributes[W._COVER].data if porous else None
    for start in range(0,len(vertices),6):
        group = vertices[start:start+6]
        p = sum((v.co for v in group),Vector())/6.
        delta,pulse = _flare(*p)
        if not pulse or any(v.co.z<.185 for v in group):
            continue
        scale = 1.+.174*pulse if porous else 1.
        for v in group:
            v.co += delta+(scale-1.)*(v.co-p)
            if porous:
                field = cover[v.index]
                field.value = 1.-(1.-field.value)**(1./scale**2)


def build(scene,water):
    """Install in a fresh breakers fitting. Retain the old objects for A/B."""
    sources = [scene.objects.get(key) for key in _SOURCES]
    if not all(src and not src.hide_render and not src.hide_viewport for src in sources):
        raise ValueError('Install the cataract once immediately after breakers')
    if not water or not scene.objects.get(water.get('surface','')):
        raise ValueError('Use the active T3 water receipt')
    if tuple(len(src.data.vertices) for src in sources[:4])!=(13880,9852,2256,7392):
        raise ValueError('The spring or streamers have changed')
    group = collection(scene,_PREFIX+'Turn and discharge')
    noise = S._noise()
    result = []
    for index,src in enumerate(sources):
        ob = src.copy()
        mesh = src.data.copy()
        ob.data = mesh
        ob.name = mesh.name = _PREFIX+src.name.split(' • ')[-1]
        group.objects.link(ob)
        if index==0:
            air = _sheet(mesh,noise)
        elif index==3:
            _lengths(mesh,noise)
        if index<4:
            for v in mesh.vertices:
                v.co.y += _wave(*v.co)
        elif index==4:
            _tufts(mesh)
        else:
            _packets(mesh,index==5)
        mesh.update()
        result.append(ob)
    for src in sources:
        src.hide_render = src.hide_viewport = True
    return dict(collection=group.name,objects=[o.name for o in result],
                replaced=list(_SOURCES),receiver=water['surface'],lights=0,materials=1,
                netFaces=0,air=air)

