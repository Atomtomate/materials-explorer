"""An optional experiment on lighting the submerged flight. No new emitters.

The direct ray through the water is an approximation in the baseline. This
variant keeps that shadow path and redistributes its light by the focusing
of a resolved short wave spectrum. It does not replace the extinction model.
"""
import bpy
import numpy as np
from .paint import Nodes
from . import chord
from .bench import photons as P
from .water import module as water


class Extend(Nodes):
    """Continue the existing inlet material. Keep both of its output paths."""
    def __init__(self,m):
        self.graph = m.node_tree
        self.rows = {k:970. for k in range(60)}


def concentration(image_data,masks):
    h,w = image_data[0].shape
    rgba = np.ones((h,w,4),'f')
    for mask,plane in zip(masks,image_data):
        rgba[mask,:3] = plane[mask,None]
    img = bpy.data.images.new('T0 · Wave convergence',width=w,height=h,alpha=False,float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    return img


def textures(g,where):
    xyz = g.add('SeparateXYZ')
    g.link(where,xyz.inputs[0])
    return g.place(xyz).outputs


def fine(g,surf,where,seconds,bank):
    """Specular appearance using the very same capillary components."""
    x,y,_ = textures(g,where)
    def interval(q,a,b,taper):
        return g.op('MULTIPLY',g.smooth(q,a-taper,a),g.smooth(q,b+taper,b))
    zone = g.op('MULTIPLY',interval(x,-.45,6.52,.83),interval(y,.3,9.25,1.3))
    waves = 0.
    for amp,kx,ky,w in P.waves(bank,seconds):
        t = g.vec('DOT_PRODUCT',where,(kx,ky,0.))
        v = g.op('SINE',g.op('ADD',t,w))
        waves = g.op('MULTIPLY_ADD',v,amp*100.,waves)
    p = g.add('Bump','Local capillary ridges')
    p.inputs['Strength'].default_value,p.inputs['Distance'].default_value = 1.,.01
    g.link(waves,p.inputs['Height'])
    before = surf.inputs['Normal'].links[0].from_socket
    normal = g.mix(zone,before,g.place(p).outputs['Normal'],'Inside the shallows')
    g.link(normal,surf.inputs['Normal'])


def modulation(g,path,geometry,source,tex,slab,shorten=None):
    """Select the sun disc at the shadow exit and locate the originating step."""
    v,o = g.vec,g.op
    d = geometry.outputs['Incoming']
    p = geometry.outputs['Position']
    agreed = v('DOT_PRODUCT',d,tuple(-u for u in source['direction']))
    # Only the single direct emitter. No change to ordinary camera refraction.
    near = o('GREATER_THAN',agreed,slab,label='Solar cone')
    receiver = v('ADD',p,v('SCALE',d,path.outputs['Ray Length']),label='Receiver in metres')
    x,y,z = textures(g,receiver)
    lo,hi,bottom,top = P.INNER
    for term in (o('GREATER_THAN',x,lo),o('LESS_THAN',x,hi),
                 o('GREATER_THAN',y,bottom),o('LESS_THAN',y,top),
                 o('LESS_THAN',z,-.035),o('GREATER_THAN',z,-.995)):
        near = o('MULTIPLY',near,term)
    uv = v('MULTIPLY',v('ADD',receiver,(-P.X0,-P.Y0,0.)),(1./P.WIDTH,1./P.HEIGHT,0.))
    if tex is None:
        gain = (.81,.81,.81)
    else:
        img = g.add('TexImage','Relative irradiance on each tread')
        img.image,img.interpolation,img.extension = tex,'Linear','EXTEND'
        g.link(uv,img.inputs['Vector'])
        gain = v('SCALE',g.place(img).outputs[0],.81)
    if shorten is not None:
        gain = chord.apply(g,path.outputs['Ray Length'],d,(x,y,z),**shorten,gain=gain)
    return g.mix(near,(.81,.81,.81),gain,'Concentrate the sunlight')


def build(s,part,source,mode='focus',sub=4,seed=609,spectrum='fine'):
    from math import radians,cos
    if mode not in ('ripple','focus','broad','chord','short'):
        raise ValueError(mode)
    assert part['moving'] and part['shadowApproximation']
    mat = s.objects[part['surface']].data.materials[0]
    g = Extend(mat)
    def one(name):
        item, = (n for n in g.graph.nodes if n.type==name)
        return item
    shadow,surf,path = one('BSDF_TRANSPARENT'),one('BSDF_GLASS'),one('LIGHT_PATH')
    geometry = one('NEW_GEOMETRY')
    stamp = dict(mode=mode,shape='step planes',key=source['source'],newLights=0,
                 baseShadow=float(shadow.inputs['Color'].default_value[0]))
    assert abs(stamp['baseShadow']-.81)<1e-6
    stairs,skew = part.get('stairs',water.STAIRS),part.get('skew',water.SKEW)
    layout=None
    if part.get('mode')=='turned':
        layout=dict(ends=part['ends'],back=part['back'])
        stamp['layout']=layout
        # Reject clipped or overlapping treads before testing either flag.
        cover=np.stack(list(P.masks(stairs,skew,layout=layout)))
        assert (cover.sum(axis=(1,2))>100).all() and cover.sum(axis=0).max()==1
    else:
        assert max(end+max(0.,skew*4.1) for end,depth in stairs) < P.INNER[3]
    stamp.update(stairs=stairs,skew=skew)
    waves = water.SWELL
    if mode!='broad':
        extra = P.PROFILES[spectrum]
        waves = waves+extra
        stamp['spectrum'] = spectrum
        fine(g,surf,geometry.outputs['Position'],part['seconds'],extra)
    stamp['harmonics'] = list(waves)
    if mode!='ripple':
        tex = None
        if mode!='short':
            maps,report = P.solve(source,waves,stairs,skew,water.IOR,sub=sub,seed=seed,
                                  seconds=part['seconds'],layout=layout)
            tex = concentration(maps,P.masks(stairs,skew,layout=layout))
            stamp.update(image=tex.name,measure=report)
        radius = radians(source['angle']*.512)
        shorten = None
        if mode in ('chord','short'):
            assert 8.19<source['elevation']<=90. and part['ior']==water.IOR
            coefficients = [a+b for a,b in zip(part['absorption_m_inv'],part['scattering_m_inv'])]
            shorten = dict(stairs=stairs,skew=skew,coefficients=coefficients,index=part['ior'],
                           layout=layout)
            stamp['shortLeg'] = dict(extinction=coefficients,profile='flat Snell',band_m=[.014,.021])
        tr = modulation(g,path,geometry,source,tex,cos(radius),shorten)
        g.link(tr,shadow.inputs['Color'])
    return stamp
