"""Two radii of actual hemisphere samples in scene millimetres.

Output AOVs are camera-ray attributes. Neither ray field is a depth-image
approximation. A lip just out of frame still casts local occlusion. Work
before AgX and bloom and leave direct reflections and emission alone.
"""
import bpy

FIELDS = (('Joinery', 19., .55), ('Recess', 264., .285))


def mask(scene, samples):
    layer = scene.view_layers[0]
    layer.use_pass_glossy_color = True
    layer.use_pass_glossy_direct = True
    layer.use_pass_emit = True
    for name, _, _ in FIELDS:
        item = layer.aovs.add()
        item.name, item.type = name, 'VALUE'
    bpy.context.view_layer.update()
    assert all(v.is_valid for v in layer.aovs)
    materials = {s.material for o in scene.objects if o.type in ('MESH', 'CURVE', 'FONT')
                 and o.name != 'Outer sky' for s in o.material_slots if s.material}
    for mat in sorted(materials, key=lambda a: a.name):
        t = mat.node_tree
        if not t or not any(n.type in ('BSDF_PRINCIPLED', 'BSDF_DIFFUSE') for n in t.nodes):
            continue
        if any(n.type in ('BSDF_TRANSPARENT', 'BSDF_GLASS', 'VOLUME_PRINCIPLED') for n in t.nodes):
            continue
        for i, (name, distance, _) in enumerate(FIELDS):
            y = -880 - 225*i
            probe = t.nodes.new('ShaderNodeAmbientOcclusion')
            probe.label = name + ' · %g mm' % distance
            probe.location = (180,y)
            probe.inputs['Distance'].default_value = distance
            probe.samples = samples
            ink = t.nodes.new('ShaderNodeMath')
            ink.location = (427,y)
            ink.operation = 'SUBTRACT'
            ink.inputs[0].default_value = 1.
            t.links.new(probe.outputs['AO'], ink.inputs[1])
            target = t.nodes.new('ShaderNodeOutputAOV')
            target.aov_name = name
            target.location = (660,y)
            t.links.new(ink.outputs[0], target.inputs['Value'])


def attach(scene, controls=None, samples=4):
    mask(scene, samples)
    t = scene.compositing_node_group
    render = next(n for n in t.nodes if n.type == 'R_LAYERS')
    glow = next(n for n in t.nodes if n.type == 'GLARE')
    out = next(n for n in t.nodes if n.type == 'GROUP_OUTPUT')
    glow.location = (1400,300)
    out.location = (1700,300)
    render.location = (-900,360)
    raw = render.outputs['Image']

    def put(socket, x):
        if isinstance(x, (int,float,tuple)):
            socket.default_value = x
        else:
            t.links.new(x, socket)

    def mix(kind, factor, a, b, pos, label):
        node = t.nodes.new('ShaderNodeMix')
        node.data_type = 'RGBA'
        node.location = pos
        node.label = label
        node.blend_type = kind
        put(node.inputs[0], factor)
        put(node.inputs[6], a)
        put(node.inputs[7], b)
        return node.outputs[2]

    def op(name, a, b, pos, label):
        node = t.nodes.new('ShaderNodeMath')
        node.operation = name
        node.use_clamp = True
        node.location = pos
        node.label = label
        put(node.inputs[0], a)
        put(node.inputs[1], b)
        return node.outputs[0]

    fields = [op('MULTIPLY', render.outputs[name],weight,(-490,-210-242*i),
                 '%s · %g mm' % (name, distance)) for i,(name,distance,weight) in enumerate(FIELDS)]
    factor = op('ADD', *fields, (-240,-235), 'Sheltered hemisphere')
    # Avoid subtracting the direct lobe of a highly polished edge. Where a
    # raw light pass is noisy, cap the subtraction at the denoised beauty.
    direct = mix('MULTIPLY', 1, render.outputs['Glossy Direct'], render.outputs['Glossy Color'],
                 (-480,360),'First reflection')
    keep = mix('ADD',1, direct, render.outputs['Emission'],(-229,360),'Light from sources')
    limited = mix('DARKEN',1, raw,keep,(39,360),'Protect the glint')
    recessed = mix('MIX',factor,raw,limited,(640,300),'Ambient occlusion')
    t.links.new(recessed,glow.inputs['Image'])
    transient = []
    if controls:
        # The two images share the exact same stochastic samples. Copy all
        # settings that determine glare, then bypass only this subtraction.
        before = t.nodes.new('CompositorNodeGlare')
        for i, s in enumerate(glow.inputs):
            if s.name == 'Image' or not hasattr(s,'default_value'):
                continue
            if s.is_linked:
                t.links.new(s.links[0].from_socket, before.inputs[i])
            else:
                before.inputs[i].default_value = s.default_value
        t.links.new(raw, before.inputs['Image'])
        transient.append(before)
        show = op('SUBTRACT',1,factor,(640,-210),'Open hemisphere')
        transient.append(show.node)
        for tag, value in [('unshaded',before.outputs['Image']),('shelter',show)]:
            file = t.nodes.new('CompositorNodeOutputFile')
            file.directory = str(controls.parent)
            file.file_name = controls.stem+'-'
            file.format.media_type = 'IMAGE'
            file.format.file_format = 'PNG'
            file.format.color_mode = 'RGB'
            file.format.color_depth = '8'
            if tag=='shelter':
                file.format.color_management = 'OVERRIDE'
                file.format.view_settings.view_transform = 'Raw'
                file.format.view_settings.look = 'None'
                file.format.view_settings.exposure = 0.
            file.file_output_items.new('RGBA',tag)
            t.links.new(value,file.inputs[0])
            transient.append(file)
    return transient
