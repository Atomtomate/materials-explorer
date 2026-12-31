"""Fit a finished garment that was made for someone else onto an MPFB figure.

MakeHuman clothes follow the body but hang like tubes. Garments drawn in a tailoring program have real
folds, seams and period cuts, but no skeleton and other proportions. wear() raises the figure's arms to
the garment's own arm line, matches the garment to the body height by height, lifts it off whatever is
worn beneath, borrows the skin weights and takes the result back to the rest pose. Pose afterwards.
Metres, Z up, the figure faces -Y and its left is +X.
"""
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

from . import person
from .setup import CAST

SKIN = 13380  # the base mesh keeps its fitting helpers after this vertex
# sleeve: from where to where, in the garment's own metres from the middle, the arm line is read.
# tuck: a part whose lower edge goes under another part. gap: metres above what lies beneath.
# slim: how far it may be taken in. A coat keeps its own waist, a dress follows the wearer's.
GARMENTS = {
    'working_dress': dict(folder='victorian-working-dress', skip='lambert', sleeve=(.22, .62), tuck=('Definitive', 'Faldaa'), gap=.006,
                          credit="'Dress of a poor woman - Victorian era' by tijerin_art, CC BY 4.0, refitted"),
    'frock_coat': dict(folder='frock-coat-1830s', unit=.01, sleeve=(.36, .54), gap=.005, cuff=.02, slim=1.,
                       credit="'1830s Frock Coat (Unbuttoned)' by digitaldressmaker, CC BY 4.0, refitted"),
}


def _read(mesh):
    at = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get('co', at)
    return at.reshape(-1, 3).astype(float)


def _write(mesh, at):
    mesh.vertices.foreach_set('co', at.astype(np.float32).ravel())
    mesh.update()


def _load(garment):
    """The garment's meshes in world metres, without the maker's dress dummy."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(next((CAST / garment['folder']).glob('*.glb'))))
    bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in before]
    parts = []
    for o in new:
        if o.type == 'MESH' and not (garment.get('skip') and o.material_slots[0].material.name.startswith(garment['skip'])):
            at = Matrix.Scale(garment.get('unit', 1.), 4) @ o.matrix_world
            o.parent = None
            o.matrix_world = Matrix()
            o.data.transform(at)
            parts.append(o)
    for o in new:
        if o not in parts:
            bpy.data.objects.remove(o)
    for o in parts:
        # glTF splits the mesh along texture seams. Welded, it moves as one piece of cloth.
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.remove_doubles(threshold=1e-5)
        bpy.ops.object.mode_set(mode='OBJECT')
        o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return parts


class _Cloth:
    """One part of a garment, with smoothing over its own mesh."""

    def __init__(self, obj):
        self.obj, self.at = obj, _read(obj.data)
        self.edges = np.array([e.vertices[:] for e in obj.data.edges])
        self.links = np.maximum(np.bincount(self.edges.ravel(), minlength=len(self.at)), 1)
        self.arm = np.zeros(len(self.at), bool)

    def soften(self, value, rounds):
        a, b = self.edges.T
        for _ in range(rounds):
            near = np.stack([np.bincount(a, c[b], len(value)) + np.bincount(b, c[a], len(value)) for c in value.T], 1)
            value = .5 * value + .5 * near / self.links[:, None]
        return value

    def push(self, by, rounds=8):
        """Move by at least `by`, and let the cloth around it follow."""
        soft = self.soften(by, rounds)
        self.at += np.where((np.linalg.norm(by, axis=1) > np.linalg.norm(soft, axis=1))[:, None], by, soft)

    def tree(self):
        return BVHTree.FromPolygons([Vector(p) for p in self.at], [tuple(p.vertices) for p in self.obj.data.polygons])


def _ramp(x, a, b):
    return np.clip((x - a) / (b - a), 0, 1)


def _centre(points, axes):
    p = points @ axes.T
    return (p.min(0) + p.max(0)) / 2


def _slice(points, z, wide, thick=.02):
    """Half width, middle and half depth of a horizontal slice."""
    p = points[(np.abs(points[:, 2] - z) < thick) & (np.abs(points[:, 0]) < wide)]
    if len(p) < 7:
        return None
    return np.abs(p[:, 0]).max(), (p[:, 1].min() + p[:, 1].max()) / 2, np.ptp(p[:, 1]) / 2


def wear(parts, name):
    """Put one garment on a built figure that is still in its rest pose. Returns the new objects."""
    garment, body, rig = GARMENTS[name], parts['body'], parts['rig']
    cloth = [_Cloth(o) for o in _load(garment)]
    # The line of the garment's own arm, read from the parts that have sleeves.
    low, high = garment['sleeve']
    for c in cloth:
        c.sleeved = c.at[:, 0].max() > high
    arms = np.concatenate([c.at for c in cloth if c.sleeved])
    line = np.array([(x, *arms[np.abs(arms[:, 0] - x) < .015][:, 1:].mean(0)) for x in np.arange(low, high, .04)])
    along = (line[-1] - line[0]) / np.linalg.norm(line[-1] - line[0])
    # Raise the figure's arms to it.
    bpy.context.view_layer.update()
    for side, sign in (('L', 1), ('R', -1)):
        arm, wrist = rig.pose.bones['upperarm01.' + side], rig.pose.bones['wrist.' + side]
        turn = (wrist.head - arm.head).rotation_difference(Vector(along * [sign, 1, 1]))
        at = Matrix.Translation(arm.head)
        arm.matrix = at @ turn.to_matrix().to_4x4() @ at.inverted() @ arm.matrix
        bpy.context.view_layer.update()
    world = rig.matrix_world
    spot = {b.name: np.array(world @ b.head) for b in rig.pose.bones}
    moves = {b.name: np.array(world @ b.matrix @ b.bone.matrix_local.inverted() @ world.inverted()) for b in rig.pose.bones}
    paused = [m for m in body.modifiers if m.type in ('MASK', 'SUBSURF', 'DISPLACE') and m.show_viewport]
    for m in paused:
        m.show_viewport = False
    bpy.context.view_layer.update()
    skin = person.points(body)[:SKIN].astype(float)
    for m in paused:
        m.show_viewport = True
    under = [o for o in parts['clothes'] if person.points(o)[:, 2].max() > .6]
    worn = np.concatenate([skin, *(person.points(o) for o in under)])
    layers = [person.surface(o) for o in under]
    names = [b.name for b in rig.data.bones]
    weight = _weights(body, names)
    # A cuff reaches over the hand. If it followed the nearest finger it would be torn into spikes.
    hand = weight[:, [n.startswith(('finger', 'metacarpal')) for n in names]].sum(1) > .3
    faces = [tuple(p.vertices) for p in body.data.polygons if max(p.vertices) < SKIN]
    flesh = BVHTree.FromPolygons([Vector(p) for p in skin], [f for f in faces if not hand[list(f)].any()])

    # Size by the height of the shoulder joint, then place front to back.
    shoulder, wrist, hip = spot['upperarm01.L'], spot['wrist.L'], spot['upperleg01.L'][2]
    own = line[0] + along * ((shoulder[0] - line[0][0]) / along[0])
    scale = shoulder[2] / own[2]
    for c in cloth:
        c.at *= scale
        c.at[:, 1] += shoulder[1] - own[1] * scale
    every = np.concatenate([c.at for c in cloth])
    # Match half width, middle and half depth, one height after another, from the hips to the armpit.
    rows = []
    for z in np.linspace(hip - .02, shoulder[2] - .07, 12):
        wide = .32 if z < shoulder[2] - .28 else shoulder[0] - .01
        mine, theirs = _slice(worn, z, wide), _slice(every, z, wide)
        if mine and theirs:
            rows.append((z, *mine, *theirs))
    rows = np.array(rows)
    ease = .008 + garment['gap']
    slim = garment.get('slim', .8)
    for c in cloth:
        w0, y0, d0, w1, y1, d1 = (np.interp(c.at[:, 2], rows[:, 0], rows[:, k]) for k in range(1, 7))
        torso = 1 - _ramp(np.abs(c.at[:, 0]), shoulder[0] - .02, shoulder[0] + .03) * (c.at[:, 2] > shoulder[2] - .3)
        # Below the hips the garment keeps its own fall, only as much wider as it is at the hip.
        fall = _ramp(c.at[:, 2], hip - .02, hip + .08)
        hang = np.clip((rows[0, 1] + ease) / rows[0, 4], 1., 1.12)
        across = fall * np.clip((w0 + ease) / w1, slim, 1.3) + (1 - fall) * hang
        deep = fall * np.clip((d0 + ease) / d1, slim, 1.35) + (1 - fall) * hang
        c.at[:, 0] *= 1 + (across - 1) * torso
        c.at[:, 1] += (y0 + (c.at[:, 1] - y1) * deep - c.at[:, 1]) * torso
        for sign in (1, -1) if c.sleeved else ():
            _sleeve(c, sign, skin, shoulder, wrist, garment.get('cuff', .005))
    for c in cloth:
        _lift(c, flesh, layers, garment['gap'])
    if 'tuck' in garment:
        inner, outer = (next(c for c in cloth if key in c.obj.name) for key in garment['tuck'])
        _tuck(inner, outer)
    tree = KDTree(int((~hand).sum()))
    for i in np.flatnonzero(~hand):
        tree.insert(skin[i], i)
    tree.balance()
    turns = np.stack([moves[n] for n in names])
    for c in cloth:
        w = np.zeros((len(c.at), len(names)))
        for i, p in enumerate(c.at):
            for _, j, d in tree.find_n(p, 8):
                w[i] += weight[j] / (d + .004) ** 2
        w /= w.sum(1, keepdims=True)
        # Cloth below the waist hangs from the hips. Copied leg weights would tear it apart at the first step.
        # A raised arm ends at the height of the hips, so the cuffs are left out.
        hang = (1 - _ramp(c.at[:, 2], hip, hip + .14)) * ~c.arm
        w *= 1 - hang[:, None]
        w[:, names.index('root')] += hang
        w = c.soften(w, 6)
        w /= w.sum(1, keepdims=True)
        back = np.linalg.inv(np.einsum('vb,bij->vij', w, turns))
        _write(c.obj.data, np.einsum('vij,vj->vi', back[:, :3, :3], c.at) + back[:, :3, 3])
        for j in np.flatnonzero(w.max(0) > .002):
            group = c.obj.vertex_groups.new(name=names[j])
            for i in np.flatnonzero(w[:, j] > .002):
                group.add([int(i)], float(w[i, j]), 'REPLACE')
        bend = c.obj.modifiers.new('Armature', 'ARMATURE')
        bend.object = rig
        c.obj.parent, c.obj.matrix_parent_inverse = rig, rig.matrix_world.inverted()
    for b in rig.pose.bones:
        b.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    made = [c.obj for c in cloth]
    for inner in under:
        person.cover(inner, made)
    parts['clothes'] += made
    parts.setdefault('credits', []).append(garment['credit'])
    return made


def _sleeve(cloth, sign, skin, shoulder, wrist, cuff):
    """Slide a sleeve along the arm until its cuff meets the wrist, and centre it on the arm."""
    flip = np.array([sign, 1, 1])
    start, way = shoulder * flip, (wrist - shoulder) * flip
    length = np.linalg.norm(way)
    way = way / length
    side = np.cross(way, [0, 1, 0])
    side /= np.linalg.norm(side)
    axes = np.stack([side, np.cross(way, side)])
    # A coat's hem can be as wide as its sleeves begin, so only cloth near the arm counts.
    away = np.linalg.norm(cloth.at - start - np.outer((cloth.at - start) @ way, way), axis=1)
    # Further out there is nothing but sleeve. A curved one would lose half of its cuff to the limit.
    out = cloth.at[:, 0] * sign - shoulder[0]
    mine = (out > .02) & ((away < .15) | (out > .2))
    if mine.sum() < 20:
        return
    cloth.arm |= mine & ((cloth.at - start) @ way > .16)
    far = (cloth.at[mine] - start) @ way
    cloth.at[mine] += np.outer(far * ((length + cuff) / np.percentile(far, 99.5) - 1) * _ramp(far, 0, .1), way)
    far = (cloth.at[mine] - start) @ way
    reach = (skin - start) @ way
    arm = np.linalg.norm(skin - start - np.outer(reach, way), axis=1) < .1
    stations, shift = [], []
    for u in np.arange(.08, length, .03):
        a, b = skin[arm & (np.abs(reach - u) < .02)], cloth.at[mine][np.abs(far - u) < .02]
        if len(a) > 5 and len(b) > 5:
            stations.append(u)
            shift.append(_centre(a, axes) - _centre(b, axes))
    # One gentle curve through all stations. Joining them point by point would crumple the sleeve.
    curve = np.polyfit(stations, np.array(shift), 2)
    move = np.stack([np.polyval(curve[:, k], np.clip(far, stations[0], stations[-1])) for k in (0, 1)], 1) @ axes
    cloth.at[mine] += move * _ramp(far, .04, .2)[:, None]


def _lift(cloth, flesh, layers, gap, rounds=3, reach=.09):
    """Raise the cloth off the skin and off every layer worn beneath it."""
    for _ in range(rounds):
        amount, way = np.zeros(len(cloth.at)), np.zeros_like(cloth.at)
        for i, p in enumerate(cloth.at):
            near, out, _, distance = flesh.find_nearest(p, reach)
            if near is None:
                continue
            need = gap
            for layer in layers:
                start = near + out * .0005
                # A jacket has a lining, pockets and lapels, so look for its outermost sheet.
                while (hit := layer.ray_cast(start, out, .05))[0] is not None:
                    need = max(need, (hit[0] - near).length + gap)
                    start = hit[0] + out * .0005
            height = (Vector(p) - near).dot(out)
            way[i] = out
            if height < need and (distance < .03 or height > 0 and need > gap):
                amount[i] = need - height
        # A button strip or a lapel is two sheets. They have to move together, or the lower one comes through.
        tree = KDTree(len(cloth.at))
        for i, p in enumerate(cloth.at):
            tree.insert(p, i)
        tree.balance()
        both = amount.copy()
        for i in np.flatnonzero(amount > 1e-4):
            for _, j, _ in tree.find_range(cloth.at[i], .014):
                both[j] = max(both[j], amount[i])
        cloth.push(way * both[:, None])


def _tuck(inner, outer, under=.004):
    """Hold the lower edge of a blouse inside the waistband."""
    top = np.percentile(outer.at[:, 2], 99.8)
    band = outer.tree()
    for _ in range(2):
        by = np.zeros_like(inner.at)
        for i in np.flatnonzero(inner.at[:, 2] < top + .003):
            near, out, _, distance = band.find_nearest(inner.at[i], .08)
            if near is None:
                continue
            # The middle of the body decides which way is in, because the cloth may be wound either way.
            level = np.abs(outer.at[:, 2] - near.z) < .03
            inward = Vector((*(outer.at[level][:, :2].mean(0) - near[:2]), 0)).normalized()
            depth = (Vector(inner.at[i]) - near).dot(inward)
            if depth < under:
                by[i] = np.array(inward) * (under - depth)
        inner.push(by, 3)


def _weights(body, names):
    place = {n: i for i, n in enumerate(names)}
    groups = {g.index: place[g.name] for g in body.vertex_groups if g.name in place}
    w = np.zeros((SKIN, len(names)))
    for v in body.data.vertices[:SKIN]:
        for g in v.groups:
            if g.group in groups:
                w[v.index, groups[g.group]] = g.weight
    return w / np.maximum(w.sum(1, keepdims=True), 1e-9)


def dye(obj, saturation=.35, value=.8, tint=(1, 1, 1)):
    """Mute or tint a garment and keep the wear that is painted into its colour map."""
    for slot in obj.material_slots:
        tree = slot.material.node_tree
        bsdf = next((n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bsdf or not bsdf.inputs['Base Color'].links or tree.nodes.get('Dye'):
            continue
        link = bsdf.inputs['Base Color'].links[0].from_socket
        calm, mix = tree.nodes.new('ShaderNodeHueSaturation'), tree.nodes.new('ShaderNodeMixRGB')
        calm.name = 'Dye'
        calm.inputs['Saturation'].default_value, calm.inputs['Value'].default_value = saturation, value
        mix.blend_type, mix.inputs['Fac'].default_value = 'MULTIPLY', 1
        mix.inputs['Color2'].default_value = (*tint, 1)
        tree.links.new(link, calm.inputs['Color'])
        tree.links.new(calm.outputs[0], mix.inputs['Color1'])
        tree.links.new(mix.outputs[0], bsdf.inputs['Base Color'])
