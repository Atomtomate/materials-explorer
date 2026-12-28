"""An artistic cool surface on the far wall. No participating volume."""
from . import window


def glaze(mat,gradient,info,colour=(.68,.78,.90)):
    """Use the rear roughness fade for a coating, leaving the edge clear."""
    tree = mat.node_tree
    shadow = next(n for n in tree.nodes if n.type=='BSDF_TRANSPARENT')
    ratio = tree.nodes.new('ShaderNodeMapRange')
    ratio.clamp = True
    ratio.inputs[1].default_value = gradient.inputs[3].default_value
    ratio.inputs[2].default_value = gradient.inputs[4].default_value
    tree.links.new(gradient.outputs[0],ratio.inputs[0])
    mix = tree.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value = (1,1,1,1)
    mix.inputs[2].default_value = (*colour,1)
    tree.links.new(ratio.outputs[0],mix.inputs[0])
    tree.links.new(mix.outputs[0],window.bsdf(mat).inputs['Color'])
    # Apply the same surface colour to the component's straight shadow proxy.
    direct = tree.nodes.new('ShaderNodeVectorMath')
    direct.operation = 'SCALE'
    direct.inputs['Scale'].default_value = shadow.inputs[0].default_value[0]
    tree.links.new(mix.outputs[0],direct.inputs[0])
    tree.links.new(direct.outputs[0],shadow.inputs[0])
    ratio.location,mix.location,direct.location = (-1050,-410),(-845,-470),(-680,-480)
    info.update(rearSurfaceRGB=list(colour),rearVolume=False)
    return info
