"""An ideal linear analyser for a single air/water crossing.

Resolve s and p on the first camera encounter with the sea only. Assume
unpolarised light at both sides. Normalise by the unpolarised through-put
of the filter. Other camera pixels therefore stay at their old exposure.
This is a diagnostic of surface glare, not a polarised path tracer.
"""
from math import cos,sin,radians,sqrt
from mathutils import Vector
import bpy

AXES={'neutral':0.,'up':1.,'right':-1.,'partial':.5}


def split(angle,index,projection):
    """Power fractions for the flat control, with projection = (axis dot s)^2."""
    assert 0.<=angle<90. and 0.<=projection<=1. and index>1.
    c=cos(radians(angle))
    t=sqrt(1.-(sin(radians(angle))/index)**2)
    s=((c-index*t)/(c+index*t))**2
    p=((index*c-t)/(index*c+t))**2
    return s,p,p+(s-p)*projection


def reflection(g,geo,normal,up,index,bias):
    v,o=g.vec,g.op
    d=geo.outputs['Incoming']
    n=v('NORMALIZE',normal)
    ci=o('MINIMUM',1.,o('MAXIMUM',0.,v('DOT_PRODUCT',n,d)))
    si2=o('SUBTRACT',1.,o('MULTIPLY',ci,ci))
    ct=o('SQRT',o('SUBTRACT',1.,o('MULTIPLY',si2,1./(index*index))))
    def power(a,b):
        x=o('DIVIDE',o('SUBTRACT',a,b),o('ADD',a,b))
        return o('MULTIPLY',x,x)
    rs,rp=power(ci,o('MULTIPLY',index,ct)),power(o('MULTIPLY',index,ci),ct)
    # Project the single camera-up axis onto the plane transverse to each
    # ray. The crossed setting is its perpendicular in that same plane.
    vertical=v('NORMALIZE',v('SUBTRACT',up,v('SCALE',d,v('DOT_PRODUCT',up,d))))
    axis_s=v('NORMALIZE',v('CROSS_PRODUCT',d,n))
    dot=v('DOT_PRODUCT',vertical,axis_s)
    cos2=o('MULTIPLY',dot,dot)
    mix=o('MULTIPLY_ADD',bias,cos2,.5*(1.-bias),clamp=True,label='s weight of the analyser')
    return o('MULTIPLY_ADD',mix,o('SUBTRACT',rs,rp),rp,clamp=True,label='Reflected fraction')


def crossing(g,base,geo,path,up,setting):
    """Switch only this interface. Leave the bulk volume and shadow treatment alone."""
    index=base.inputs['IOR'].default_value
    rough=base.inputs['Roughness'].default_value
    assert 1.<index<2. and 0.<=rough<.05
    assert setting in AXES
    original=base.outputs[0]
    targets=[edge.to_socket for edge in original.links]
    assert len(targets)==1
    norm=(base.inputs['Normal'].links[0].from_socket if base.inputs['Normal'].is_linked
          else geo.outputs['Normal'])
    f=reflection(g,geo,norm,up,index,AXES[setting])
    out=[]
    for tag in ('BsdfRefraction','BsdfAnisotropic'):
        n=g.add(tag,'Tide / '+setting)
        n.distribution='GGX'
        n.inputs['Color'].default_value=(1.,1.,1.,1.)
        n.inputs['Roughness'].default_value=rough
        if tag=='BsdfRefraction':
            n.inputs['IOR'].default_value=index
        g.link(norm,n.inputs['Normal'])
        out.append(g.place(n).outputs[0])
    def pair(amount,a,b):
        n=g.add('MixShader')
        for src,target in zip((amount,a,b),n.inputs):
            g.link(src,target)
        return g.place(n).outputs[0]
    active=g.op('MULTIPLY',path.outputs['Is Camera Ray'],g.op('SUBTRACT',1.,geo.outputs['Backfacing']))
    g.link(pair(active,original,pair(f,*out)),targets[0])
    return dict(setting=setting,up=tuple(up),bias=AXES[setting],ior=index,roughness=rough,
                cameraOnly=True,distribution='GGX',original=base.distribution,compensationStops=1.)


def build(scene,part,setting):
    from .focusing import Extend
    bpy.context.view_layer.update()
    up=(scene.camera.matrix_world.to_3x3()@Vector((0.,1.,0.))).normalized()
    g=Extend(scene.objects[part['surface']].data.materials[0])
    def one(name):
        item,=(n for n in g.graph.nodes if n.type==name)
        return item
    return crossing(g,one('BSDF_GLASS'),one('NEW_GEOMETRY'),one('LIGHT_PATH'),tuple(up),setting)
