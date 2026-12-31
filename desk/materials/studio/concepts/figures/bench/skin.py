"""Settings for MPFB's own skin group, and the wet film its eyes lack."""
import bpy
import numpy as np

# Diffuse mean free path in millimetres for red, green and blue. Derived from the
# "Skin1" coefficients of Jensen, Marschner, Levoy and Hanrahan, SIGGRAPH 2001.
FREE_PATH_MM = (3.67, 1.37, .68)


def group(body):
    for slot in body.material_slots:
        for n in slot.material.node_tree.nodes:
            if n.type == 'GROUP' and 'SSS strength' in n.inputs:
                yield n


def tune(body, pore=.18, oil=.12):
    """Random Walk (Skin), measured path lengths and visible pores."""
    trees = set()
    for n in group(body):
        n.inputs['SSS strength'].default_value = 1
        n.inputs['SSS radius scale'].default_value = .001  # the recipe is in metres
        for channel, path in zip('RGB', FREE_PATH_MM):
            n.inputs['SSS radius ' + channel].default_value = path
        n.inputs['Roughness'].default_value = .44
        n.inputs['Clearcoat'].default_value = oil
        n.inputs['Clearcoat Roughness'].default_value = .28
        n.inputs['colorMixInStrength'].default_value = 0
        n.inputs['Pore scale'].default_value = 1500
        n.inputs['Pore strength'].default_value = pore
        trees.add(n.node_tree)
    for tree in trees:
        for n in tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                n.subsurface_method = 'RANDOM_WALK_SKIN'  # first: the IOR socket only exists in this mode
                # The group feeds the radius but leaves this at .005, which shrinks it 200 times.
                n.inputs['Subsurface Scale'].default_value = 1
                n.inputs['IOR'].default_value = n.inputs['Subsurface IOR'].default_value = 1.4
                n.inputs['Subsurface Anisotropy'].default_value = 0


def balance(body, brightest=.56):
    """Bring an oversaturated skin map back to the colour of skin. Returns the gain for red, green and blue.

    The packs paint dark skin with 2.5 to 5.3 times as much red as green, which renders brick red. The two skin
    patches of a ColorChecker give 2.05 for dark and 1.77 for light skin, and 1.45 and 1.37 for green to blue.
    """
    image = next(n.image for s in body.material_slots for n in _nodes(s.material.node_tree)
                 if n.type == 'TEX_IMAGE' and n.image and 'diffuse' in n.image.name.lower())
    a = np.empty(len(image.pixels), np.float32)
    image.pixels.foreach_get(a)
    a = a.reshape(-1, 4)[::97, :3]
    a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)  # pixels hold the file's own sRGB values
    r, g, b = np.median(a[a.sum(1) > .02], 0)
    light = np.array([.2126, .7152, .0722])
    level = light @ (r, g, b)
    body['skin_level'] = float(level)  # face.detail reads how far light travels in this skin from it
    green = max(g, r / np.interp(level, [.06, .33], [2.05, 1.77]))
    blue = max(b, green / np.interp(level, [.06, .33], [1.45, 1.37]))
    new = np.array([r, green, blue])
    new *= min(level / (light @ new), brightest / r)
    gain = new / (r, g, b)
    for tree in {n.node_tree for n in group(body)}:
        bsdf = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
        mix = tree.nodes.new('ShaderNodeVectorMath')
        mix.operation = 'MULTIPLY'
        mix.inputs[1].default_value = gain
        tree.links.new(bsdf.inputs['Base Color'].links[0].from_socket, mix.inputs[0])
        tree.links.new(mix.outputs[0], bsdf.inputs['Base Color'])
    return gain.round(3).tolist()


def _nodes(tree):
    for n in tree.nodes:
        yield n
        if n.type == 'GROUP' and n.node_tree:
            yield from _nodes(n.node_tree)


def wet_eyes(eyes, roughness=.03):
    """Give the outer shell of MPFB's high-poly eyes a reflecting tear film.

    The shell is there, but its texture is fully transparent, so no lamp shows in the eye.
    A film of mirror over clear costs no caustics. A refracting cornea needs them.
    """
    image = next(n.image for n in eyes.material_slots[0].material.node_tree.nodes if n.type == 'TEX_IMAGE')
    wide, high = image.size
    alpha = np.empty(wide * high * 4, np.float32)
    image.pixels.foreach_get(alpha)
    alpha = alpha.reshape(high, wide, 4)[..., 3]
    film = bpy.data.materials.new('Tear film')
    film.use_nodes = True
    tree = film.node_tree
    tree.nodes.clear()
    out, mix, edge, clear, shine = (tree.nodes.new('ShaderNode' + k) for k in (
        'OutputMaterial', 'MixShader', 'Fresnel', 'BsdfTransparent', 'BsdfAnisotropic'))
    edge.inputs['IOR'].default_value = 1.376
    shine.inputs['Roughness'].default_value = roughness
    # Light leaving the eye meets the back of the film. Fresnel would trap it there.
    face, front = tree.nodes.new('ShaderNodeNewGeometry'), tree.nodes.new('ShaderNodeMath')
    front.operation = 'MULTIPLY_ADD'
    front.inputs[1].default_value, front.inputs[2].default_value = -1, 1
    keep = tree.nodes.new('ShaderNodeMath')
    keep.operation = 'MULTIPLY'
    tree.links.new(face.outputs['Backfacing'], front.inputs[0])
    tree.links.new(front.outputs[0], keep.inputs[0])
    tree.links.new(edge.outputs[0], keep.inputs[1])
    tree.links.new(keep.outputs[0], mix.inputs[0])
    tree.links.new(clear.outputs[0], mix.inputs[1])
    tree.links.new(shine.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], out.inputs[0])
    eyes.data.materials.append(film)
    spots, count = eyes.data.uv_layers.active.data, 0
    for face in eyes.data.polygons:
        u, v = np.mean([spots[i].uv[:] for i in face.loop_indices], axis=0) % 1
        if alpha[int(v * (high - 1)), int(u * (wide - 1))] < .01:
            face.material_index = len(eyes.data.materials) - 1
            count += 1
    return count


def describe(body):
    n = next(group(body))
    values = {i.name: round(i.default_value, 5) for i in n.inputs if i.type == 'VALUE'}
    bsdf = next(x for x in n.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    return dict(values, scale=round(bsdf.inputs['Subsurface Scale'].default_value, 5), method=bsdf.subsurface_method)
