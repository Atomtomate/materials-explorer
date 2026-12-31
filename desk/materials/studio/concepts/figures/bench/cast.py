"""Finished people: photogrammetry scans in a fixed pose, and Einar, a film character with a rig.

Both are optional downloads: python -B -m concepts.figures.bench.setup --add scans einar
A scan shows a real person. Use it only as a private reference to judge skin, cloth and stance.
Never commit, publish or share a picture of one.
"""
from math import radians
import re

import bpy
import numpy as np
from mathutils import Matrix, Vector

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


# Weight on his right leg, hips and shoulders tilted against each other, arms hanging. A straight-legged
# figure with level shoulders reads as a mannequin. Each step is (control, axis of the figure, degrees)
# or (control, move in metres), in this order.
STANCE = (
    ('MSTR-Spine_Torso', (-.045, .005, -.016)), ('MSTR-Spine_Torso', 'Z', -4), ('MSTR-Spine_Hips', 'Y', 5),
    ('MSTR-Spine_Chest', 'Y', -2.5), ('MSTR-Spine_Chest', 'X', 3), ('MSTR-Spine_Chest', 'Z', 3),
    ('IK-MSTR-Foot.R', 'Z', -9), ('IK-MSTR-Foot.L', (.05, -.10, 0)), ('IK-MSTR-Foot.L', 'Z', 20),
    ('FK-Neck', 'X', 4), ('FK-Neck', 'Z', -4), ('FK-Head', 'X', -3), ('FK-Head', 'Z', -7), ('FK-Head', 'Y', 3),
    ('FK-UpperArm.R', 'Y', -76), ('FK-UpperArm.R', 'X', 4), ('FK-Forearm.R', 'X', -24), ('FK-Wrist.R', 'X', 6),
    ('FK-UpperArm.L', 'Y', 80), ('FK-UpperArm.L', 'X', 8), ('FK-Forearm.L', 'X', -34))
# Degrees of curl at the three joints of each finger. His brass left hand has no ring finger.
CURL = {'Index.R': (8, 14, 8), 'Middle.R': (14, 20, 10), 'Ring.R': (20, 24, 12), 'Pinky.R': (24, 24, 12),
        'Index.L': (14, 24, 14), 'Middle.L': (20, 30, 16), 'Pinky.L': (26, 32, 18)}


def einar(pose=STANCE, look=(-1.4, -5, 1.45), calm_face=.35, blood=False, saturation=.75):
    """Append Einar into the open scene and correct him for Cycles. Returns his rig.

    look: the point both eyes are turned to, usually the camera. calm_face: how much of his mild
    stored smile replaces the scowl he is delivered with.
    """
    source = CAST / 'einar' / 'einar_release_v1.blend'
    with bpy.data.libraries.load(str(source)) as (_, wanted):
        wanted.collections = ['CH-einar']
        wanted.actions = ['Face_default', 'Face_content']
    whole = bpy.data.collections['CH-einar']
    bpy.context.scene.collection.children.link(whole)
    for layer in _layers(bpy.context.view_layer.layer_collection):
        # A collection left out of the view layer still drives the rest of the character.
        # His blowpipe dart would lie on the ground between his boots.
        if layer.name == 'PR-blow_dart' or layer.name == 'einar.shading.blood' and not blood:
            layer.exclude = True
    # The colours were balanced for EEVEE. Cycles scatters more red, so calm them and use measured depths.
    # His fingers have a material of their own and would stay orange.
    for name, value in (('einar.skin', 1.1), ('einar.skin.fingers', 1.)):
        skin = bpy.data.materials[name].node_tree
        bsdf, calm = skin.nodes['Principled BSDF.001'], skin.nodes.new('ShaderNodeHueSaturation')
        calm.inputs['Saturation'].default_value, calm.inputs['Value'].default_value = saturation, value
        skin.links.new(bsdf.inputs['Base Color'].links[0].from_socket, calm.inputs['Color'])
        skin.links.new(calm.outputs[0], bsdf.inputs['Base Color'])
        bsdf.inputs['Subsurface Scale'].default_value = .001
        bsdf.inputs['Subsurface Radius'].default_value = (3.67, 1.37, .68)
        bsdf.inputs['IOR'].default_value = 1.4
    rig = bpy.data.objects['RIG-einar']
    # Twelve of the rig's mouth drivers name a control that has no side, so they never move.
    for curve in rig.animation_data.drivers:
        if 'constraints["' in curve.data_path:
            side = curve.data_path.split('constraints["')[1].split('"]')[0][-1]
            for target in (t for v in curve.driver.variables for t in v.targets):
                if target.bone_target == 'ACT-Mouth_Corner':
                    target.bone_target += '.' + side
    if pose:
        switch = rig.pose.bones['Properties']
        for name in ('ik_left_upperarm', 'ik_right_upperarm', 'ik_stretch_left_thigh', 'ik_stretch_right_thigh'):
            switch[name] = 0.
        rig.update_tag()
        bpy.context.view_layer.update()
        for step in pose:
            (move if len(step) == 2 else turn)(rig, *step)
        for finger, angles in CURL.items():
            name, side = finger.split('.')
            for i, angle in enumerate(angles, 1):
                bone = rig.pose.bones[f'FK-Finger_{name}{i}.{side}']
                bone.rotation_mode, bone.rotation_euler = 'XYZ', (radians(angle), 0, 0)
    if calm_face:
        for action, amount in (('Face_default', 1.), ('Face_content', calm_face)):
            expression(rig, action, amount)
        # Lift the brow by a few millimetres, or it hides his eyes from a camera at eye level.
        for name, lift in (('Mid', .006), ('Inner.L', .004), ('Inner.R', .004)):
            rig.pose.bones['ACT-Eyebrow_' + name].location.y = lift
    if look:
        gaze(rig, look)
    return rig


def expression(rig, action, amount=1.):
    """Set the face to a stored one-frame expression, or part of the way to it. The gaze is left alone."""
    action = bpy.data.actions[action]
    frame = action.frame_range[0]
    for curve in action.layers[0].strips[0].channelbags[0].fcurves:
        found = re.match(r'pose\.bones\["(.+?)"\]\.(location|rotation_euler|scale)$', curve.data_path)
        if not found or found[1] not in rig.pose.bones or 'Eye' in found[1] and found[1].startswith(('MSTR-TGT', 'TGT', 'CTR')):
            continue
        rest = float(found[2] == 'scale')
        value = rest + amount * (curve.evaluate(frame) - rest)
        getattr(rig.pose.bones[found[1]], found[2])[curve.array_index] = value
    bpy.context.view_layer.update()


def gaze(rig, point, rounds=4):
    """Turn both eyes to one point. The rig's own controls leave his left eye about 5 degrees too far out,
    so the direction is measured from each pupil. Returns the last miss in millimetres."""
    point = Vector(point)
    for turned in range(rounds + 1):
        graph, miss = bpy.context.evaluated_depsgraph_get(), []
        for side in 'LR':
            ball = bpy.data.objects['GEO-eye.' + side].evaluated_get(graph)
            pupil = [ball.matrix_world @ ball.data.vertices[i].co for f in ball.data.polygons if f.material_index == 0
                     for i in f.vertices]
            middle = rig.pose.bones['DEF-Eye.' + side].head.copy()
            axis = (sum(pupil, Vector()) / len(pupil) - middle).normalized()
            miss.append(((point - middle).cross(axis)).length * 1000)
            if turned < rounds:
                control = rig.pose.bones['TGT-Eye.' + side]
                goal = control.matrix.copy()
                goal.translation = middle + axis.rotation_difference(point - middle) @ (goal.translation - middle)
                control.matrix = goal
        bpy.context.view_layer.update()
    return max(miss)


def move(rig, bone, by):
    b = rig.pose.bones[bone]
    b.matrix = Matrix.Translation(by) @ b.matrix
    bpy.context.view_layer.update()


def turn(rig, bone, axis, degrees):
    """Turn one control round an axis of the figure, through the bone's own head."""
    b = rig.pose.bones[bone]
    at = Matrix.Translation(b.matrix.translation)
    b.matrix = at @ Matrix.Rotation(radians(degrees), 4, axis) @ at.inverted() @ b.matrix
    bpy.context.view_layer.update()
