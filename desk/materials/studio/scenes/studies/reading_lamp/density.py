"""Compare evaluated lamp geometry. From Studio run python -B -m scenes.studies.reading_lamp.density

Use --parts for per-part triangle counts or --json for the complete measurements.
The physical record retains control C. Production measures the current drop-in
independently. Its vsPhysical block lists changes from C, including zero-based
shade material slots. changedMaterialsByPart always compares with coarse.
No render, write or change to a saved Blender file. Assumes the default zero pose.
"""
import argparse
from hashlib import sha256
from itertools import zip_longest
import json

import bpy
from mathutils import Vector as V
import numpy as np

from library.components.host_qa import bvh
from library.components.test_gauge import coordinates, transformed
from scenes.trial import workshop as w
from . import check, render, study


WIDTH = 1440  # common comparison gate for shade and pivot
TUBES = {'neck': 'shade', 'stem.crank': 'pivot'}


def array(collection, key, width, dtype='<i4'):
    values = np.empty((len(collection), width), dtype=dtype)
    collection.foreach_get(key, values.ravel())
    return values


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def angles(a, b):
    dots = (unit(a) * unit(b)).sum(axis=-1)
    return np.degrees(np.arccos(np.clip(dots, -1, 1)))


def bend(data, vertices):
    """Measure the evaluated section planes and circular chord errors, omitting both end caps."""
    spline, = data.splines
    centers = np.array([p.co.xyz for p in spline.points])
    n = len(centers)
    sides, remainder = divmod(len(vertices), n + 2)
    assert data.use_fill_caps and not remainder and sides >= 3
    rings = vertices[-n * sides:].reshape(n, sides, 3) - centers[:, None]
    check.near(np.linalg.norm(rings, axis=2), data.bevel_depth)
    axis = np.cross(rings[:, 0], rings[:, sides // 4])
    chords = (rings + np.roll(rings, -1, axis=1)) / 2
    return dict(stations=n, sides=sides, radiusMm=data.bevel_depth,
                peakBendTurnDeg=float(angles(axis[:-1], axis[1:]).max()),
                peakSectionChordErrorMm=float(data.bevel_depth - np.linalg.norm(chords, axis=2).min()))


def inspect_part(obj, graph):
    """Count loop triangles on the dependency graph, including bevels and swept curves."""
    part = obj.evaluated_get(graph)
    data = part.to_mesh()
    try:
        data.calc_loop_triangles()
        v = coordinates(data)
        tri = array(data.loop_triangles, 'vertices', 3)
        loops = array(data.loops, 'vertex_index', 1).ravel()
        normals = array(data.corner_normals, 'vector', 3, '<f4')
        assert len(tri) == len(data.loops) - 2 * len(data.polygons) > 0, obj.name
        assert np.isfinite(v).all() and np.isfinite(normals).all()
        # Ignore Blender's changing datablock suffixes. Include the object transform,
        # actual winding, face-to-slot assignments and evaluated split normals.
        digest = sha256()
        for field in (np.asarray(part.matrix_world, dtype='<f4'), v, tri, loops, normals,
                      array(data.polygons, 'loop_start', 1), array(data.polygons, 'material_index', 1)):
            digest.update(field.tobytes())
        record = dict(source=obj.type, modifiers=[m.type for m in obj.modifiers],
                      vertices=len(v), faces=len(data.polygons), triangles=len(tri),
                      slot=obj['slotId'], geometrySHA256=digest.hexdigest())
        if obj['partId'] in TUBES:
            record['bend'] = bend(obj.data, v)
        if obj['partId'] == 'bulb':
            # The frozen bulb has one shell. Each new face must lie entirely
            # on either the emitting core or the outer diffuser sphere.
            radii = np.linalg.norm(v, axis=1)
            runs = array(data.loop_triangles, 'material_index', 1)
            expected = [14.] if len(obj.material_slots) == 1 else [13.82, 14.]
            assert set(runs.ravel()) == set(range(len(expected)))
            check.near(radii[tri], np.broadcast_to(np.array(expected)[runs], tri.shape))
            record['radiiMm'] = expected
        if obj['partId'] == 'shade':
            return record, bell(v.astype(float), loops, normals)
        return record, None
    finally:
        part.to_mesh_clear()


def bell(xyz, loops, normals):
    """Measure the high point of the 24 ribs against the specified radial function.

    Compare XY normal azimuth only, since the shoulder has a separate axial slope.
    Roll measurements follow the actual outer meridian at local azimuth zero.
    """
    x, y, z = xyz.T
    r = np.hypot(x, y)
    ring = np.flatnonzero((np.abs(z - 22.5) < .0001) & (r > 39.8) & (r < 41))
    theta = np.arctan2(y, x)
    ring = ring[np.argsort(theta[ring])]
    a = theta[ring]
    assert len(a) >= 288 and len(a) % 24 == 0
    step = np.diff(np.r_[a, a[0] + np.pi * 2])
    check.near(step, 2 * np.pi / len(a), tol=1e-6)

    def radius(t):
        return 40.44 + .36 * (np.cos(24 * t) - .4)

    check.near(r[ring], radius(a))
    mid = a + step / 2
    ideal = np.column_stack((np.cos(mid), np.sin(mid))) * radius(mid)[:, None]
    points = xyz[ring, :2]
    chord = (points + np.roll(points, -1, axis=0)) / 2
    error = np.linalg.norm(chord - ideal, axis=1)
    total = np.zeros_like(xyz)
    np.add.at(total, loops, normals)
    normal = unit(total[ring])
    target = a + np.arctan2(.36 * 24 * np.sin(24 * a), radius(a))
    azimuth = np.column_stack((np.cos(target), np.sin(target)))

    meridian = (x > 50) & (np.abs(y) < .0001) & (z <= -5.56)
    curl_r = np.hypot(x - 52.57, z + 7.25)
    rolls = meridian & (np.abs(curl_r - 1.65) < .0001)
    hollow = rolls.sum() >= 9
    if not hollow:  # the previous solid bead has a freeform outer profile
        rolls = meridian & (x > 52.3)
    roll = xyz[rolls][:, [0, 2]]
    assert len(roll) >= 7
    edges = np.diff(roll, axis=0)
    metrics = dict(
        ribSections=len(a), samplesPerRib=len(a) // 24,
        peakRibChordErrorMm=float(error.max()),
        peakRibNormalStepDeg=float(angles(normal, np.roll(normal, -1, axis=0)).max()),
        peakRibNormalAzimuthErrorDeg=float(angles(normal[:, :2], azimuth).max()),
        rollSegments=len(edges), outerRadiusMm=float(r.max()),
        peakRollTurnDeg=float(angles(edges[1:], edges[:-1]).max()),
    )
    if hollow:
        inside = xyz[meridian & (np.abs(curl_r - .85) < .0001)][:, [0, 2]]
        check.near(np.linalg.norm(roll - inside[::-1], axis=1), .8)
        midpoint = (roll[:-1] + roll[1:]) / 2
        deviation = 1.65 - np.linalg.norm(midpoint - [52.57, -7.25], axis=1)
        metrics['peakRollChordErrorMm'] = float(deviation.max())
    return metrics, roll


def profile_change(a, b):
    """Symmetric maximum sampled vertex-to-segment distance in the roll meridian."""
    def deviation(p, line):
        edge = np.diff(line, axis=0)
        delta = p[:, None] - line[:-1]
        t = ((delta * edge).sum(-1) / (edge * edge).sum(-1)).clip(0, 1)
        return np.linalg.norm(delta - t[..., None] * edge, axis=-1).min(1).max()

    return float(max(deviation(a, b), deviation(b, a)))


def tube_reference(obj):
    """Recover the original cubic from its uniformly sampled Blender POLY path."""
    spline, = obj.data.splines
    path = transformed(np.asarray([p.co.xyz for p in spline.points]), obj.matrix_world)
    t = np.linspace(0, 1, len(path))
    coefficients = np.polynomial.polynomial.polyfit(t, path, 3)
    check.near(np.polynomial.polynomial.polyval(t, coefficients).T, path)
    return coefficients, obj.data.bevel_depth


def contour(obj, graph, reference, view):
    """Probe the true projected triangle boundary, with depth and gate checks.

    Cross(view, tangent) is both a screen direction and a normal to the ideal
    circular tube. Search outward along that line. A second ray against the
    complete lamp rejects edges that another fitting hides. Exclude the end
    eighths deliberately, since those go into ferrules, and keep only stations
    visible in every build when comparing the errors.
    """
    target, offset, span, aspect = render.SHOTS[view]
    back = V(offset).normalized()
    right = w.UP.cross(back).normalized()
    up = back.cross(right)
    tree = bvh(obj.evaluated_get(graph))
    coefficients, radius = reference
    derivative = np.polynomial.polynomial.polyder(coefficients)
    errors = {}
    for i, t in enumerate(np.linspace(.125, .875, 97)):
        center = V(np.polynomial.polynomial.polyval(t, coefficients))
        tangent = V(np.polynomial.polynomial.polyval(t, derivative))
        side = back.cross(tangent).normalized()
        for sign in (-1, 1):
            axis = side * sign
            start = center + back * 80
            offset = center + radius * axis - V(target)
            if abs(offset.dot(right)) >= span / 2 or abs(offset.dot(up)) >= span / (2 * aspect):
                continue
            lo, hi = radius * .65, radius * 1.35
            if (tree.ray_cast(start + lo * axis, -back)[0] is None or
                    tree.ray_cast(start + hi * axis, -back)[0] is not None):
                continue
            for _ in range(17):
                distance = (lo + hi) / 2
                if tree.ray_cast(start + distance * axis, -back)[0] is None:
                    hi = distance
                else:
                    lo = distance
            # Test a sliver on either side. An edge against another fitting
            # is not an exposed silhouette against the photographic sweep.
            cast = bpy.context.scene.ray_cast
            if cast(graph, start + (lo - .01) * axis, -back)[4] != obj:
                continue
            if cast(graph, start + (hi + .01) * axis, -back)[0]:
                continue
            errors[i, sign] = abs(radius - (lo + hi) * .5)
    return errors


def measure(builder, references):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = w.materials()
    m['bulb'] = w.emittance('Reading light', (1, .41, .105), 0)
    state = check.shader_state(m)
    root = builder(m)
    bpy.context.view_layer.update()
    assert state == check.shader_state(m), 'Changed shared stock'
    graph = bpy.context.evaluated_depsgraph_get()
    parts = {}
    records = {}
    for obj in root.children_recursive:
        if obj.type == 'EMPTY':
            continue
        key = obj['partId']
        assert key not in parts and not obj.hide_render
        parts[key] = obj
        records[key], detail = inspect_part(obj, graph)
        if detail is not None:
            metrics, roll = detail
    check.optical(parts, 0)
    assert parts['bulb'].active_material == parts['globe.neck'].active_material == m['bulb']
    shade = parts['shade'].evaluated_get(graph)
    assert any(parts['shade'].material_slots[f.material_index].material == m['lining']
               for f in shade.data.polygons)
    for key in ('shade', 'bulb'):
        shell = parts[key].evaluated_get(graph)
        check.closed(shell)
        tree = bvh(shell)
        assert not tree.overlap(tree), (key, 'self-intersection')
        del tree
    errors = {}
    for key, view in TUBES.items():
        if key not in references:
            references[key] = tube_reference(parts[key])
        errors[key] = contour(parts[key], graph, references[key], view)
    total = {field: sum(p[field] for p in records.values()) for field in ('vertices', 'faces', 'triangles')}
    record = dict(total=total, partCount=len(parts), parts=records, bell=metrics, contour={})
    if builder != study.checkpoint:
        support = ('socket', 'socket.nut', 'pivot.well', 'pivot.screw.seat')
        xyz = {k: check.points(parts[k].evaluated_get(graph)) for k in support}
        record['backing'] = check.backing(parts, xyz)
        record['smallCapDepthMm'] = check.small_caps(parts)
    return record, check.surfaces(parts), roll, errors


def production_delta(control, production, control_stock, production_stock):
    """Compare by stable part ID, allowing the entire drop-in to remain at C."""
    before, after = control['parts'], production['parts']
    assert before.keys() == after.keys() == control_stock.keys() == production_stock.keys()
    geometry = sorted(k for k in before if before[k]['geometrySHA256'] != after[k]['geometrySHA256'])
    materials = sorted(k for k in before if control_stock[k] != production_stock[k])
    assert set(geometry) <= {'shade','shade.chasing'}, ('Unexpected production geometry changes', geometry)
    assert set(materials) <= {'shade'}, ('Unexpected production finish changes', materials)
    for k in before:
        assert before[k]['slot'] == after[k]['slot'], (k, 'Slot ID changed')
        if k not in geometry:
            assert before[k] == after[k], (k, 'Part metadata changed')
    slots = zip_longest(control_stock['shade'], production_stock['shade'])
    return dict(geometryPartIds=geometry, materialPartIds=materials,
                shadeMaterialSlots=[i for i, (a, b) in enumerate(slots) if a != b],
                triangleDelta=production['total']['triangles'] - control['total']['triangles'])


def compare(builders):
    references = {}
    output = {}
    samples = {}
    for name, builder in builders.items():
        record, materials, roll, samples[name] = measure(builder, references)
        output[name] = record
        if name == 'checkpoint':
            base = record
            assert record['total']['triangles'] == 185752, 'Frozen geometry changed'
            continue
        assert set(record['parts']) == set(base['parts'])
        assert all(r['slot'] == base['parts'][k]['slot'] for k, r in record['parts'].items())
        if name == 'coarse':
            old_stock, coarse_roll = materials, roll
            continue
        changed = sorted(k for k in materials if materials[k] != old_stock[k])
        record['changedMaterialsByPart'] = changed
        if name == 'dense':
            assert not changed, ('Different material in geometry comparison', changed)
            record['rollVsCoarseMm'] = profile_change(coarse_roll, roll)
            assert record['total']['triangles'] > output['coarse']['total']['triangles']
        elif name == 'physical':
            assert changed, 'Expected physical finish changes'
            assert record['parts'] == output['dense']['parts'], 'Finish edit changed measured geometry'
            control_stock = materials
        elif name == 'production':
            record['vsPhysical'] = production_delta(output['physical'], record, control_stock, materials)
    for key, view in TUBES.items():
        # A production option must not alter the samples used to report A/B/C.
        common = set.intersection(*(set(data[key]) for name, data in samples.items() if name != 'production'))
        assert common, (key, 'No exposed contour')
        px = WIDTH / render.SHOTS[view][2]
        for name, record in output.items():
            assert common <= samples[name][key].keys(), (name, key, 'Control contour occluded')
            errors = np.array([samples[name][key][j] for j in common])
            record['contour'][key] = dict(view=view, widthPx=WIDTH, samples=len(common),
                maxErrorMm=float(errors.max()), maxErrorPx=float(errors.max() * px),
                p95ErrorPx=float(np.percentile(errors, 95) * px))
    return output


def main():
    if not __debug__:
        raise RuntimeError('Run without -O so assertions are active.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--parts', action='store_true')
    parser.add_argument('--checkpoint', action='store_true', help='measure only the frozen baseline')
    args = parser.parse_args()
    builders = {'checkpoint': study.checkpoint}
    if not args.checkpoint:
        builders.update(coarse=study.coarse, dense=study.dense, physical=study.control, production=study.build)
    records = compare(builders)
    if args.json:
        print(json.dumps(records, indent=2, allow_nan=False, sort_keys=True))
        return
    print('Blender', bpy.app.version_string, '| mesh counts after modifiers and curve conversion')
    print('Build        Parts  Vertices     Faces  Triangles  Neck px  Crank px   Rib mm   Roll mm')
    for name, value in records.items():
        total, contour, shade = value['total'], value['contour'], value['bell']
        roll = f"{shade['peakRollChordErrorMm']:.5f}" if 'peakRollChordErrorMm' in shade else '-'
        print(f"{name:<12} {value['partCount']:>5} {total['vertices']:>9,} {total['faces']:>9,} "
              f"{total['triangles']:>10,} {contour['neck']['maxErrorPx']:>8.3f} "
              f"{contour['stem.crank']['maxErrorPx']:>9.3f} {shade['peakRibChordErrorMm']:>8.5f} {roll:>9}")
    print(f'Peak errors on visible contours at {WIDTH} px and chord midpoints on the default bell.')
    if 'physical' in records:
        n = len(records['physical']['changedMaterialsByPart'])
        print(f'Coarse and dense share finishes. Physical changes finishes on {n} parts, with identical geometry.')
        delta = records['production']['vsPhysical']
        print('Production relative to physical (C) | geometry', delta['geometryPartIds'],
              '| materials', delta['materialPartIds'], '| shade slots', delta['shadeMaterialSlots'],
              '| triangle change', delta['triangleDelta'])
    if args.parts:
        print('partId'.ljust(24) + ''.join(k.rjust(14) for k in records))
        for key in sorted(records['checkpoint']['parts']):
            print(key.ljust(24) + ''.join(str(v['parts'][key]['triangles']).rjust(14) for v in records.values()))


if __name__ == '__main__':
    main()
