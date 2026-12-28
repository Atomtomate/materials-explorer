"""An alternate berth for the first of the three channel marks.

Install after inventory and before collecting the final scene manifest.
The evaluated carrier changes. Both stock meshes and the lamp circuit stay intact.
"""
from math import cos, sin, tau

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import port


_BODY='T0 · Mooring lights'
_SHIFT='T0 · Outer berth'
_TARGET=(9.74,17.10)
_RADIUS=.495
_SAMPLES=96


def waterline(sea,xy):
    """Mean height at the float's waterplane, in harbour coordinates."""
    x,y=xy
    zs=[]
    for i in range(_SAMPLES):
        a=tau*i/_SAMPLES
        p=Vector((x+_RADIUS*cos(a),y+_RADIUS*sin(a),.6))
        hit=sea.ray_cast(p,Vector((0.,0.,-1.)),1.2)[0]
        if hit is None:
            raise ValueError('The berth needs a continuous tide surface')
        zs.append(hit.z)
    return sum(zs)/len(zs)


def _translation(obj):
    mod=obj.modifiers.get(_SHIFT)
    if not mod or not mod.show_render:
        return (0.,0.,0.)
    return tuple(mod.node_group.nodes['Move the first mark'].inputs['Offset'].default_value)


def pupils(s):
    """Source centres in metres for sight and radiance tests after installation."""
    d=_translation(s.objects[_BODY])
    return ((port.BUOYS[0][0]+d[0],port.BUOYS[0][1]+d[1],1.177+d[2]),
            *((x,y,1.177) for x,y in port.BUOYS[1:]))


def _modifier(obj):
    """Select the complete first station on either inventory mesh."""
    group=bpy.data.node_groups.new(_SHIFT,'GeometryNodeTree')
    group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def node(kind,title,x,y):
        n=group.nodes.new(kind)
        n.name=n.label=title
        n.location=(x,y)
        return n
    initial=node('NodeGroupInput','Three channel marks',-300,170)
    position=node('GeometryNodeInputPosition','Carrier position',-830,-115)
    radius=node('ShaderNodeVectorMath','First mooring',-630,-100)
    radius.operation='DISTANCE'
    radius.inputs[1].default_value=(*port.BUOYS[0],.72)
    select=node('ShaderNodeMath','Whole float and lamp',-390,-100)
    select.operation='LESS_THAN'
    select.inputs[1].default_value=1.5
    move=node('GeometryNodeSetPosition','Move the first mark',-80,170)
    out=node('NodeGroupOutput','Reberth',175,170)
    link=group.links.new
    link(initial.outputs['Geometry'],move.inputs['Geometry'])
    link(position.outputs['Position'],radius.inputs[0])
    link(radius.outputs['Value'],select.inputs[0])
    link(select.outputs[0],move.inputs['Selection'])
    link(move.outputs['Geometry'],out.inputs['Geometry'])
    mod=obj.modifiers.new(_SHIFT,'NODES')
    mod.node_group=group
    return mod


def build(s,part,state='field'):
    """Update the port receipt and return a separate JSON-safe fitting receipt."""
    if state not in ('field','control'):
        raise ValueError('Choose field or control')
    obj=s.objects.get(_BODY)
    if not obj or not part:
        return dict(state='absent',objects=[],lights=0)
    if not obj.matrix_world.is_identity:
        raise ValueError('Expected the channel marks in harbour coordinates')
    mod=obj.modifiers.get(_SHIFT)
    original=port.BUOYS[0]
    active=state=='field'
    if active:
        sea=s.objects.get('Water · Open tide')
        if not sea or not sea.matrix_world.is_identity:
            raise ValueError('The outer berth needs the inlet tide in harbour coordinates')
        surface=BVHTree.FromObject(sea,bpy.context.evaluated_depsgraph_get())
        dz=waterline(surface,_TARGET)-waterline(surface,original)
        offset=(_TARGET[0]-original[0],_TARGET[1]-original[1],dz)
        if not mod:
            mod=_modifier(obj)
        mod.node_group.nodes['Move the first mark'].inputs['Offset'].default_value=offset
    if mod:
        mod.show_render=mod.show_viewport=active
    part['buoys']=((_TARGET if active else original),*port.BUOYS[1:])
    targets=pupils(s)
    part['buoyPupils']=targets
    return dict(state=state,objects=[obj.name],lights=0,fromXY=original,
                buoys=part['buoys'],pupils=targets,translation=_translation(obj),
                waterplaneRadiusM=_RADIUS,waterSamples=_SAMPLES if active else 0)
