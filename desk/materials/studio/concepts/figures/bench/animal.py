"""Finish an existing animal mesh: scale, surface film and a coat of real strands.

Nothing here models an animal. The body, texture and rig come from a file whose
licence is recorded in sources.json.
"""
from heapq import heappop, heappush

import bpy
import numpy as np

from . import groom, person


def weld(obj, gap=1e-5):
    """glTF stores a vertex once per UV or normal seam. Smoothing or combing needs one skin."""
    import bmesh
    size = max(obj.dimensions) / max(obj.matrix_world.to_scale())
    work = bmesh.new()
    work.from_mesh(obj.data)
    before = len(work.verts)
    bmesh.ops.remove_doubles(work, verts=work.verts, dist=gap * size)
    after = len(work.verts)
    work.to_mesh(obj.data)
    work.free()
    if obj.data.attributes.get('custom_normal'):
        obj.data.attributes.remove(obj.data.attributes['custom_normal'])
    obj.data.polygons.foreach_set('use_smooth', [True] * len(obj.data.polygons))
    return before, after


def load(path, length, turn=0):
    """Import a glTF, scale its longest side to length in metres and stand it on Z = 0."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    body = max((o for o in new if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
    rig = next((o for o in new if o.type == 'ARMATURE'), None)
    for o in new:
        # The importer adds a bone display shape that is not part of the animal.
        if o not in (body, rig):
            o.hide_render = True
    welded = weld(body)
    root = rig or body
    while root.parent:
        root = root.parent
    bpy.context.view_layer.update()
    root.scale = [s * length / float(np.ptp(person.points(body), axis=0).max()) for s in root.scale]
    root.rotation_mode = 'XYZ'
    root.rotation_euler.z += turn
    bpy.context.view_layer.update()
    root.location.z -= float(person.points(body)[:, 2].min())
    bpy.context.view_layer.update()
    return dict(body=body, rig=rig, root=root, welded=welded)


def append(path, name):
    """Bring one object, with its materials and fur, out of a .blend file and stand it on Z = 0."""
    with bpy.data.libraries.load(str(path), link=False) as (found, wanted):
        assert name in found.objects, name
        wanted.objects = [name]
    body = wanted.objects[0]
    bpy.context.scene.collection.objects.link(body)
    bpy.context.view_layer.update()
    body.location.z -= float(person.points(body)[:, 2].min())
    bpy.context.view_layer.update()
    return body


def wet(body, coat=.8):
    """A thin film of water over an imported skin. Nothing else changes."""
    for slot in body.material_slots:
        for n in slot.material.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs['Coat Weight'].default_value = coat
                n.inputs['Coat Roughness'].default_value = .06
                n.inputs['Coat IOR'].default_value = 1.33


def flow(at, faces, nose):
    """Fur lies away from the nose: back along the body, down the legs, out along the tail.

    Returns the walking distance from the nose for each vertex and that direction for each face.
    """
    edges = np.unique(np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1), axis=0)
    size = np.linalg.norm(at[edges[:, 0]] - at[edges[:, 1]], axis=1)
    near = [[] for _ in at]
    for (a, b), d in zip(edges.tolist(), size.tolist()):
        near[a].append((b, d))
        near[b].append((a, d))
    far = np.full(len(at), np.inf)
    start = int(np.argmin(np.linalg.norm(at - nose, axis=1)))
    far[start], heap = 0, [(0., start)]
    while heap:
        d, a = heappop(heap)
        if d > far[a]:
            continue
        for b, step in near[a]:
            if d + step < far[b]:
                far[b] = d + step
                heappush(heap, (d + step, b))
    # Loose parts such as eyes are unreachable. They grow nothing.
    known = np.isfinite(far)
    far[~known] = 0
    for _ in range(12):
        total, count = far.copy(), np.ones(len(at))
        np.add.at(total, edges[:, 0], far[edges[:, 1]])
        np.add.at(total, edges[:, 1], far[edges[:, 0]])
        np.add.at(count, edges[:, 0], 1)
        np.add.at(count, edges[:, 1], 1)
        far = total / count
    p, d = at[faces], far[faces]
    normal = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    area = np.linalg.norm(normal, axis=1, keepdims=True)
    unit = normal / np.maximum(area, 1e-12)
    slope = (d[:, :1] * np.cross(unit, p[:, 2] - p[:, 1]) + d[:, 1:2] * np.cross(unit, p[:, 0] - p[:, 2])
             + d[:, 2:] * np.cross(unit, p[:, 1] - p[:, 0]))
    slope /= np.maximum(np.linalg.norm(slope, axis=1, keepdims=True), 1e-12)
    return far, slope, known


def fur(body, nose, count, length, radius, lift=.45, droop=.25, steps=8, seed=5):
    """Grow strands on the posed mesh. length(share, height) gives metres at each root.

    share runs from 0 at the nose to 1 at the farthest point. height runs from 0 at the ground to 1.
    Returns the lines and the texture coordinate under each root.
    """
    rng = np.random.default_rng(seed)
    tri, uv = person.triangles(body)
    corners, index = np.unique(np.round(tri.reshape(-1, 3), 6), axis=0, return_inverse=True)
    faces = index.reshape(-1, 3)
    keep = (faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])
    tri, uv, faces = tri[keep], uv[keep], faces[keep]
    far, along, known = flow(corners, faces, np.asarray(nose, float))
    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(cross, axis=1)
    smooth = np.zeros_like(corners)
    for k in range(3):
        np.add.at(smooth, faces[:, k], cross)
    smooth /= np.maximum(np.linalg.norm(smooth, axis=1, keepdims=True), 1e-12)
    odds = area * known[faces].all(1)
    f = rng.choice(len(faces), count, p=odds / odds.sum())
    a, b = rng.random(count), rng.random(count)
    a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
    mix = np.stack([1 - a - b, a, b], 1)[..., None]
    root = (tri[f] * mix).sum(1)
    normal = (smooth[faces[f]] * mix).sum(1)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    share = (far[faces[f]] * mix[..., 0]).sum(1) / far.max()
    low, high = corners[:, 2].min(), corners[:, 2].max()
    size = length(share, (root[:, 2] - low) / (high - low)) * rng.uniform(.75, 1.1, count)
    way = along[f] + rng.normal(0, .12, (count, 3))
    t = np.linspace(0, 1, steps)[None, :, None]
    # The strand leaves the skin at an angle, then lies down along the coat.
    line = (root[:, None] + size[:, None, None] * (normal[:, None] * lift * (t - .55 * t * t) + way[:, None] * t
            - np.array([0, 0, droop]) * t * t))
    return line.astype(np.float32), (uv[f] * mix).sum(1).astype(np.float32)


def coat(name, lines, uv, radius, material):
    """Hair curves that carry the body's texture coordinate at every root."""
    obj = groom.curves(name, lines, radius, material)
    spot = obj.data.attributes.new('coat_uv', 'FLOAT2', 'CURVE')
    spot.data.foreach_set('vector', uv.ravel())
    return obj


def coat_material(name, image, roughness=.42, radial=.55, saturation=1, value=1, root=.45, vary=.3):
    """Principled Hair whose reflectance is read from the body's own colour map.

    Real coats are darker at the root and differ from hair to hair. root and vary set both.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    out, bsdf = tree.nodes.new('ShaderNodeOutputMaterial'), tree.nodes.new('ShaderNodeBsdfHairPrincipled')
    spot, picture = tree.nodes.new('ShaderNodeAttribute'), tree.nodes.new('ShaderNodeTexImage')
    level = tree.nodes.new('ShaderNodeHueSaturation')
    spot.attribute_name, picture.image = 'coat_uv', image
    level.inputs['Saturation'].default_value = saturation
    info, shade, chance = (tree.nodes.new('ShaderNode' + k) for k in ('HairInfo', 'MapRange', 'MapRange'))
    both = tree.nodes.new('ShaderNodeMath')
    both.operation = 'MULTIPLY'
    shade.inputs['From Max'].default_value = .6
    shade.inputs['To Min'].default_value, shade.inputs['To Max'].default_value = root * value, value
    chance.inputs['To Min'].default_value, chance.inputs['To Max'].default_value = 1 - vary, 1 + vary * .4
    tree.links.new(info.outputs['Intercept'], shade.inputs['Value'])
    tree.links.new(info.outputs['Random'], chance.inputs['Value'])
    tree.links.new(shade.outputs[0], both.inputs[0])
    tree.links.new(chance.outputs[0], both.inputs[1])
    tree.links.new(both.outputs[0], level.inputs['Value'])
    bsdf.model, bsdf.parametrization = 'CHIANG', 'COLOR'
    for key, value in {'Roughness': roughness, 'Radial Roughness': radial, 'IOR': 1.55, 'Offset': np.radians(3),
                       'Random Roughness': .2}.items():
        bsdf.inputs[key].default_value = value
    tree.links.new(spot.outputs['Vector'], picture.inputs['Vector'])
    tree.links.new(picture.outputs['Color'], level.inputs['Color'])
    tree.links.new(level.outputs[0], bsdf.inputs['Color'])
    tree.links.new(bsdf.outputs[0], out.inputs[0])
    return mat


def picture(body):
    """The image that feeds Base Color on the imported body."""
    for slot in body.material_slots:
        for link in slot.material.node_tree.links:
            if link.to_socket.name == 'Base Color' and link.from_node.type == 'TEX_IMAGE':
                return link.from_node.image
        images = [n.image for n in slot.material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]
        if images:
            return images[0]
    raise ValueError('No colour map on ' + body.name)
