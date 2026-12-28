"""Light the existing ivory clock face on the watch circuit.

The tower, hands, bezel and the dial's original reflective material stay
unchanged. Only its front face can emit. Powered on the same watch as
the observatory windows, with an independent unpowered control.
"""
from math import sin,cos,pi
from mathutils import Vector

ANGLE=-.31
U=Vector((cos(ANGLE),sin(ANGLE),0))
FRONT=Vector((sin(ANGLE),-cos(ANGLE),0))
UP=Vector((0.,0.,1.))
C=Vector((-2.84,45.4,11.43))+1.075*FRONT
R=.745
NAME='City • Meridian clock'
HUE=(1.,.452,.121)
LEVEL=2.12


def plate(s):
    obj=s.objects[NAME]
    obj.data.update()
    # The supporting slab and hands remain ordinary surfaces.
    face,=(p for p in obj.data.polygons if len(p.vertices)==40 and
           (obj.matrix_world@p.center-C).length<.0001)
    assert face.normal.dot(FRONT)>.99999
    expected=20*R*R*sin(pi/20)
    assert abs(face.area-expected)<.00001
    return obj,face


def build(s,active=True):
    obj,face=plate(s)
    assert obj.lightgroup in ('','Watch')
    on=bool(active and s.get('tideMood') in ('dawn','night') and s.get('tideWatch'))
    base=obj.data.materials[face.material_index]
    m=base.copy()
    m.name='T0 · First watch, clock face'
    tree=m.node_tree
    body=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    assert not body.inputs['Emission Strength'].is_linked
    assert body.inputs['Emission Strength'].default_value==0
    body.inputs['Emission Color'].default_value=(*HUE,1.)
    geo=tree.nodes.new('ShaderNodeNewGeometry')
    gate=tree.nodes.new('ShaderNodeMath')
    gate.operation='MULTIPLY_ADD'
    gate.inputs[1].default_value=-LEVEL if on else 0
    gate.inputs[2].default_value=LEVEL if on else 0
    tree.links.new(geo.outputs['Backfacing'],gate.inputs[0])
    tree.links.new(gate.outputs[0],body.inputs['Emission Strength'])
    geo.location,gate.location=(-675,-652),(-405,-523)
    m.cycles.emission_sampling='FRONT' if on else 'NONE'
    obj.data.materials.append(m)
    face.material_index=len(obj.data.materials)-1
    obj['tideCircuit']='Watch'
    return dict(name=NAME,face=face.index,centre=list(C),normal=list(FRONT),radius=R,
                original=base.name,shade=m.name,area=face.area,lit=on,level=gate.inputs[2].default_value,
                colour=HUE,circuit='Watch',newLights=0,mode='first' if active else 'unpowered')
