"""Silver reflection at the interface with another medium.

RGB samples from Johnson and Christy, Phys. Rev. B 6, 4370 (1972), at
659.5, 548.6 and 450.9 nm, via RefractiveIndex.INFO. The real index and
extinction are both relative to the incident dielectric.
"""
from mathutils import Vector
from scenes.studies.star_glass.study import CENTER

AG_N=(.05,.06,.04)
AG_K=(4.483,3.586,2.657)


def conductor(g,rough,medium):
    node=g.node('BsdfMetallic',fresnel_type='PHYSICAL_CONDUCTOR',distribution='MULTI_GGX')
    node.inputs['IOR'].default_value=tuple(x/medium for x in AG_N)
    node.inputs['Extinction'].default_value=tuple(x/medium for x in AG_K)
    for origin,target in (('Anisotropic','Anisotropy'),('Tangent','Tangent'),('Normal','Normal')):
        g.wire(node.inputs[target],g.bs.inputs[origin].links[0].from_socket)
    g.wire(node.inputs['Roughness'],rough)
    g.wire(g.out.inputs['Surface'],node.outputs[0])
    g.tree.nodes.remove(g.bs)
    g.material['interfaceIndex']=medium


def expose(material,plane):
    """The cutaway now puts the exposed side in contact with air."""
    medium=material.get('interfaceIndex',1.)
    if medium==1.:
        return
    tree=material.node_tree
    bs=tree.nodes['Material Output'].inputs['Surface'].links[0].from_node
    p=tree.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    dot=tree.nodes.new('ShaderNodeVectorMath')
    dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=plane
    tree.links.new(p,dot.inputs[0])
    side=tree.nodes.new('ShaderNodeMath')
    side.operation='GREATER_THAN'
    side.inputs[1].default_value=Vector(CENTER).dot(plane)
    tree.links.new(dot.outputs['Value'],side.inputs[0])
    ratio=tree.nodes.new('ShaderNodeMath')
    ratio.operation='MULTIPLY_ADD'
    tree.links.new(side.outputs[0],ratio.inputs[0])
    ratio.inputs[1].default_value=medium-1.
    ratio.inputs[2].default_value=1.
    for slot in ('IOR','Extinction'):
        m=tree.nodes.new('ShaderNodeVectorMath')
        m.operation='SCALE'
        m.inputs[0].default_value=bs.inputs[slot].default_value
        tree.links.new(ratio.outputs[0],m.inputs['Scale'])
        tree.links.new(m.outputs[0],bs.inputs[slot])

