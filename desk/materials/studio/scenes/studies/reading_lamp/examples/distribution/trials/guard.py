"""Dry comparison of the evaluated emitter against the installed Dressed mesh."""
from hashlib import sha256
from math import fsum
import bpy
import numpy as np
from scenes.studies.reading_lamp.examples.reflector import verify
from scenes.studies.reading_lamp.examples.reflector.parts import turn
from . import side


def surface(material):
    output = material.node_tree.nodes['Material Output']
    link, = output.inputs['Surface'].links
    bs = link.from_node
    assert bs.type == 'BSDF_PRINCIPLED'
    strength = bs.inputs['Emission Strength']
    assert not strength.is_linked
    return strength.default_value


def sample(root, stage):
    parts = turn.parts(root)
    bulb = parts['bulb']
    graph = bpy.context.evaluated_depsgraph_get()
    obj = bulb.evaluated_get(graph)
    source, guard = [slot.material for slot in obj.material_slots][:2]
    assert surface(source) == (18 if stage == 'night' else 0)
    assert surface(guard) == 0
    assert source.cycles.emission_sampling == 'NONE'
    opal = parts['globe.envelope'].material_slots[1].material.node_tree
    mix = opal.nodes['Material Output'].inputs['Surface'].links[0].from_node
    share = mix.inputs[0].links[0].from_node
    assert mix.type == 'MIX_SHADER' and share.operation == 'MULTIPLY_ADD'
    assert abs(share.inputs[1].default_value - .106) < 1e-6
    assert abs(share.inputs[2].default_value - (.56 - .053)) < 1e-6
    matrix = np.array(obj.matrix_world.to_3x3(), dtype='d')
    np.testing.assert_allclose(matrix.T @ matrix, np.eye(3), rtol=0, atol=1e-6)
    mesh = obj.to_mesh()
    try:
        ring = side.cylinder(mesh)
        mesh.calc_loop_triangles()
        a = verify.array
        xyz = a(mesh.vertices, 'co', 'f', 3)
        idx = a(mesh.polygons, 'material_index', 'i')
        triangles = a(mesh.loop_triangles, 'vertices', 'i', 3).reshape(-1, 3)
        faces = a(mesh.loop_triangles, 'polygon_index', 'i')
        coords = xyz.astype('d').reshape(-1, 3)[triangles]
        areas = np.linalg.norm(np.cross(coords[:, 1] - coords[:, 0], coords[:, 2] - coords[:, 0]), axis=1)/2
        area = np.bincount(faces, weights=areas, minlength=len(idx))
        h = sha256()
        for v in (xyz, a(mesh.loops, 'vertex_index', 'i'), a(mesh.edges, 'vertices', 'i', 2),
                  a(mesh.polygons, 'loop_start', 'i'), a(mesh.polygons, 'loop_total', 'i'),
                  a(mesh.polygons, 'use_smooth', '?'), a(mesh.edges, 'use_edge_sharp', '?'),
                  triangles, faces):
            h.update(v.tobytes())
        caps = [p.index for p in mesh.polygons if p.loop_total == 288 and idx[p.index] == 0]
        return dict(mesh=h.hexdigest(), ring=ring, indices=idx, area=area, caps=caps,
                    guard=guard.name, sampling=source.cycles.emission_sampling)
    finally:
        obj.to_mesh_clear()


def match(before, after, old, new):
    for i, label in ((0, 'fixture'), (1, 'power'), (2, 'ray'), (4, 'shaders')):
        assert before[i] == after[i], label
    assert len(before[3]) == len(after[3]) == len(before[4]) == 75
    assert sum(map(len, before[4].values())) == 138
    assert before[3].keys() == after[3].keys()
    for part, facts in before[3].items():
        other = after[3][part]
        if part == 'bulb':
            assert facts[:3] == other[:3] and facts[4] == other[4] and facts[3] != other[3]
        else:
            assert facts == other, part
    for key in ('mesh', 'ring', 'caps', 'guard', 'sampling'):
        assert old[key] == new[key], key
    np.testing.assert_array_equal(old['area'], new['area'])
    ring, a, b = old['ring'], old['indices'], new['indices']
    assert np.flatnonzero(a != b).tolist() == ring
    assert np.all(a[ring] == 1) and np.all(b[ring] == 0)
    assert np.count_nonzero(a == 0) == 289 and np.count_nonzero(b == 0) == 577
    cap, = old['caps']
    area = old['area']
    disk, original, strip, total = area[cap], fsum(area[a == 0]), fsum(area[ring]), fsum(area[b == 0])
    assert abs(total - original - strip) < 1e-8
    return dict(bulbMesh=old['mesh'], guard=old['guard'], sampling=old['sampling'],
                guardStrength=0, changed=len(ring), indicesSHA256=sha256(a.astype('<i4').tobytes()).hexdigest(),
                newIndicesSHA256=sha256(b.astype('<i4').tobytes()).hexdigest(),
                areaMm2=dict(cap=float(disk), bevel=float(original-disk), original=original,
                             side=strip, total=total), gainFraction=strip/original, sideFraction=strip/total)
