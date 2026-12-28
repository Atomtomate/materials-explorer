"""Trace selected first-surface reflections in the native 18× inspection views."""
import argparse
from collections import Counter, defaultdict
from bisect import bisect_right
from hashlib import sha256
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from bpy_extras.object_utils import world_to_camera_view

from library.components.test_gauge import coordinates, transformed
from scenes.edition.inspection import render
from scenes.edition.render import replacements
from scenes.trial import build
from . import geometry, quality


FROZEN = geometry.WORK / 'reflection-probe'
TARGETS = ('reading-lamp', 'star-glass')
MARGIN_MM = .002


def prepare(snapshot):
    plan = quality.current()
    if snapshot:
        quality.FROZEN = FROZEN
        plan = quality.locked(plan)
    assert plan['frame'] == '0615-off' and plan['width'] == 1664
    mode, directory = ('checkpoint', FROZEN) if snapshot else ('live', geometry.ROOT/'scenes/studies')
    check = lambda: geometry.sources(mode, directory)['sourceSHA256'] == plan['sourceSHA256']
    assert check(), 'Inputs differ from the planned job'
    print('Preparing', plan['frame'], plan['sourceSHA256'], flush=True)
    with replacements(plan['only'], build, edition=not snapshot) as defaults:
        scene, materials = build.prepare(plan)
    scene.render.threads = 1
    build.lighting.build(materials, plan)
    bpy.context.view_layer.update()
    fixed = build.evidence.measure(scene)
    evaluation = geometry.match_render_geometry(scene)
    if snapshot:
        for name, module in sys.modules.items():
            if name.startswith('scenes.studies.') and getattr(module, '__file__', None):
                assert Path(module.__file__).resolve().is_relative_to(directory), name
    return scene, plan, defaults, fixed, evaluation, check


def region(obj, material):
    # Keep the original and revised finishes on the same physical pieces.
    if obj.get('partId') == 'shade':
        if material.endswith(('Kiln blue · shade', 'Kiln blue · shade · formed', 'Glass return · inset',
                              'Kiln blue · clear surface and body colour')):
            return 'lamp-band'
        if material.endswith(('Bell · radial brush', 'Bell · radial brush · lapped', 'Worked sheet · burnished')):
            return 'lamp-metal'
    piece = obj.get('pieceId')
    if piece == 'equator.face' and material.endswith(('fired midnight dial', 'cobalt over turned silver', 'vitreous cobalt')):
        return 'dial-blue'
    if piece == 'equator.recess':
        return 'dial-recess'
    if piece in ('equator.wire', 'equator.top-wire'):
        return 'dial-bead'


def detail(mesh, obj, xyz, faces):
    """Retain the material slot and three evaluated split normals per target triangle."""
    slots = [slot.name for slot in mesh.materials]
    regions = [region(obj, slot) for slot in slots]
    print(obj.name, dict(zip(slots, regions)), flush=True)
    tri = mesh.loop_triangles
    corners = np.empty(len(tri)*3, dtype=np.int32)
    tri.foreach_get('loops', corners)
    normals = np.empty(len(mesh.corner_normals)*3, dtype=np.float32)
    mesh.corner_normals.foreach_get('vector', normals)
    world = np.asarray(obj.matrix_world.to_3x3())
    normals = normals.reshape(-1, 3) @ np.linalg.inv(world)
    normals /= np.maximum(1e-12, np.linalg.norm(normals, axis=1, keepdims=True))
    material = np.empty(len(tri), dtype=np.int32)
    tri.foreach_get('material_index', material)

    def sample(index, point):
        slot = material[index]
        normal = barycentric_transform(point, *(Vector(p) for p in xyz[faces[index]]),
                                       *(Vector(n) for n in normals[corners[index*3:index*3+3]]))
        assert normal.length > .5
        return regions[slot], slots[slot], normal.normalized()
    return sample


def scene_rays(scene, graph):
    """Bound peak memory by splitting the full room into smaller world-space trees."""
    triangles, vertices, names, details, trees, ends = [], [], [], {}, [], []
    offset = 0

    def flush():
        if triangles:
            tree = BVHTree.FromPolygons(np.vstack(vertices).tolist(), np.vstack(triangles).tolist(),
                                        all_triangles=True)
            trees.append((tree, tuple(ends), tuple(names)))
            vertices.clear()
            triangles.clear()
            names.clear()
            ends.clear()

    for obj in sorted(scene.objects, key=lambda o: o.name):
        if obj.hide_render or obj.type not in ('MESH', 'CURVE') or obj.name == 'Steam':
            continue
        assert obj.visible_camera and obj.visible_glossy, obj.name
        ob = obj.evaluated_get(graph)
        mesh = ob.to_mesh()
        try:
            xyz = transformed(coordinates(mesh), ob.matrix_world)
            mesh.calc_loop_triangles()
            faces = np.empty(len(mesh.loop_triangles)*3, dtype=np.int32)
            mesh.loop_triangles.foreach_get('vertices', faces)
            faces = faces.reshape(-1, 3)
            if (obj.get('partId') == 'shade' or obj.get('pieceId') in
                    ('equator.face', 'equator.wire', 'equator.top-wire', 'equator.recess')):
                details[obj.name] = detail(mesh, ob, xyz, faces)
            vertices.append(xyz)
            triangles.append(faces + offset)
            offset += len(xyz)
            names.append(obj.name)
            ends.append(len(faces) + (ends[-1] if ends else 0))
            if ends[-1] > 300000:
                flush()
                offset = 0
        finally:
            ob.to_mesh_clear()
    flush()

    def cast(origin, direction):
        result, distance = (None, None, 'World', None), float('inf')
        for tree, limits, labels in trees:
            point, normal, face, d = tree.ray_cast(origin, direction)
            if face is not None and d < distance:
                i = bisect_right(limits, face)
                result = point, normal, labels[i], face - (limits[i-1] if i else 0)
                distance = d
        return (*result, distance)
    return cast, details


def sample_view(scene, view, cast, details, step):
    camera, size = scene.camera, scene.render
    reg = render.register(scene, view)
    # calc_matrix_camera reads the evaluated camera, unlike view_frame().
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    left, top, _, _ = reg['paddingLTRB']
    rw, rh = reg['cropCamera']['resolution']
    result = defaultdict(list)
    try:
        # x and y are zero-based pixel indices in the delivered inspection image.
        projection = np.asarray(camera.calc_matrix_camera(graph, x=rw, y=rh))
        inv = np.asarray(camera.matrix_world.to_3x3()) @ np.linalg.inv(projection)[:3]
        eye = camera.matrix_world.translation
        axis = eye + Vector(inv[:, 3]).normalized()*1000
        uv = world_to_camera_view(scene, camera, axis)
        assert abs(uv.x-.5)*rw < .05 and abs(uv.y-.5)*rh < .05, uv
        w, h = [n*view['factor'] for n in view['rect'][2:]]
        for y in range(step//2, h, step):
            for x in range(step//2, w, step):
                ray = Vector(inv @ [2*(x+left+.5)/rw-1, 1-2*(y+top+.5)/rh, 0, 1]).normalized()
                p, face, name, i, _ = cast(eye, ray)
                if name not in details:
                    continue
                key, mat, n = details[name](i, p)
                if not key:
                    continue
                if face.dot(ray) > 0:
                    face.negate()
                if n.dot(face) < 0:
                    n.negate()
                # The ideal mirror direction from the unperturbed corner normal.
                d = ray.reflect(n).normalized()
                origin = p + face * MARGIN_MM
                _, _, obj, _, depth = cast(origin, d)
                result[key].append(((x, y), mat, origin, ray, face, n, d, obj, depth))
        for key, rows in result.items():
            # Independent first-hit identity check against the actual Blender scene.
            for j in (len(rows)//4, len(rows)//2, 3*len(rows)//4):
                (x, y), _, p, ray, face, _, d, name, distance = rows[j]
                hit, point, _, _, obj, _ = scene.ray_cast(graph, eye, ray)
                assert hit and obj.name in details and (point - p).length < .025, (key, obj)
                uv = world_to_camera_view(scene, camera, point)
                assert abs(uv.x*rw-left-x-.5) < .1 and abs((1-uv.y)*rh-top-y-.5) < .1
                assert abs(d.length-1) < 1e-5
                # Direct Blender traversal also includes the steam volume box.
                hit, point, _, _, obj, _ = scene.ray_cast(graph, p, d)
                if obj is None:
                    assert name == 'World'
                elif obj.name != 'Steam':
                    assert name == obj.name and abs((point-p).length-distance) < .1, (key, name, obj)
    finally:
        full = reg['fullCamera']
        size.resolution_x, size.resolution_y = full['resolution']
        camera.data.shift_x, camera.data.shift_y = full['shiftX'], full['shiftY']
        camera.data.sensor_width = full['sensorWidthMm']
        bpy.context.view_layer.update()
    return result, reg['maxErrorPx']


def degrees(cosines):
    return np.degrees(np.arccos(np.clip(cosines, -1, 1)))


def spread(values):
    return np.percentile(values, [10, 50, 90]).round(3).tolist()


def hit_counts(values):
    return dict(Counter(values).most_common())


def summarize(rows, scene):
    # Area lamps do not appear in mesh ray casts. Test one-sided rectangles
    # independently, including panels which overlap along the same mirror ray.
    xy, material, starts, rays, faces, normals, directions, hit, depth = zip(*rows)
    p, ray, face, n, d, z = (np.asarray(v) for v in (starts, rays, faces, normals, directions, depth))
    incidence = degrees(np.sum(-ray*n, axis=1))
    mean = d.mean(axis=0)
    mean /= np.linalg.norm(mean)
    nearest = np.full(len(rows), np.inf)
    crossings = np.zeros(len(rows), dtype=np.int16)
    labels = ['none'] * len(rows)
    panels = {}
    for ob in scene.objects:
        if ob.type != 'LIGHT' or ob.data.type != 'AREA' or ob.data.energy <= 0 or not ob.visible_glossy:
            continue
        assert ob.data.shape == 'RECTANGLE' and ob.data.specular_factor > 0
        # An area source emits toward local -Z. A ray approaching its front
        # therefore has positive local Z. Rectangles never block one another.
        basis = np.asarray(ob.matrix_world.to_3x3())
        local = (p-np.asarray(ob.matrix_world.translation)) @ basis
        uvw = d @ basis
        distance = -local[:, 2] / np.maximum(uvw[:, 2], 1e-10)
        meet = np.abs(local[:, :2] + uvw[:, :2]*distance[:, None])
        inside = ((uvw[:, 2] > 0) & (distance > 0) &
                  (meet <= np.array([ob.data.size, ob.data.size_y])*.5).all(axis=1))
        clear = inside & (distance < z)
        crossings += clear
        if inside.any():
            panels[ob.name] = {'clear': int(clear.sum()), 'behindGeometry': int((inside & ~clear).sum())}
        closer = clear & (distance < nearest)
        nearest[closer] = distance[closer]
        for j in np.flatnonzero(closer):
            labels[j] = ob.name
    floor = np.asarray(hit) == 'Floor'
    footprint = None
    if floor.any():
        points = p[floor] + d[floor] * z[floor, None]
        footprint = np.percentile(points, [10, 50, 90], axis=0).round(2).tolist()
    examples = []
    order = np.argsort(np.asarray(xy)[:, 0], kind='stable')
    for j in order[[len(rows)//10, len(rows)//2, 9*len(rows)//10]]:
        examples.append(dict(pixelXY=xy[j], angleDeg=round(float(incidence[j]), 2),
                             rayStartMm=p[j].astype(float).round(4).tolist(),
                             direction=d[j].astype(float).round(5).tolist(), geometry=hit[j], panel=labels[j]))
    return dict(samples=len(rows), materials=hit_counts(material),
                incidenceDeg=spread(incidence),
                geometricVsSmoothDeg=spread(degrees(np.sum(face*n, axis=1))),
                mirrorConeDeg=spread(degrees(d @ mean)), meanDirection=mean.round(5).tolist(),
                belowSurface=int((np.sum(face*d, axis=1) < 0).sum()),
                nearestPanel=hit_counts(labels), allPanels=panels, floorXYZmm=footprint,
                multiplePanels=int((crossings > 1).sum()),
                geometry=hit_counts(hit), examples=examples)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', action='store_true', help='Use the archived reflection-probe study sources')
    parser.add_argument('--step', type=int, default=12, help='Stride in native 18× output pixels')
    args = parser.parse_args()
    if not __debug__ or not 1 <= args.step <= 60:
        raise ValueError('Enable assertions and choose a stride between 1 and 60')
    scene, plan, defaults, fixed, evaluation, check = prepare(args.snapshot)
    graph = bpy.context.evaluated_depsgraph_get()
    print('Geometry', fixed['geometrySHA256'], flush=True)
    cast, details = scene_rays(scene, graph)
    views, regions, shaders = {}, {}, {}
    config = json.loads(render.VIEWS.read_bytes())
    for subject in TARGETS:
        view = render.target(config, subject, 18)
        data, error = sample_view(scene, view, cast, details, args.step)
        assert data and all(k.startswith('lamp-' if subject == 'reading-lamp' else 'dial-')
                            for k in data), (subject, list(data))
        views[subject] = dict(rect=view['rect'], registrationErrorPx=error)
        for key, rows in data.items():
            summary = regions[key] = summarize(rows, scene)
            for name in summary['materials']:
                shaders[name] = geometry.shader(bpy.data.materials[name])
            print(key, summary['samples'], 'angle', summary['incidenceDeg'],
                  'mirror', summary['mirrorConeDeg'], 'panels', summary['nearestPanel'],
                  'hits', list(summary['geometry'].items())[:7], flush=True)
    assert {'lamp-band', 'lamp-metal', 'dial-blue', 'dial-recess', 'dial-bead'} <= regions.keys(), regions.keys()
    assert check(), 'Scene sources changed during measurement'
    report = dict(sourceSHA256=plan['sourceSHA256'], geometrySHA256=fixed['geometrySHA256'],
                  workerSHA256=sha256(Path(__file__).read_bytes().replace(b'\r\n', b'\n')).hexdigest(),
                  frame=plan['frame'], defaults=defaults, rig=plan['rig'], evaluation=evaluation,
                  blender=bpy.app.version_string, step=args.step, factor=18, views=views,
                  anglePercentiles=[10, 50, 90], regions=regions, shaders=shaders)
    geometry.WORK.mkdir(exist_ok=True, parents=True)
    output = geometry.WORK / ('reflections-' + plan['sourceSHA256'][:12] + '.json')
    output.write_text(json.dumps(report, indent=2, allow_nan=False, ensure_ascii=False)+'\n', encoding='utf8')
    print(output, flush=True)


if __name__ == '__main__':
    main()
