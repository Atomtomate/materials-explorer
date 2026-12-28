"""An explicit control for the two sunlight routes in the inlet.

Use the actual glass surface for all rays in this trial. Existing shadows
in the other water states still use their documented 0.81 straight path.
"""
import bpy


def build(scene,part,mode):
    assert part['shadowApproximation'] and mode=='ripple'
    sea=scene.objects[part['surface']]
    mat=sea.data.materials[0]
    graph=mat.node_tree
    output,=[n for n in graph.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output]
    glass,=[n for n in graph.nodes if n.type=='BSDF_GLASS']
    surface=output.inputs['Surface']
    assert surface.is_linked and output.inputs['Volume'].is_linked
    select=surface.links[0].from_node
    assert select.type=='MIX_SHADER' and select.inputs[1].links[0].from_node==glass
    assert select.inputs[0].links[0].from_socket.name=='Is Shadow Ray'
    clear=select.inputs[2].links[0].from_node
    assert clear.type=='BSDF_TRANSPARENT' and not clear.inputs[0].is_linked
    assert abs(clear.inputs[0].default_value[0]-.81)<1.e-6
    media=output.inputs['Volume'].links[0].from_node
    graph.links.new(glass.outputs[0],surface)
    assert surface.links[0].from_node==glass
    assert output.inputs['Volume'].links[0].from_node==media
    bpy.context.view_layer.update()
    part['shadowApproximation']=False
    c=scene.cycles
    assert c.caustics_refractive
    return dict(name=mat.name,skipped='Straight transparent shadows',source='Original glass',
                directTransmittance=None,volume=media.type,filterGlossy=c.blur_glossy,
                refractiveCaustics=c.caustics_refractive,sourceCount=0)
