"""Stand an MPFB figure the way people stand: weight on one leg, shoulders against hips, soft hands.

The poses in the MakeHuman packs share the weight evenly and hold the arms away from the body, which reads as
a shop dummy. Here a stance is a few plain numbers. Arms and hands are directions in space, feet are places on
the floor, and the knees are solved. Metres and degrees, the figure faces -Y and its left is +X.
"""
from math import acos, cos, radians, sin

import bpy
from mathutils import Matrix, Vector

# shift: hips to the side, forward and down. hips: tilt round Y. Every other pair is (bone, axis, degrees).
# feet: sideways and forward from the middle, and how far the toes turn out. arm: upper arm, forearm, hand.
STANCES = {
    'easy': dict(
        shift=(-.045, 0, -.012), hips=4,
        turns=(('spine05', 'Y', -2), ('spine03', 'Y', -3), ('spine02', 'Z', 4), ('spine01', 'X', 2),
               ('neck01', 'Y', 1.5), ('neck01', 'Z', -4), ('head', 'Z', -8), ('head', 'X', -2)),
        feet=dict(R=(-.07, 0, 9), L=(.13, .07, 24)),
        arms=dict(R=((-.17, .04, -1), (-.10, -.24, -1), (.02, -.24, -1)), L=((.20, .07, -1), (.13, -.16, -1), (0, -.2, -1))),
        curl=(14, 22, 14)),
    'attentive': dict(
        shift=(.03, 0, -.008), hips=-3,
        turns=(('spine03', 'Y', 2.5), ('spine02', 'Z', -5), ('spine01', 'X', 3), ('neck01', 'X', 4), ('neck01', 'Z', 6),
               ('head', 'Z', 10), ('head', 'Y', 3)),
        feet=dict(R=(-.11, .09, 22), L=(.07, 0, 8)),
        arms=dict(R=((-.20, .02, -1), (.12, -.62, -.72), (.5, -.62, -.5)), L=((.15, .10, -1), (.05, -.22, -1), (-.02, -.15, -1))),
        curl=(20, 30, 18)),
    'walking': dict(
        shift=(-.015, -.02, -.03), hips=2,
        turns=(('root', 'X', 3), ('spine03', 'Z', -6), ('spine02', 'Z', -4), ('neck01', 'Z', 6), ('head', 'Z', 4)),
        feet=dict(R=(-.07, -.30, 5), L=(.07, .30, 8)), heel=dict(L=28),
        arms=dict(R=((-.14, .32, -1), (-.10, .12, -1), (-.04, .1, -1)), L=((.14, -.22, -1), (.08, -.55, -1), (0, -.5, -1))),
        curl=(16, 24, 14)),
}


def turn(rig, bone, axis, degrees):
    """Turn one bone round an axis of the figure, through the bone's own head."""
    _spin(rig, rig.pose.bones[bone], Matrix.Rotation(radians(degrees), 4, axis))


def _spin(rig, bone, by):
    at = Matrix.Translation(bone.matrix.translation)
    bone.matrix = at @ by @ at.inverted() @ bone.matrix
    bpy.context.view_layer.update()


def _aim(rig, name, end, way):
    """Turn a bone until the head of the bone `end` lies in a given direction."""
    bone = rig.pose.bones[name]
    _spin(rig, bone, (rig.pose.bones[end].head - bone.head).rotation_difference(Vector(way)).to_matrix().to_4x4())


def _leg(rig, side, place, out, heel, floor):
    """Bring the ankle to its place and let the knee bend forwards, over the toes."""
    bones = rig.pose.bones
    hip, knee, foot = bones['upperleg01.' + side], bones['lowerleg01.' + side], bones['foot.' + side]
    sign = 1 if side == 'L' else -1
    goal = Vector((place[0], floor[side].y + place[1], floor[side].z + .12 * sin(radians(heel))))
    a, b = (knee.head - hip.head).length, (foot.head - knee.head).length
    line = goal - hip.head
    reach = min(line.length, (a + b) * .9995)
    line = line.normalized()
    toes = Vector((sin(radians(out)) * sign, -cos(radians(out)), 0))
    bend = (toes - line * toes.dot(line)).normalized()
    angle = acos(max(-1, min(1, (a * a + reach * reach - b * b) / (2 * a * reach))))
    _aim(rig, hip.name, knee.name, line * cos(angle) + bend * sin(angle))
    _aim(rig, knee.name, foot.name, goal - knee.head)
    return toes


def stand(rig, name='easy', **changes):
    """Apply one stance to a rig in its rest pose. Seat the figure on the floor afterwards."""
    stance = {**STANCES[name], **changes}
    bones = rig.pose.bones
    bpy.context.view_layer.update()
    floor = {s: bones['foot.' + s].head.copy() for s in 'LR'}
    level = {s: bones['foot.' + s].matrix.to_3x3() for s in 'LR'}
    ahead = {s: _flat(bones[f'toe1-1.{s}'].head - bones['foot.' + s].head) for s in 'LR'}
    root = bones['root']
    root.matrix = Matrix.Translation(stance['shift']) @ root.matrix
    bpy.context.view_layer.update()
    turn(rig, 'root', 'Y', stance['hips'])
    # The trunk stays upright over tilted hips.
    turn(rig, 'spine05', 'Y', -stance['hips'])
    for step in stance['turns']:
        turn(rig, *step)
    for side in 'LR':
        x, y, out = stance['feet'][side]
        heel = stance.get('heel', {}).get(side, 0)
        toes = _leg(rig, side, (x, y), out, heel, floor)
        # Set the sole flat again, turned out by the given angle.
        foot = bones['foot.' + side]
        flat = ahead[side].rotation_difference(toes).to_matrix() @ level[side]
        if heel:
            flat = Matrix.Rotation(radians(heel), 3, Vector((0, 0, 1)).cross(toes)) @ flat
        now = foot.matrix.to_3x3()
        _spin(rig, foot, (flat @ now.inverted()).to_4x4())
        upper, fore, hand = stance['arms'][side]
        # Lowering an arm takes the collar bone and the shoulder blade along. Without this the shoulders stay square.
        turn(rig, 'clavicle.' + side, 'Y', stance.get('drop', 7) * (1 if side == 'L' else -1))
        turn(rig, 'shoulder01.' + side, 'Y', stance.get('drop', 7) * (1 if side == 'L' else -1))
        _aim(rig, 'upperarm01.' + side, 'lowerarm01.' + side, upper)
        _aim(rig, 'lowerarm01.' + side, 'wrist.' + side, fore)
        _aim(rig, 'wrist.' + side, 'finger3-1.' + side, hand)
        curl(rig, side, stance['curl'])
    return rig


def _flat(v):
    return Vector((v.x, v.y, 0)).normalized()


def curl(rig, side, angles):
    """Bend the four fingers, a little more towards the smallest one, and the thumb less."""
    bones = rig.pose.bones
    knuckles = (bones['finger2-1.' + side].head - bones['finger5-1.' + side].head).normalized()
    # The thumb lies on the palm's side of the fingers, so it tells which way a hand closes.
    reach = (bones['finger3-2.' + side].head - bones['finger3-1.' + side].head).normalized()
    palm = reach.cross(knuckles)
    thumb = bones['finger1-3.' + side].tail - bones['finger2-1.' + side].head
    way = 1 if palm.dot(thumb) > 0 else -1
    for finger in range(2, 6):
        for joint, angle in enumerate(angles, 1):
            bone = bones[f'finger{finger}-{joint}.{side}']
            along = (bone.tail - bone.head).normalized()
            hinge = along.cross(palm * way).normalized()
            _spin(rig, bone, Matrix.Rotation(radians(angle * (.7 + .15 * (finger - 2))), 4, hinge))
