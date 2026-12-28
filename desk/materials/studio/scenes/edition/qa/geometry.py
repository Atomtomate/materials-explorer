"""Census of the three builders in the Star Glass frame. No images are rendered."""
import argparse
from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import re
import subprocess
import sys
from unittest.mock import patch

import bpy
import numpy as np

from library.components.machining import FONT
from library.components.test_gauge import coordinates, transformed
from scenes.edition.render import TARGETS, replacements
from scenes.inventory.picking import geometry
from scenes.trial import build


ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / '.work/observatory-supervision'
WIDTH, HEIGHT = 1664, 936
IGNORED = {'__pycache__', 'qa', 'renders', 'examples', 'evidence', 'proofs', 'frames'}


def digest(data):
    return sha256(data).hexdigest()


def stamp(data):
    return digest(json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode())


def study_files(directory):
    """Match the edition runner's geometry support files under either directory."""
    files = {}
    for file in sorted(directory.rglob('*'), key=lambda p: p.as_posix()):
        key = file.relative_to(directory)
        # Match runner.cjs. This is a generated fit report, not a model input.
        if directory.name == 'atlas' and key.as_posix() == 'measurements.json':
            continue
        if not file.is_file() or IGNORED.intersection(key.parts):
            continue
        if re.fullmatch(r'(?:render|check(?:_\w+)?|test_\w+|fit|readings)\.py', file.name):
            continue
        if file.suffix.lower() not in {'.py', '.json', '.ttf', '.otf', '.svg', '.png', '.exr', '.jpg', '.tif', '.csv'}:
            continue
        data = file.read_bytes()
        if file.suffix in {'.py', '.json'}:
            data = data.replace(b'\r\n', b'\n')
        files[key.as_posix()] = digest(data)
    assert 'study.py' in files, directory
    return {'sha256': stamp(files), 'files': files}


def sources(mode, directory):
    # The checkpoint may predate the current live source. Never load the live
    # builders to discover the inputs for a historical comparison.
    js = """const E=require('./scenes/edition/runner.cjs'), M=require('./scenes/model.js');
    const p=E.planFor(M.create(),{only:process.argv[1]});
    console.log(JSON.stringify({sources:p.sources,sourceSHA256:p.sourceSHA256}));"""
    data = json.loads(subprocess.check_output(
        ['node', '-e', js, 'all' if mode == 'live' else 'none'], cwd=ROOT))
    if mode == 'checkpoint':
        files = data['sources']
        del files['revisions']
        files['cinzel'] = digest(FONT.read_bytes())
        files['revisions'] = {key: study_files(directory / key.replace('-', '_')) for key in TARGETS}
        from .patches import verify_sources
        saved = json.loads((directory / 'plan.json').read_text('utf8'))
        assert saved['sourceSHA256'] == stamp(saved['sources'])
        verify_sources(saved['sources'], files)
        assert files['revisions'] == saved['sources']['revisions']
        data = {key: saved[key] for key in ('sources', 'sourceSHA256')}
    return data


def prepare(mode, directory):
    if mode == 'checkpoint':
        # The frozen atlas is one directory deeper. Route both relative and
        # absolute imports into this copy, using the same distributed typeface.
        package = import_module('scenes.studies')
        assert not any(name.startswith('scenes.studies.') for name in sys.modules)
        package.__path__ = [str(directory)]
        plates = import_module('scenes.studies.atlas.plates')
        plates._FONT = FONT
    groups = {}

    def record(label, builder):
        def capture(materials):
            before = set(bpy.data.objects)
            root = builder(materials)
            groups[label] = set(bpy.data.objects) - before
            return root
        return capture

    chosen = [] if mode == 'original' else list(TARGETS)
    with replacements(chosen, build, edition=mode == 'live') as defaults, ExitStack() as stack:
        for label, (owner, field) in TARGETS.items():
            module = getattr(build, owner)
            stack.enter_context(patch.object(module, field, record(label, getattr(module, field))))
        scene, _ = build.prepare({'width': WIDTH, 'samples': 28})
    for name, module in list(sys.modules.items()):
        if name.startswith('scenes.studies.') and getattr(module, '__file__', None):
            assert Path(module.__file__).resolve().is_relative_to(directory), name
    assert scene.render.resolution_y == HEIGHT and scene.render.resolution_percentage == 100
    assert all(groups.values()) and sum(map(len, groups.values())) == len(set.union(*groups.values()))
    return scene, groups, defaults


def match_render_geometry(scene):
    """Use render switches and tessellation settings in this disposable process."""
    assert not scene.render.use_simplify, 'Render simplification needs an explicit audit'
    changes, modifiers = [], Counter()

    def match(obj, item, key, value):
        old = getattr(item, key)
        if old != value:
            changes.append({'object': obj.name, 'field': key, 'viewport': old, 'render': value})
            setattr(item, key, value)

    for obj in scene.objects:
        if obj.hide_render or obj.type not in {'CURVE', 'MESH'}:
            continue
        if obj.type == 'CURVE':
            data = obj.data
            for axis in ['u', 'v']:
                resolution = getattr(data, 'render_resolution_' + axis)
                if resolution:
                    match(obj, data, 'resolution_' + axis, resolution)
        for mod in obj.modifiers:
            match(obj, mod, 'show_viewport', mod.show_render)
            if not mod.show_render:
                continue
            modifiers[mod.type] += 1
            if mod.type in {'SUBSURF', 'MULTIRES'}:
                assert not getattr(obj.cycles, 'use_adaptive_subdivision', False), obj.name
                match(obj, mod, 'levels', mod.render_levels)
            elif mod.type in {'NODES', 'PARTICLE_SYSTEM'}:
                raise RuntimeError(f'Audit render-specific geometry on {obj.name} before counting')
    bpy.context.view_layer.update()
    return {'renderOverrides': changes, 'roomModifiers': dict(modifiers)}


def shader(mat):
    """Only nodes reachable from the active material output count here."""
    if not mat.node_tree:
        return {'nodes': []}
    output = next(n for n in mat.node_tree.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
    nodes, pending = set(), [output]
    while pending:
        node = pending.pop()
        if node in nodes:
            continue
        nodes.add(node)
        pending.extend(link.from_node for socket in node.inputs for link in socket.links)
    return {
        'nodes': sorted({node.type for node in nodes}),
        'drivenInputs': sorted({p.name for n in nodes if n.type == 'BSDF_PRINCIPLED'
                                for p in n.inputs if p.is_linked}),
        'imageSizes': sorted([list(n.image.size) for n in nodes if n.type == 'TEX_IMAGE' and n.image]),
        'displacementLinked': output.inputs['Displacement'].is_linked,
    }


def mesh_stats(obj):
    mesh = obj.to_mesh()
    try:
        xyz = transformed(coordinates(mesh), obj.matrix_world)
        mesh.calc_loop_triangles()
        smooth = np.empty(len(mesh.polygons), dtype=bool)
        slots = np.empty(len(mesh.polygons), dtype=np.int32)
        faces = np.empty(len(mesh.loop_triangles), dtype=np.int32)
        mesh.polygons.foreach_get('use_smooth', smooth)
        mesh.polygons.foreach_get('material_index', slots)
        mesh.loop_triangles.foreach_get('polygon_index', faces)
        materials = [mesh.materials[int(i)].name for i in np.unique(slots)]
        n = int(smooth[faces].sum())
        assert len(faces) and np.isfinite(xyz).all(), obj.name
        return {'vertices': len(xyz), 'faces': len(smooth), 'triangles': len(faces),
                'smoothTriangles': n, 'flatTriangles': len(faces) - n,
                'worldBoundsMm': [xyz.min(axis=0).tolist(), xyz.max(axis=0).tolist()],
                'materials': materials}
    finally:
        obj.to_mesh_clear()


def first_surface(scene, graph):
    """Trace one ray at each pixel centre against all foreground occluders."""
    camera = scene.camera
    projection = np.asarray(camera.calc_matrix_camera(graph, x=WIDTH, y=HEIGHT))
    matrix = projection @ np.asarray(camera.matrix_world.inverted())
    tree, owner, labels = geometry(scene, graph, matrix, {})
    inverse = np.asarray(camera.matrix_world.to_3x3()) @ np.linalg.inv(projection)[:3]
    eye = np.asarray(camera.matrix_world.translation)
    near, far = camera.data.clip_start, camera.data.clip_end
    grid = np.zeros((HEIGHT, WIDTH), dtype=np.int32)
    base = inverse[:, 3] + ((np.arange(WIDTH)[:, None] + .5) * 2 / WIDTH - 1) * inverse[:, 0]
    for y in range(HEIGHT):
        rays = base + (1 - (y + .5) * 2 / HEIGHT) * inverse[:, 1]
        origins = (eye + rays * near).tolist()
        distances = (np.linalg.norm(rays, axis=1) * (far - near)).tolist()
        for x, direction in enumerate(rays.tolist()):
            tri = tree.ray_cast(origins[x], direction, distances[x])[2]
            if tri is not None:
                grid[y, x] = owner[tri]
    counts = np.bincount(grid.ravel(), minlength=len(labels) + 1)
    pixels = {}
    for i, label in enumerate(labels, 1):
        pixels[label[0]] = (i, int(counts[i]))
    return grid, pixels


def scale_at_surfaces(scene, graph, groups):
    """Local reference lengths parallel to the film, at the marked surface depth."""
    from bpy_extras.object_utils import world_to_camera_view
    camera = scene.camera
    anchors = {'star-glass': (431, 333, 'the scale'), 'reading-lamp': (1421, 397, 'the shade'),
               'atlas': (1497, 765, 'the page edge')}
    matrix = np.asarray(camera.calc_matrix_camera(graph, x=WIDTH, y=HEIGHT))
    result = {}
    for key, (x, y, label) in anchors.items():
        ray = np.linalg.solve(matrix, [x*2/WIDTH-1, 1-y*2/HEIGHT, 0, 1])[:3]
        direction = np.asarray(camera.matrix_world.to_3x3()) @ ray
        ok, point, _, _, obj, _ = scene.ray_cast(graph, camera.location, direction.tolist())
        assert ok and obj in groups[key] and obj.visible_camera and not obj.hide_render, (key, obj)
        loc = world_to_camera_view(scene, camera, point)
        assert abs(loc.x*WIDTH-x) < .02 and abs((1-loc.y)*HEIGHT-y) < .02 and loc.z > 0
        # A ten millimetre span parallel to the camera's right vector.
        other = point + 10 * camera.matrix_world.to_3x3().col[0]
        right = world_to_camera_view(scene, camera, other)
        mm_per_pixel = 10 / ((right.x - loc.x) * WIDTH)
        depth = -(camera.matrix_world.inverted() @ point).z
        pitch = depth * camera.data.sensor_width / (WIDTH * camera.data.lens)
        assert abs(mm_per_pixel - pitch) < .00004 and abs(right.y-loc.y) < .00001
        result[key] = dict(point=[x, y], label=label, surface=obj.name,
                           depthMm=round(depth, 5), mmPerPixel=round(pitch, 9))
    return result


def stats(scene, graph, group, grid, pixels):
    objects = sorted((o for o in group if not o.hide_render and o.type in {'MESH', 'CURVE'}),
                     key=lambda o: o.name)
    parts, materials, indices = [], set(), []
    for obj in objects:
        i, visible = pixels[obj.name]
        indices.append(i)
        part = {'name': obj.name, 'type': obj.type, 'visiblePixels': visible,
                **{k: obj.get(k) for k in ('partId', 'pieceId', 'slotId') if obj.get(k)},
                **mesh_stats(obj.evaluated_get(graph))}
        materials.update(part['materials'])
        parts.append(part)
    totals = {key: sum(part[key] for part in parts)
              for key in ('vertices', 'faces', 'triangles', 'smoothTriangles', 'flatTriangles', 'visiblePixels')}
    boxes = np.asarray([part['worldBoundsMm'] for part in parts])
    lo, hi = boxes[:, 0].min(axis=0), boxes[:, 1].max(axis=0)
    y, x = np.where(np.isin(grid, indices))
    assert len(x) == totals['visiblePixels'] > 0
    rectangle = [x.min(), y.min(), np.ptp(x) + 1, np.ptp(y) + 1]
    # Check three rays per study by directly traversing Blender's dependency graph.
    for i in [len(x)//4, len(x)//2, 3*len(x)//4]:
        camera = scene.camera
        p = np.asarray(camera.calc_matrix_camera(graph, x=WIDTH, y=HEIGHT))
        uv = [(x[i]+.5)*2/WIDTH-1, 1-(y[i]+.5)*2/HEIGHT, 0, 1]
        ray = np.linalg.solve(p, uv)[:3]
        hit = scene.ray_cast(graph, camera.location, ray.tolist())[4]
        assert hit and (hit.name == 'Steam' or pixels[hit.name][0] == grid[y[i], x[i]]), hit
    return {
        'meshNodes': sum(p['type'] == 'MESH' for p in parts),
        'curveNodes': sum(p['type'] == 'CURVE' for p in parts),
        'nodesWithVisiblePixels': sum(p['visiblePixels'] > 0 for p in parts),
        **totals,
        'visibleBoxXYWH': list(map(int, rectangle)),
        'framePercent': round(100 * len(x) / (WIDTH * HEIGHT), 4),
        'worldBoundsMm': [lo.round(5).tolist(), hi.round(5).tolist()],
        'sizeMm': (hi - lo).round(5).tolist(),
        'materials': {name: shader(bpy.data.materials[name]) for name in sorted(materials)},
        'parts': sorted(parts, key=lambda p: -p['visiblePixels'])
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['original', 'checkpoint', 'live'])
    mode = parser.parse_args().mode
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    directory = {'original': ROOT / 'scenes/trial', 'checkpoint': WORK / 'optics-checkpoint',
                 'live': ROOT / 'scenes/studies'}[mode]
    inputs = sources(mode, directory)
    scene, groups, defaults = prepare(mode, directory)
    if mode == 'live':
        from .quality import verify_imports
        modules = {Path(m.__file__).resolve() for k, m in tuple(sys.modules.items())
                   if k.startswith('scenes.studies.') and getattr(m, '__file__', None)}
        verify_imports(directory, inputs['sources']['revisions'], modules)
    fixed = build.evidence.measure(scene)
    evaluation = match_render_geometry(scene)
    graph = bpy.context.evaluated_depsgraph_get()
    evaluation.update(graph=graph.mode, blender=bpy.app.version_string,
                      build=bpy.app.build_hash.decode('ascii'))
    print(mode, fixed['geometrySHA256'], 'Tracing', WIDTH * HEIGHT, 'primary rays', flush=True)
    grid, pixels = first_surface(scene, graph)
    studies = {k: stats(scene, graph, groups[k], grid, pixels) for k in TARGETS}
    scale = scale_at_surfaces(scene, graph, groups) if mode == 'live' else None
    assert inputs == sources(mode, directory), 'Source changed during measurement'
    report = {
        'mode': mode, 'sourceRoot': directory.relative_to(ROOT).as_posix(), **inputs,
        'measurementSHA256': digest(Path(__file__).read_bytes().replace(b'\r\n', b'\n')),
        'settings': defaults, 'fixed': fixed, 'evaluation': evaluation,
        'width': WIDTH, 'height': HEIGHT,
        'measurement': 'Evaluated triangle counts include backs and occluded surfaces. Smooth and flat '
                       'refer to polygon shading flags. Visible pixels are first surface hits at pixel '
                       'centres, including reflective and transmissive surfaces, excluding volumes. '
                       'No shading, refraction, depth of field, bump, displacement or postprocessing pass.',
        'studies': studies, 'scale': scale
    }
    WORK.mkdir(exist_ok=True, parents=True)
    output = WORK / ('geometry-' + mode + '.json')
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + '\n',
                      encoding='utf-8')
    print(output, evaluation)
    for name, row in studies.items():
        print(name, {k: v for k, v in row.items() if k not in ('parts', 'materials', 'worldBoundsMm')})


if __name__ == '__main__':
    main()
