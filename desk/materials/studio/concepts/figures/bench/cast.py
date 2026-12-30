"""Finished people: photogrammetry scans in a fixed pose, and Einar, a film character with a rig.

Both are optional downloads: python -B -m concepts.figures.bench.setup --add scans einar
A scan shows a real person. Use it only as a private reference to judge skin, cloth and stance.
Never commit, publish or share a picture of one.
"""
from math import radians

import bpy
import numpy as np
from mathutils import Matrix

from .setup import CAST

EINAR_CREDIT = 'Einar Rig (CC-BY) Blender Foundation | studio.blender.org'
SCAN_CREDIT = 'HSRD-100 by Digital Reality Lab, CC BY 4.0'


def scan(name, roughness=.75):
    """Stand one HSRD-100 scan at the origin, facing -Y. `name` is the pose and detail level."""
    folder = CAST / name
    before = set(bpy.data.objects)
    # The files already have Z up. Blender's default for OBJ would lay the person down.
    bpy.ops.wm.obj_import(filepath=str(next(folder.glob('*.obj'))), up_axis='Z', forward_axis='NEGATIVE_Y')
    body = next(o for o in bpy.data.objects if o not in before)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.transform_apply()
    at = np.empty(len(body.data.vertices) * 3, np.float32)
    body.data.vertices.foreach_get('co', at)
    at = at.reshape(-1, 3)
    # 21 of the 100 poses assign some faces to a second picture that the download lacks.
    # Those faces show wrong patches of colour, so count them while the names are still there.
    lost = {i for i, slot in enumerate(body.material_slots) if not slot.name.endswith('_u0_v0')}
    body['faces_without_colour'] = sum(p.material_index in lost for p in body.data.polygons)
    body.location = (-(at[:, 0].min() + at[:, 0].max()) / 2, -(at[:, 1].min() + at[:, 1].max()) / 2, -at[:, 2].min())
    body.data.polygons.foreach_set('use_smooth', [True] * len(body.data.polygons))
    skin = bpy.data.materials.new(name)
    skin.use_nodes = True
    tree = skin.node_tree
    bsdf, colour = tree.nodes['Principled BSDF'], tree.nodes.new('ShaderNodeTexImage')
    colour.image = bpy.data.images.load(str(next(folder.glob('*_diffuse.png'))))
    tree.links.new(colour.outputs[0], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = roughness
    body.data.materials.clear()
    body.data.materials.append(skin)
    bpy.context.view_layer.update()
    return body


def _layers(layer):
    yield layer
    for child in layer.children:
        yield from _layers(child)


# Degrees, turned round an axis of the figure at the bone's own head, in this order.
RELAXED = (('FK-UpperArm.L', 'Y', 66), ('FK-UpperArm.L', 'X', -6), ('FK-Forearm.L', 'X', -14), ('FK-Forearm.L', 'Y', 7),
           ('FK-UpperArm.R', 'Y', -72), ('FK-UpperArm.R', 'X', -6), ('FK-Forearm.R', 'X', -18), ('FK-Forearm.R', 'Y', -7))


def einar(pose=RELAXED, blood=False, saturation=.75):
    """Append Einar into the open scene and correct him for Cycles. Returns his rig."""
    source = CAST / 'einar' / 'einar_release_v1.blend'
    with bpy.data.libraries.load(str(source)) as (_, wanted):
        wanted.collections = ['CH-einar']
    whole = bpy.data.collections['CH-einar']
    bpy.context.scene.collection.children.link(whole)
    for layer in _layers(bpy.context.view_layer.layer_collection):
        # A collection left out of the view layer still drives the rest of the character.
        if layer.name == 'einar.shading.blood' and not blood:
            layer.exclude = True
    skin = bpy.data.materials['einar.skin'].node_tree
    bsdf = skin.nodes['Principled BSDF.001']
    # The colours were balanced for EEVEE. Cycles scatters more red, so calm them and use measured depths.
    calm = skin.nodes.new('ShaderNodeHueSaturation')
    calm.inputs['Saturation'].default_value, calm.inputs['Value'].default_value = saturation, 1.1
    skin.links.new(bsdf.inputs['Base Color'].links[0].from_socket, calm.inputs['Color'])
    skin.links.new(calm.outputs[0], bsdf.inputs['Base Color'])
    bsdf.inputs['Subsurface Scale'].default_value = .001
    bsdf.inputs['Subsurface Radius'].default_value = (3.67, 1.37, .68)
    bsdf.inputs['IOR'].default_value = 1.4
    rig = bpy.data.objects['RIG-einar']
    if pose:
        switch = rig.pose.bones['Properties']
        switch['ik_left_upperarm'] = switch['ik_right_upperarm'] = 0.
        rig.update_tag()
        bpy.context.view_layer.update()
        for bone, axis, angle in pose:
            turn(rig, bone, axis, angle)
    return rig


def turn(rig, bone, axis, degrees):
    """Turn one control round an axis of the figure, through the bone's own head."""
    b = rig.pose.bones[bone]
    at = Matrix.Translation(b.matrix.translation)
    b.matrix = at @ Matrix.Rotation(radians(degrees), 4, axis) @ at.inverted() @ b.matrix
    bpy.context.view_layer.update()
