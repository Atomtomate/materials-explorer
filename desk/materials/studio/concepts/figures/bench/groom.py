"""Strands from existing geometry, finished with Blender's bundled hair nodes.

The MakeHuman hair meshes are strips whose V coordinate runs from root to tip.
Fix U, walk down V and the pack's own hairstyle becomes the guide.
"""
from pathlib import Path

import bpy
import numpy as np

NODES = Path(bpy.utils.resource_path('LOCAL')) / 'datafiles' / 'assets' / 'nodes' / 'procedural_hair_node_assets.blend'


def islands(uv):
    """Group triangles that share a UV corner."""
    keys = np.unique(np.round(uv.reshape(-1, 2), 5), axis=0, return_inverse=True)[1].reshape(-1, 3)
    parent = np.arange(keys.max() + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b, c in keys:
        parent[find(b)] = find(a)
        parent[find(c)] = find(a)
    return np.array([find(a) for a in keys[:, 0]])


def unwrap(tri, uv, columns, rows):
    """Resample one strip on a regular (U, V) grid. Empty cells are NaN."""
    low, span = uv.min((0, 1)), np.ptp(uv, axis=(0, 1))
    grid = np.full((columns, rows, 3), np.nan)
    size = np.array([columns - 1, rows - 1])
    for p, q in zip(tri, (uv - low) / span * size):
        a, b = np.ceil(q.min(0) - 1e-6).astype(int), np.floor(q.max(0) + 1e-6).astype(int)
        if (b < a).any():
            continue
        i, j = np.meshgrid(np.arange(a[0], b[0] + 1), np.arange(a[1], b[1] + 1), indexing='ij')
        d = np.linalg.det(np.array([q[1] - q[0], q[2] - q[0]]))
        if abs(d) < 1e-9:
            continue
        x, y = i - q[0, 0], j - q[0, 1]
        s = (x * (q[2, 1] - q[0, 1]) - y * (q[2, 0] - q[0, 0])) / d
        t = (y * (q[1, 0] - q[0, 0]) - x * (q[1, 1] - q[0, 1])) / d
        inside = (s >= -1e-4) & (t >= -1e-4) & (s + t <= 1 + 1e-4)
        grid[i[inside], j[inside]] = (p[0] + s[..., None] * (p[1] - p[0]) + t[..., None] * (p[2] - p[0]))[inside]
    return grid


def strands(tri, uv, count, steps=28, spread=.004, seed=7):
    """Return (count, steps, 3) positions, root first."""
    rng = np.random.default_rng(seed)
    ids = islands(uv)
    names, faces = np.unique(ids, return_inverse=True)
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    share = np.bincount(faces, area)
    out = []
    for k, n in enumerate(rng.multinomial(count, share / share.sum())):
        grid = unwrap(tri[faces == k], uv[faces == k], 160, 90)[:, ::-1]
        good = np.isfinite(grid[..., 0])
        usable = np.flatnonzero(good.sum(1) > 20)
        if not n or not len(usable):
            continue
        # Offset a whole strand across the strip. The shell gains thickness, the root stays seated.
        for u in rng.choice(usable, n):
            line = grid[u, good[u]]
            stop = 1 - .22 * rng.random() ** 2
            at = np.linspace(0, stop * (len(line) - 1), steps)
            p = np.stack([np.interp(at, np.arange(len(line)), line[:, a]) for a in range(3)], 1)
            ramp = np.linspace(.15, 1, steps)[:, None]
            out.append(p + rng.normal(0, spread, 3) * ramp)
    return np.array(out, np.float32)


def seat(lines, scalp, near=.022, merge=.3, seed=11):
    """Root each strand on the skin beneath it instead of along the shell's parting edge.

    A strand may start anywhere its shell still lies close to the head. It leaves
    the skin there and joins the shell over the next part of its length.
    """
    rng = np.random.default_rng(seed)
    out = np.empty_like(lines)
    steps = lines.shape[1]
    ramp = np.clip(1 - np.linspace(0, 1, steps) / merge, 0, 1)[:, None] ** 2
    for k, line in enumerate(lines):
        close = 0
        while close < steps * .35 and (scalp.find_nearest(line[close].tolist())[3] or 1) < near:
            close += 1
        start = rng.random() * max(close - 1, 0)
        at = np.linspace(start, steps - 1, steps)
        p = np.stack([np.interp(at, np.arange(steps), line[:, a]) for a in range(3)], 1)
        spot, normal, _, gap = scalp.find_nearest(p[0].tolist())
        if gap < near * 2:
            p += ramp * (np.array(spot) - .001 * np.array(normal) - p[0])
        out[k] = p
    return out


def tuck(lines, hat, centre, gap=.003):
    """Pull strands that would pierce a hat back inside it."""
    centre = np.asarray(centre, np.float32)
    for line in lines:
        for i, p in enumerate(line):
            way = p - centre
            far = float(np.linalg.norm(way))
            hit = hat.ray_cast(centre.tolist(), (way / far).tolist(), far + gap)
            if hit[0] is not None:
                line[i] = centre + way / far * (hit[3] - gap)
    return lines


def curves(name, lines, radius, material, collection=None):
    data = bpy.data.hair_curves.new(name)
    data.add_curves([lines.shape[1]] * len(lines))
    data.position_data.foreach_set('vector', lines.ravel())
    taper = np.linspace(1, .35, lines.shape[1], dtype=np.float32) * radius
    width = data.attributes.get('radius') or data.attributes.new('radius', 'FLOAT', 'POINT')
    width.data.foreach_set('value', np.tile(taper, len(lines)))
    obj = bpy.data.objects.new(name, data)
    (collection or bpy.context.scene.collection).objects.link(obj)
    data.materials.append(material)
    return obj


def follow(hair, root):
    """Tie strands to the object that moves the figure. Without this the hair stays behind."""
    hair.parent = root
    hair.matrix_parent_inverse = root.matrix_world.inverted()
    return hair


def ready(body, style, material):
    """Add one ready-made style from MPFB's hair pack. Several can be combined, such as a cut and a beard."""
    view = bpy.context.view_layer
    view.objects.active = body
    before = set(bpy.data.objects)
    bpy.ops.mpfb.apply_hair_operator(hair_asset=style)
    hair = next(o for o in bpy.data.objects if o not in before and o.type == 'CURVES' and len(o.data.curves))
    hair.data.materials.clear()
    hair.data.materials.append(material)
    return hair


def node(obj, group, **values):
    """Add one of Blender's own hair modifiers and set its inputs by label."""
    tree = bpy.data.node_groups.get(group)
    if not tree:
        with bpy.data.libraries.load(str(NODES)) as (_, wanted):
            wanted.node_groups = [group]
        tree = bpy.data.node_groups[group]
    mod = obj.modifiers.new(group, 'NODES')
    mod.node_group = tree
    sockets = {s.name: s.identifier for s in tree.interface.items_tree
               if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for label, value in values.items():
        # Blender 5.2 rejects the older modifier['Input_2'] = value form.
        getattr(mod.properties.inputs, sockets[label.replace('_', ' ')]).value = value
    return mod


def hair_material(name, melanin, redness, roughness=.3, radial=.35, tint=None):
    """Principled Hair with pigment, not a painted colour."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    out, bsdf = tree.nodes.new('ShaderNodeOutputMaterial'), tree.nodes.new('ShaderNodeBsdfHairPrincipled')
    bsdf.model, bsdf.parametrization = 'CHIANG', 'MELANIN'
    values = {'Melanin': melanin, 'Melanin Redness': redness, 'Roughness': roughness, 'Radial Roughness': radial,
              'IOR': 1.55, 'Offset': np.radians(2.5), 'Random Color': .25, 'Random Roughness': .2}
    for key, value in values.items():
        bsdf.inputs[key].default_value = value
    if tint:
        bsdf.inputs['Tint'].default_value = (*tint, 1)
    tree.links.new(bsdf.outputs[0], out.inputs[0])
    return mat
