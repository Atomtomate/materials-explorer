"""Verify mechanical fit and the reading beam in the actual combined room."""
from contextlib import ExitStack
from itertools import combinations
import json
from math import isclose, radians
from pathlib import Path
import subprocess
from unittest.mock import patch

import bpy
import numpy as np
from mathutils import Vector

from library.components.host_qa import bounds, bvh
from scenes.edition.render import TARGETS, replacements
from scenes.studies.reading_lamp.study import aim_light
from scenes.trial import build


def assemble(job):
    """Capture each builder's own objects, including unlabeled original props."""
    groups = {}

    def record(label, builder):
        def capture(materials):
            before = set(bpy.context.scene.objects)
            result = builder(materials)
            # Steam is the transparent domain of a volumetric shader.
            groups[label] = [o for o in bpy.context.scene.objects if o not in before
                             and o.type in ('MESH', 'CURVE') and o.name != 'Steam']
            assert groups[label], label
            return result
        return capture

    subjects = {**TARGETS, 'tea': ('reading', 'cup'), 'loupe': ('reading', 'optics')}
    with replacements(list(TARGETS), build), ExitStack() as stack:
        for label, (owner, field) in subjects.items():
            module = getattr(build, owner)
            stack.enter_context(patch.object(module, field, record(label, getattr(module, field))))
        scene, materials = build.prepare(job)
    build.lighting.build(materials, job)
    bpy.context.view_layer.update()
    return scene, materials, groups


def fit(groups):
    """Reject disjoint world boxes first, then test actual evaluated surfaces."""
    graph = bpy.context.evaluated_depsgraph_get()
    boxes, trees = {}, {}
    for label, objects in groups.items():
        boxes[label] = np.asarray([bounds(o.evaluated_get(graph)) for o in objects])

    def tree(obj):
        if obj not in trees:
            trees[obj] = bvh(obj.evaluated_get(graph))
        return trees[obj]

    tested = candidates = 0
    for a, b in combinations(groups, 2):
        x, y = boxes[a][:, None], boxes[b][None, :]
        matches = ((x[:, :, 0] <= y[:, :, 1]) & (y[:, :, 0] <= x[:, :, 1])).all(axis=-1)
        tested += matches.size
        for i, j in np.argwhere(matches):
            candidates += 1
            u, v = groups[a][i], groups[b][j]
            overlap = tree(u).overlap(tree(v))
            assert not overlap, (a, u.name, b, v.name, len(overlap), 'intersecting polygon pairs')
    print(f'{tested} cross-object pairs, {candidates} mesh comparisons, no surface crossings')


def emission(scene, materials, pieces, rig):
    source = scene.objects['Reading lamp']
    assert source.data.type == 'AREA'
    assert isclose(source.data.energy, rig['power'], rel_tol=1e-6)
    assert (source.data.energy > 0) == rig['on']
    values = {}
    for slot, part, gain in [('bulb', 'bulb', 1), ('lining', 'shade', .118)]:
        obj, = [o for o in pieces if o.get('partId') == part]
        mat = materials[slot]
        assert any(obj.data.materials[f.material_index] == mat for f in obj.data.polygons), part
        value = mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value
        assert isclose(value, rig['emission'] * gain, rel_tol=1e-6) and (value > 0) == rig['on']
        values[slot] = round(value, 5)
    print('Lamp', 'on' if rig['on'] else 'off', 'area power', source.data.energy, 'emission', values)
    return source


def beam(scene, source, groups):
    """The first world surface hit by the actual area light must be a printed leaf."""
    root, = [o for o in scene.objects if o.get('componentId') == 'nocturne.reading-lamp@1']
    joint, = [o for o in root.children if o.get('jointId') == 'arm']
    # The tipped guard also carries ink. A hit on it would obscure the page.
    pages = {'sheet.left', 'sheet.right'}
    leaves = {o.name: o.get('partId') for o in groups['atlas']
              if o.get('slotId') == 'print' and o.get('partId') in pages}
    assert len(leaves) == 2 and set(leaves.values()) == pages
    reached = set()
    for angle in (0, -12, 12):
        if angle:
            joint.rotation_euler.z = radians(angle)
            aim_light(root, source)
            bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        pose = source.evaluated_get(graph).matrix_world
        direction = (pose.to_3x3() @ Vector((0, 0, -1))).normalized()
        hit, point, normal, _, obj, _ = scene.ray_cast(graph, pose.translation, direction)
        assert hit and obj.name in leaves, (angle, obj and obj.name, 'beam misses or is blocked')
        assert normal.dot(direction) < 0, (angle, 'beam reached underside')
        reached.add(leaves[obj.name])
        print(f'{angle:+}° first hit {obj.name} ({leaves[obj.name]}) at',
              tuple(round(n, 3) for n in point), 'mm')
    assert reached == set(leaves.values()), 'The arm no longer reaches both leaves'


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    js = """const m=require('./scenes/model.js');
    console.log(JSON.stringify(['off','on'].map(lamp=>m.resolve(m.create('00:00',lamp)).rig)))"""
    rigs = json.loads(subprocess.check_output(['node', '-e', js], cwd=Path(__file__).resolve().parents[3]))
    assert [r['reading']['on'] for r in rigs] == [False, True]
    assert {k: v for k, v in rigs[0].items() if k != 'reading'} == {
        k: v for k, v in rigs[1].items() if k != 'reading'}
    reference = None
    for rig in rigs:
        scene, materials, groups = assemble({'rig': rig, 'width': 1664, 'samples': 28})
        fixed = build.evidence.measure(scene)
        light = emission(scene, materials, groups['reading-lamp'], rig['reading'])
        if reference is None:
            reference = fixed
        else:
            assert fixed == reference, 'Lamp state changed geometry or framing'
            print('Combined room', fixed['geometrySHA256'], 'maximum desk gap',
                  max(c['maxAbsGapMm'] for c in fixed['contacts'].values()), 'mm, lamp to saucer',
                  fixed['lampSaucerClearanceMm'], 'mm')
            fit(groups)
            beam(scene, light, groups)


if __name__ == '__main__':
    main()
