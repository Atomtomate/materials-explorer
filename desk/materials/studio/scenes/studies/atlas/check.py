"""Rebuild one change at a time in Blender. No rendering, disk assets or host edits."""
from hashlib import sha256
from itertools import product
import json

import bpy
import numpy as np

from library.components.test_gauge import coordinates, transformed
from scenes.trial import workshop
from . import plates, study


def controls():
    values = set()
    for selected in product(*study.OPTIONS.values()):
        inputs = dict(zip(study.OPTIONS, selected))
        values.add(json.dumps(study.resolve(inputs), sort_keys=True))
    assert len(values) == 256
    for bad in [2, False, [], 'gilt', {'lamp': False}, {'gatherings': 12.0},
                {'gatherings': True}, {'gatherings': '20'}, {'plate': []},
                {'plate': None}, {'paper': {}}, {'cover': 'blue'}, {'tooling': 12},
                {'route': 'loose'}]:
        try:
            study.resolve(bad)
        except ValueError:
            continue
        raise AssertionError(bad)
    assert study.DEFAULTS == study.resolve() == study.resolve({})
    print(len(values), 'settings combinations, 14 invalid inputs rejected')


def original():
    hashes = set()
    for side, plate, detail in product((-1, 1), study.OPTIONS['plate'], study.OPTIONS['detail']):
        def ink():
            image = plates.make(side, plate, detail)
            assert image.mode == 'RGB' and image.size == (2088, 3432)
            a = np.asarray(image)
            # At least 8 mm of empty stock at all edges, 18 mm at the fold.
            assert min(a[:96].min(), a[-96:].min(), a[:, :96].min(), a[:, -96:].min()) == 255
            assert (a[:, -216:] if side == -1 else a[:, :216]).min() == 255
            return sha256(a.tobytes()).hexdigest()
        key = ink()
        assert key == ink()
        hashes.add(key)
    assert len(hashes) == 8
    print('Eight distinct, repeatable 2088 × 3432 plates, 18 mm clear inside')


def geometry(obj, inverse):
    data = obj.to_mesh()
    try:
        xyz = transformed(coordinates(data), inverse @ obj.matrix_world)
        assert np.isfinite(xyz).all() and len(xyz)
        h = sha256(xyz.astype('<f4').tobytes())
        for elems, key in [(data.loops, 'vertex_index'), (data.polygons, 'loop_start'),
                           (data.polygons, 'material_index')]:
            values = np.empty(len(elems), dtype='i')
            elems.foreach_get(key, values)
            h.update(values.tobytes())
        if data.uv_layers.active:
            uv = np.empty(2*len(data.loops), dtype='f')
            data.uv_layers.active.data.foreach_get('uv', uv)
            h.update(uv.tobytes())
        if attr := data.attributes.get('Pulp'):
            vals = np.empty(len(attr.data), dtype='f')
            attr.data.foreach_get('value', vals)
            h.update(vals.tobytes())
        return h.hexdigest(), xyz.min(axis=0), xyz.max(axis=0)
    finally:
        obj.to_mesh_clear()


def host(m):
    # Existing bindings, links and unconnected shader values, including color vectors.
    def value(inp):
        v = getattr(inp, 'default_value', None)
        return tuple(v) if hasattr(v, '__iter__') else str(v)
    return {k: (mat.name, tuple((n.name, tuple(map(value, n.inputs))) for n in mat.node_tree.nodes),
                tuple((l.from_node.name, l.to_node.name) for l in mat.node_tree.links))
            for k, mat in m.items()}


def build(patch):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = workshop.materials()
    before = host(m)
    with workshop.section('04 · Atlas'):
        root = study.build(m, patch) if patch is not None else study.build(m)
    assert before == host(m)
    assert json.loads(root['settings']) == study.resolve(patch)
    graph = bpy.context.evaluated_depsgraph_get()
    assert len(root.children) == len(bpy.context.scene.objects) - 1
    ids, shapes, bounds = {}, {}, {}
    for obj in root.children:
        key = obj['partId']
        assert key not in ids and obj.active_material
        ids[key] = obj['slotId']
        h, lo, hi = geometry(obj.evaluated_get(graph), root.matrix_world.inverted())
        shapes[key] = h
        bounds[key] = (lo, hi)
        if key.startswith('board.'):
            # The 34 mm central span is a flexible leather spine.
            np.testing.assert_allclose(hi-lo, (167, 9, 302), atol=.0001)
            assert abs(max(abs(lo[0]),abs(hi[0]))-184)<.0001
        if key.startswith('sheet.'):
            maps = {n.image.colorspace_settings.name:n.image for n in obj.active_material.node_tree.nodes
                    if n.type == 'TEX_IMAGE'}
            assert list(maps['sRGB'].size) == [2088, 3432]
            assert list(maps['Non-Color'].size) == [1044, 1716]
            assert all(img.packed_file for img in maps.values())
    def envelope(entries):
        return np.array([np.min([a for a, _ in entries], axis=0), np.max([b for _, b in entries], axis=0)])
    # A pressed foil motif sits 0.1 mm proud of the fore-edge when enabled.
    fixed = [item for k,item in bounds.items()
             if k not in ('paper.guard','ribbon.marker','selvages') and not k.startswith('tooling.')]
    return ids, shapes, envelope(fixed), envelope(bounds.values())


def independence():
    ids, base, fixed, box = build(None)
    changes = {'tooling': {'tooling.left', 'tooling.right'},
               'gatherings': {'edges.left', 'edges.right'},
               'route': {'ribbon.marker', 'paper.guard','selvages'}}
    for field, (_, choice) in study.OPTIONS.items():
        new, shapes, rigid, limit = build({field: choice})
        np.testing.assert_allclose(rigid, fixed, atol=.0001)
        if field == 'route':
            assert new == {k:v for k,v in ids.items() if k != 'paper.guard'}
            print('Envelope with exposed tail', limit.round(4).tolist())
            np.testing.assert_allclose(limit, box, atol=2)
        else:
            assert ids == new
            np.testing.assert_allclose(limit, box, atol=.0001)
        delta = {key for key, h in base.items() if shapes.get(key) != h}
        assert delta == changes.get(field, set()), (field, delta)
        print(field, sorted(delta))
    assert build(study.DEFAULTS)[:2] == (ids, base)
    print(len(ids)-1, 'stable parts and one guard, replay matched. Bounds in mm', box.round(4).tolist())
    print('Bound volume without marker and guard',fixed.round(4).tolist())


if __name__ == '__main__':
    controls()
    original()
    independence()
