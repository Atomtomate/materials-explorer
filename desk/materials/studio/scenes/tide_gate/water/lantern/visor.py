"""Optional service grille and cooler opal for the submerged landing light.

Use this builder instead of module.build. All switches and removal behave
identically. The system has one real emitter and no helper light.
"""
from math import tan,radians
import bpy
if __package__:
    from . import module as body
else:
    import module as body

COLOUR=(.56,.60,1.)
CAP=(-28.,.14)
BLADE=(-43.,.10,14.)
VENT=(-15.,-9.,.08)
GAUGE=.002


def shutter(part):
    """Three closed metal strips with a black lining and six captive screws.

    Blade elevations use local millimetres. Each physical plate touches the
    front rim at the ends. The same geometry is present with the power off.
    """
    left,right,top,bottom=[body.LENGTH*tan(radians(v)) for v in body.AXIS[1:]]
    ends=left-.0013,right+.0013
    def add(bottom_edge,top_edge):
        def height(pair,x):
            return .001*pair[0]+pair[1]*x
        def face(y):
            l,r=ends
            return part.ring([body.point(x,y,height(p,x))
                for x,p in ((l,bottom_edge),(l,top_edge),(r,top_edge),(r,bottom_edge))])
        aft=face(body.LENGTH)
        fore=face(body.LENGTH+GAUGE)
        part.poly(aft[::-1],body.LINER)
        part.skin(aft,fore,body.LINER)
        part.poly(fore,body.STEEL)
        for x in (left+.003,right-.003):
            a=height(bottom_edge,x)
            b=height(top_edge,x)
            assert b-a>.003
            p=body.point(x,body.LENGTH+GAUGE,(a+b)*.5)
            part.shaft(p,p+.0009*body.F,.0013,body.BRASS,8)
            part.shaft(p+.0009*body.F,p+.0013*body.F,.00071,body.GOLD,6)
    a,b,s=VENT
    z,k,w=BLADE
    add((b,s),((top+.0012)*1000,0.))
    add(CAP,(a,s))
    add((z-.5*w,k),(z+.5*w,k))


def set_state(scene,state='field',*,budget=body.BUDGET):
    record=body.set_state(scene,state,budget=budget)
    record.update(colour=COLOUR,mode='single baffled opal and service grille',
         shutter=dict(cap=CAP,blade=BLADE,slot=VENT,thickness_m=GAUGE))
    return record


def build(scene,state='field',*,budget=body.BUDGET):
    """Build once in a clean model-10 assembly with the Buoys circuit."""
    assert not bpy.data.collections.get(body.GROUP)
    assert not any(bpy.data.materials.get(body.PREFIX+k[0]) for k in body.FINISHES)
    part,opal=body.Body(),body.Body()
    body.clamp(part)
    body.head(part,opal)
    shutter(part)
    group=bpy.data.collections.new(body.GROUP)
    scene.collection.children.link(group)
    paints=body.materials()
    part.finish(group,'Brass sector lamp',paints)
    face=opal.finish(group,'Milk glass',paints)
    p=next(n for n in face.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Emission Color'].default_value=(*COLOUR,1.)
    return set_state(scene,state,budget=budget)


def restore(scene):
    body.restore(scene)
