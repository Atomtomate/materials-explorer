r"""Bake the original or revised observatory's first-surface map without rendering.

From desk/materials/studio with the Studio Python and Node available:
    .\run.ps1 -m scenes.inventory.picking
    .\run.ps1 -m scenes.inventory.picking --check
    .\run.ps1 -m scenes.inventory.picking --edition
    .\run.ps1 -m scenes.inventory.picking --edition --check

One ray at each half-resolution pixel centre. The map describes visible geometric
surfaces, not refracted subjects, shadow paths or the volume inside the steam box.
Light and camera objects are catalogued but have no surface of their own.
The edition includes assembly roots and joint parents as non-pickable EMPTY
nodes. Attribute by study and pieceId or partId, never by Blender name suffix.
Use originalName on unaffected objects to join to the original inventory.
"""
import argparse
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from textwrap import wrap

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from library.components.test_gauge import coordinates, transformed
from scenes.trial import build, evidence, lighting


OUTPUT = Path(__file__).with_suffix('.js')
ROOT = OUTPUT.parents[2]
WIDTH, HEIGHT = 832, 468
FIELDS = ('study', 'componentId', 'partId', 'pieceId', 'slotId', 'jointId', 'parent')


def revised(job):
    """Track each builder's objects in process, without tagging or mutating the scene."""
    from importlib import import_module
    from types import SimpleNamespace
    from scenes.edition.render import TARGETS, replacements

    tags = {}

    def tagged_module(path):
        # A selected study can live in a nested example package.
        study = path.split('.')[2].replace('_', '-')
        builder = import_module(path)
        assert study in TARGETS

        def capture(materials):
            before = set(bpy.data.objects)
            root = builder.build(materials)
            for obj in bpy.data.objects:
                if obj in before:
                    continue
                node, joint = obj, None
                while node != root:
                    assert node is not None, f'Detached {study} part {obj.name}'
                    joint = joint or node.get('jointId')
                    node = node.parent
                tags[obj] = [study, root['componentId'], obj.get('partId'), obj.get('pieceId'),
                             obj.get('slotId'), joint, obj.parent.name if obj.parent else None]
            return root

        return SimpleNamespace(DEFAULTS=builder.DEFAULTS, build=capture)

    with replacements(list(TARGETS), build, load=tagged_module):
        scene, finishes = build.prepare(job)
    assert {tag[0] for tag in tags.values()} == set(TARGETS)
    return scene, finishes, tags


def baseline(edition):
    """Use the room resolver, including its original film gate and lamp state."""
    script = ("const M=require('./scenes/model.js');"
              "process.stdout.write(JSON.stringify(M.resolve(M.create('06:15','off'))))")
    job = json.loads(subprocess.check_output(['node', '-e', script], cwd=ROOT))
    job.update(width=WIDTH * 2, samples=1)
    if edition:
        scene, finishes, tags = revised(job)
    else:
        scene, finishes = build.prepare(job)
        tags = {}
    lighting.build(finishes, job)
    bpy.context.view_layer.update()
    assert scene.render.resolution_y == HEIGHT * 2
    print('Checking', len(scene.objects), 'objects at 06:15.')
    return scene, evidence.measure(scene), tags


def clipped_triangle(points):
    """Clip to all six frustum planes in homogeneous coordinates before dividing."""
    for axis in range(3):
        for sign in (-1, 1):
            if not points:
                return []
            current, points = points, []
            a = current[-1]
            da = a[3] + sign * a[axis]
            for b in current:
                db = b[3] + sign * b[axis]
                if (da >= 0) != (db >= 0):
                    points.append(a + (b - a) * (da / (da - db)))
                if db >= 0:
                    points.append(b)
                a, da = b, db
    return points


def projected_bounds(xyz, triangles, matrix):
    clip = xyz @ matrix[:, :3].T + matrix[:, 3]
    w, p = clip[:, 3:], clip[:, :3]
    outside = np.column_stack((p < -w, p > w))
    inside = ~outside.any(axis=1)
    if not inside.all():
        if outside.all(axis=0).any():
            return None
        # Most triangles need no clipping. Only inspect those crossing the gate.
        edges = triangles[~inside[triangles].all(axis=1)]
        edges = edges[~outside[edges].all(axis=1).any(axis=1)]
        boundary = [point for tri in edges for point in clipped_triangle(list(clip[tri]))]
        clip = clip[inside]
        if boundary:
            clip = np.vstack((clip, boundary))
        if not len(clip):
            return None
    uv = .5 + clip[:, :2] / clip[:, 3:] * [.5, -.5]
    limits = np.r_[uv.min(axis=0), uv.max(axis=0)].clip(0, 1)
    return limits.round(6).tolist()


def geometry(scene, graph, matrix, tags):
    """Join evaluated mesh triangles into one world BVH, retaining the object ID."""
    labels = []
    points, faces, owners = [], [], []
    start = 0
    for part in sorted(scene.objects, key=lambda o: o.name):
        group = part.users_collection[0].name.split(' · ', 1)[-1]
        if part.type in {'LIGHT', 'CAMERA'}:
            group = 'Lighting'
        elif part.name == 'Outer sky':
            group = 'Sky'
        mats = [slot.material for slot in part.material_slots if slot.material]
        material = ', '.join(dict.fromkeys(m.name for m in mats))
        label = [part.name, group, part.type, material, None, tags.get(part)]
        labels.append(label)
        if part.type in {'LIGHT', 'CAMERA', 'EMPTY'}:
            continue
        assert part.type in {'MESH', 'CURVE'}, part.name
        obj = part.evaluated_get(graph)
        mesh = obj.to_mesh()
        try:
            xyz = transformed(coordinates(mesh), obj.matrix_world)
            mesh.calc_loop_triangles()
            triangles = np.empty(len(mesh.loop_triangles) * 3, dtype=np.int32)
            mesh.loop_triangles.foreach_get('vertices', triangles)
            triangles = triangles.reshape(-1, 3)
            label[4] = projected_bounds(xyz, triangles, matrix)
            # Volume-only materials should never put a rectangular hit area in
            # front of a desk item. Keep the enclosing mesh bounds for inspection.
            if part.name == 'Steam':
                output = next(n for n in mats[0].node_tree.nodes if n.type == 'OUTPUT_MATERIAL')
                assert output.inputs['Volume'].is_linked and not output.inputs['Surface'].is_linked
                continue
            if label[4] is None or part.hide_render or not part.visible_camera:
                continue
            points.append(xyz)
            faces.append(triangles + start)
            owners.extend([len(labels)] * len(triangles))  # Zero is empty space.
            start += len(xyz)
        finally:
            obj.to_mesh_clear()
    assert len(labels) < 65536
    tree = BVHTree.FromPolygons(np.vstack(points).tolist(), np.vstack(faces).tolist(), all_triangles=True)
    return tree, owners, labels


def visibility(scene, proof, tags):
    graph = bpy.context.evaluated_depsgraph_get()
    camera = scene.camera
    assert camera.data.type == 'PERSP'
    projection = np.asarray(camera.calc_matrix_camera(graph, x=WIDTH * 2, y=HEIGHT * 2))
    matrix = projection @ np.asarray(camera.matrix_world.inverted())
    tree, owner, labels = geometry(scene, graph, matrix, tags)
    assert len(labels) == proof['pieces'] + 19 + sum(r[2] == 'EMPTY' for r in labels)
    assert sum(r[5] is not None for r in labels) == len(tags)
    print('Tracing', WIDTH * HEIGHT, 'rays through the evaluated scene.')
    # Inverse projection gives an unnormalised world-space ray through each
    # sample centre. Top left of the image is (0,0), matching pointer events.
    inv = np.asarray(camera.matrix_world.to_3x3()) @ np.linalg.inv(projection)[:3]
    y, x = np.indices((HEIGHT, WIDTH))
    u, v = (x + .5) * 2 / WIDTH - 1, 1 - (y + .5) * 2 / HEIGHT
    rays = inv[:, 3] + u[..., None] * inv[:, 0] + v[..., None] * inv[:, 1]
    near, far = camera.data.clip_start, camera.data.clip_end
    eye = np.asarray(camera.matrix_world.translation)
    grid = np.zeros((HEIGHT, WIDTH), dtype=np.uint16)
    for y, row in enumerate(rays):
        origins = eye + row * near
        limits = np.linalg.norm(row, axis=1) * (far - near)
        for x, direction in enumerate(row.tolist()):
            index = tree.ray_cast(origins[x].tolist(), direction, float(limits[x]))[2]
            if index is not None:
                grid[y, x] = owner[index]
    # Check against native scene traversal, independent of the batched BVH.
    checked = 0
    for y in range(4, HEIGHT, 31):
        for x in range(6, WIDTH, 37):
            hit = scene.ray_cast(graph, eye.tolist(), rays[y, x].tolist())[4]
            if hit is not None and hit.name == 'Steam':
                continue
            actual = labels[grid[y, x] - 1][0] if grid[y, x] else None
            assert actual == (hit.name if hit else None), (x, y, actual, hit)
            checked += 1
    print('Compared', checked, 'rays with Blender scene traversal.')
    return labels, grid


def runs(grid):
    """Encode row-bounded (length, object ID) pairs as unsigned varints."""
    out = bytearray()
    for row in grid:
        starts = np.r_[0, np.flatnonzero(row[1:] != row[:-1]) + 1, WIDTH]
        for x, length in zip(starts, np.diff(starts)):
            for value in (int(length), int(row[x])):
                while value >= 128:
                    out.append((value & 127) | 128)
                    value >>= 7
                out.append(value)
    return b64encode(out).decode('ascii')


TEMPLATE = r"""// Generated by python -m scenes.inventory.picking@MODE@ from the @SOURCE@ Star Glass.
// First surface of each ray. Coordinates are normalized from the upper left.
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.@GLOBAL@ = factory();
})(globalThis, function () {
  'use strict';
  const width = @WIDTH@, height = @HEIGHT@, geometrySHA256 = '@SHA@';
  const dictionary = @DICTIONARY@;
@FIELDS@  const items = [
@OBJECTS@
  ].map(([name,g,t,m,bounds@TAGS@]) => ({
    name, group:dictionary[g], type:dictionary[t], material:dictionary[m],
@METADATA@    bounds:bounds && Object.freeze(bounds), visible:0, sample:null
  }));
  const data = atob([
@RUNS@
  ].join(''));
  const grid = new Uint16Array(width * height), spans = new Map();
  let offset = 0;
  function read() {
    let v = 0, shift = 0, b;
    do {
      if (offset >= data.length || shift > 14) throw Error('Invalid scene map');
      b = data.charCodeAt(offset++);
      v |= (b & 127) << shift;
      shift += 7;
    } while (b & 128);
    return v;
  }
  const longest = new Uint16Array(items.length);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width;) {
      const count = read(), id = read();
      if (!count || x + count > width || id > items.length) throw Error('Invalid scene span');
      if (id) {
        const item = items[id - 1], start = y * width + x;
        if (!item.visible) spans.set(item.name, []);
        spans.get(item.name).push(x, y, count);
        item.visible += count;
        if (count > longest[id - 1]) {
          longest[id - 1] = count;
          item.sample = [(x + Math.floor(count / 2) + .5) / width, (y + .5) / height];
        }
        grid.fill(id, start, start + count);
      }
      x += count;
    }
  }
  if (offset !== data.length) throw Error('Trailing scene data');
  items.forEach(item => {
    if (item.sample) Object.freeze(item.sample);
    Object.freeze(item);
  });
  function pick(x, y) {
    if (!Number.isFinite(x) || !Number.isFinite(y) || x < 0 || y < 0 || x > 1 || y > 1) return null;
    const u = Math.min(width - 1, Math.floor(x * width)), v = Math.min(height - 1, Math.floor(y * height));
    const id = grid[v * width + u];
    return id ? items[id - 1].name : null;
  }
  // Draw only the visible surface. Coordinates and lengths are in map pixels.
  function segments(names, callback) {
    for (const name of typeof names === 'string' ? [names] : new Set(names)) {
      const r = spans.get(name);
      if (r) for (let i = 0; i < r.length; i += 3) callback(r[i], r[i + 1], r[i + 2], name);
    }
  }
  return Object.freeze({width,height,geometrySHA256,items:Object.freeze(items),pick,segments});
});
"""


def aliases(labels):
    """Resolve unchanged objects whose automatic numeric suffix shifted.

    The original atlas has a 'Back', so the armchair back was 'Back.001'.
    Compare evaluated geometry bounds and group too before accepting a rename.
    """
    script = ("const map=require('./scenes/inventory/picking.js');"
              "process.stdout.write(JSON.stringify(map.items.map(o=>"
              "[o.name,[o.group,o.type,o.material,o.bounds]])))")
    original = dict(json.loads(subprocess.check_output(['node', '-e', script], cwd=ROOT)))
    changes = []
    for name, group, kind, material, bounds, tags in labels:
        identity = [group, kind, material, bounds]
        if tags or original.get(name) == identity:
            continue
        base = re.sub(r'\.\d{3,}$', '', name)
        candidates = [key for key, row in original.items() if row == identity
                      and re.sub(r'\.\d{3,}$', '', key) == base]
        if len(candidates) != 1:
            raise RuntimeError(f'Ambiguous source for {group} / {name}: {candidates}')
        changes.append([name, candidates[0]])
    return changes


def module(labels, grid, proof, edition):
    dictionary = {}
    rows = []
    for name, group, kind, material, bounds, tags in labels:
        ids = [dictionary.setdefault(word, len(dictionary)) for word in (group, kind, material)]
        row = [name, *ids, bounds]
        if tags:
            row.append([dictionary.setdefault(value, len(dictionary)) if value is not None else -1
                        for value in tags])
        rows.append(json.dumps(row, ensure_ascii=False, separators=(',', ':')))
    substitutions = {
        'MODE': ' --edition' if edition else '',
        'SOURCE': 'revised' if edition else 'original',
        'GLOBAL': 'StarGlassRevisedPick' if edition else 'StarGlassPick',
        'FIELDS': ('  const fields = ' + json.dumps(FIELDS) + ';\n'
                   '  const aliases = new Map(' + json.dumps(aliases(labels)) + ');\n'
                   if edition else ''),
        'TAGS': ',tags=[]' if edition else '',
        'METADATA': ('    originalName:tags.length ? null : (aliases.get(name) ?? name),\n'
                     '    ...Object.fromEntries(fields.map((key,i) => [key, dictionary[tags[i]] ?? null])),\n'
                     if edition else ''),
        'WIDTH': str(WIDTH), 'HEIGHT': str(HEIGHT), 'SHA': proof['geometrySHA256'],
        'DICTIONARY': json.dumps(list(dictionary), ensure_ascii=False),
        'OBJECTS': ',\n'.join('    ' + row for row in rows),
        'RUNS': ',\n'.join("    '" + chunk + "'" for chunk in wrap(runs(grid), 128))
    }
    source = TEMPLATE
    for key, value in substitutions.items():
        source = source.replace('@' + key + '@', value)
    return source


def check_api(grid, edition):
    """Verify both offline entry points and the span API against uncompressed rays."""
    test = r"""
    const assert = require('node:assert/strict'), fs = require('node:fs'), vm = require('node:vm');
    const revised = process.argv[1] === 'edition';
    const path = './scenes/inventory/' + (revised ? 'revised.js' : 'picking.js');
    const map = require(path), page = {atob};
    vm.runInNewContext(fs.readFileSync(path, 'utf8'), page);
    const browser = revised ? page.StarGlassRevisedPick : page.StarGlassPick;
    const {items, width, height} = map, bytes = fs.readFileSync(0);
    const spans = new Uint16Array(width * height);
    assert.equal(bytes.length, spans.length * 2);
    assert.equal(new Set(items.map(item => item.name)).size, items.length);
    if (revised) {
      const byName = new Map(items.map(item => [item.name, item]));
      const original = new Map(require('./scenes/inventory/picking.js').items.map(item => [item.name, item]));
      const keys = new Set();
      assert.deepEqual(new Set(items.map(i => i.study)), new Set([null, 'star-glass', 'atlas', 'reading-lamp']));
      for (const item of items) {
        if (item.study === null) {
          const before = original.get(item.originalName);
          assert(before, item.name);
          for (const key of ['group','type','material','bounds']) assert.deepEqual(item[key], before[key]);
          assert(original.delete(item.originalName));
          continue;
        }
        assert.equal(item.originalName, null);
        assert(item.componentId);
        const key = item.study + '/' + (item.pieceId || item.partId || item.jointId || item.componentId);
        assert(!keys.has(key), key);
        keys.add(key);
        if (item.parent) assert.equal(byName.get(item.parent)?.study, item.study);
        if (item.type === 'EMPTY') assert.equal(item.visible, 0);
        else assert(item.partId && item.slotId, item.name);
      }
    }
    items.forEach((item, index) => {
      let total = 0;
      if (item.visible) assert.equal(map.pick(...item.sample), item.name);
      else assert.equal(item.sample, null);
      map.segments([item.name, item.name], (x, y, length, name) => {
        assert.equal(name, item.name);
        const [l,t,r,b] = item.bounds;
        assert((x + .5)/width >= l - 1e-6 && (x + length - .5)/width <= r + 1e-6);
        assert((y + .5)/height >= t - 1e-6 && (y + .5)/height <= b + 1e-6);
        const p = y * width + x;
        for (let k = p; k < p + length; k++) {
          assert.equal(spans[k], 0);
          spans[k] = index + 1;
        }
        total += length;
      });
      assert.equal(total, item.visible);
    });
    for (let k = 0; k < spans.length; k++) {
      const id = bytes.readUInt16LE(k * 2);
      assert.equal(spans[k], id);
      const x = (k % width + .5) / width, y = (Math.floor(k / width) + .5) / height;
      const name = id ? items[id - 1].name : null;
      assert.equal(map.pick(x, y), name);
      assert.equal(browser.pick(x, y), name);
    }
    for (const bad of [NaN, -1, 2, null, '0.5']) {
      assert.equal(map.pick(bad, .5), null);
      assert.equal(map.pick(.5, bad), null);
    }
    console.log('CommonJS picks, browser picks and visible spans all agree with the native grid.');
    """
    subprocess.run(['node', '-e', test, 'edition' if edition else 'original'],
                   cwd=ROOT, input=grid.astype('<u2').tobytes(), check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify the bundled map without writing files.')
    parser.add_argument('--edition', action='store_true', help='Build revised.js from all three replacements.')
    args = parser.parse_args()
    output = OUTPUT.with_name('revised.js') if args.edition else OUTPUT
    scene, proof, tags = baseline(args.edition)
    labels, grid = visibility(scene, proof, tags)
    content = module(labels, grid, proof, args.edition)
    if args.check:
        if output.read_text(encoding='utf-8') != content:
            command = 'python -m scenes.inventory.picking' + (' --edition' if args.edition else '')
            raise SystemExit(f'{output.name} differs. Regenerate it with {command}.')
    else:
        output.write_text(content, encoding='utf-8', newline='\n')
    check_api(grid, args.edition)
    print(len(labels), 'objects,', np.count_nonzero(np.bincount(grid.ravel())[1:]), 'sampled surfaces.')
    print('Geometry', proof['geometrySHA256'], 'module', sha256(content.encode()).hexdigest())


if __name__ == '__main__':
    main()
