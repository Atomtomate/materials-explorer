"""Disposable Blender checks. From Studio run python -B -m scenes.studies.reading_lamp.check"""
import json
from math import radians
from pathlib import Path
import subprocess

import bpy
import bmesh
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector as V

from library.components.host_qa import bvh
from library.components.test_gauge import coordinates, transformed
from scenes.trial import lighting, reading, workshop as w
from . import render, study


STUDIO = Path(__file__).resolve().parents[3]
FOOT = V((526, 0, -54))
PIVOT = FOOT + w.UP * 270
BEAM = V((428, 215, -67))
TARGET = V((277, 0, 85))
DEFAULT = dict(angleDeg=0, shade='bell', finish='brass', reachMm=76)
TOL = .0005  # mm, for evaluated single-precision coordinates


def near(actual, expected, label='', tol=TOL):
    np.testing.assert_allclose(actual, expected, atol=tol, rtol=0, err_msg=label)


def validate(m):
    assert json.loads(json.dumps(study.DEFAULTS, allow_nan=False)) == DEFAULT
    assert study.resolve() == study.resolve({}) == DEFAULT
    assert study.resolve({'angleDeg': -1.5}) == {**DEFAULT, 'angleDeg': -1.5}
    bad = [[], False, 0, '', {'tilt': 0}, {'angleDeg': 4, 'power': 0},
           {'angleDeg': -12.0001}, {'angleDeg': 12.0001}, {'reachMm': 69.99},
           {'reachMm': 82.01}, {'finish': 'gold'}, {'shade': 'drum'}]
    bad += [{k: v} for k in DEFAULT for v in
            ([], {}, True, None, '0', float('nan'), float('inf'), -float('inf'))]
    before = len(bpy.data.objects), len(bpy.data.materials)
    for settings in bad:
        try:
            study.build(m, settings)
        except ValueError:
            continue
        raise AssertionError(f'Accepted {settings}')
    assert (len(bpy.data.objects), len(bpy.data.materials)) == before
    print(f'{len(bad)} invalid inputs rejected before construction')


def shader_state(m):
    """Track shared identities, shader values and wiring, independent of user counts."""
    def value(v):
        return tuple(v) if hasattr(v, '__len__') and not isinstance(v, str) else v

    def inputs(node):
        return tuple((s.identifier, value(s.default_value)) for s in node.inputs if hasattr(s, 'default_value'))

    return {k: (mat.as_pointer(), mat.name, tuple(mat.diffuse_color), mat.cycles.emission_sampling,
                [(n.name, n.bl_idname, inputs(n)) for n in mat.node_tree.nodes],
                [(l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier)
                 for l in mat.node_tree.links]) for k, mat in m.items()}


def points(obj):
    mesh = obj.to_mesh()
    try:
        return transformed(coordinates(mesh), obj.matrix_world)
    finally:
        obj.to_mesh_clear()


def closed(obj):
    shell = bmesh.new()
    try:
        shell.from_mesh(obj.data)
        assert all(e.is_contiguous and e.is_manifold for e in shell.edges), obj.name
        assert shell.calc_volume(signed=True) > 0, obj.name
    finally:
        shell.free()


def original(m):
    """Measure the unchanged object in the same scene before mounting its replacement."""
    before = set(bpy.context.scene.objects)
    reading.lamp(m)
    bpy.context.view_layer.update()
    g = bpy.context.evaluated_depsgraph_get()
    parts = set(bpy.context.scene.objects) - before
    result = {('foot' if o.name == 'Lamp foot' else o.name): points(o.evaluated_get(g)) for o in parts}
    bpy.data.batch_remove(ids=list(parts))
    return result


def host(m):
    """Use the host's actual stock, shaped desk, porcelain, book and reading panel."""
    with w.section('03 · Writing table'):
        reading.table(m)
        reading.optics(m)
        before = set(bpy.context.scene.objects)
        reading.cup(m)
        cup = set(bpy.context.scene.objects) - before
        shared = shader_state(m)
        default = capture(m)
        assert shared == shader_state(m)
        assert default[2]['foot'].name == 'Lamp foot'
    with w.section('04 · Atlas'):
        reading.atlas(m)
    js = "const S=require('./scenes/model.js');console.log(JSON.stringify(S.resolve(S.create('00:00')).rig))"
    rig = json.loads(subprocess.check_output(['node', '-e', js], cwd=STUDIO))
    lighting.build(m, {'rig': rig, 'width': 960})
    bpy.context.view_layer.update()
    verify_reflector(m,default[2],rig['reading']['emission'])
    scene = bpy.context.scene
    g = bpy.context.evaluated_depsgraph_get()
    lamp = scene.objects['Reading lamp']
    near(lamp.location, BEAM)
    near((lamp.data.size, lamp.data.size_y, lamp.data.energy), (52, 52, rig['reading']['power']), tol=.1)
    for key, gain in [('bulb', 1), ('lining', .118)]:
        strength = m[key].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value
        near(strength, rig['reading']['emission'] * gain)
    desk = bvh(scene.objects['Walnut writing surface'].evaluated_get(g))
    crockery = np.vstack([points(o.evaluated_get(g)) for o in cup if o.name != 'Steam'])
    book = np.vstack([points(o.evaluated_get(g)) for o in bpy.data.collections['04 · Atlas'].objects])
    assert max(book[:, 1].max(), crockery[:, 1].max()) < 82
    leaves = [bvh(scene.objects[name].evaluated_get(g)) for name in ('Sheet', 'Sheet.001')]
    return default, desk, crockery, book, leaves, lamp


def verify_reflector(m,parts,emission):
    """Local scattering layers read the unchanged host dimmer after a relight."""
    layer, = [s.material for s in parts['shade'].material_slots if 'Cream vitreous' in s.material.name]
    glass = parts['bulb'].material_slots[1].material
    connections = [('bulb',glass,1), ('lining',layer,.118)]
    def socket(mat):
        return mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for k,coat,_ in connections:
        f, = coat.node_tree.animation_data.drivers
        assert f.driver.type == 'AVERAGE' and f.driver.is_valid
        variable, = f.driver.variables
        assert variable.type == 'SINGLE_PROP' and variable.targets[0].id == m[k]
    for gain in [emission,0,emission*.5,emission]:
        for key,local,rate in connections:
            socket(m[key]).default_value = gain*rate
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        for key,local,rate in connections:
            near(socket(local.evaluated_get(graph)).default_value,gain*rate)
    print('Both local layers follow the original light through on, off, half and on')



def capture(m, settings=None):
    before = set(bpy.context.scene.objects)
    root = study.build(m) if settings is None else study.build(m, settings)
    bpy.context.view_layer.update()
    assert set(root.children_recursive) | {root} == set(bpy.context.scene.objects) - before
    assert root['componentId'] == 'nocturne.reading-lamp@1' and root.type == 'EMPTY'
    assert {k: root[k] for k in DEFAULT} == {**DEFAULT, **(settings or {})}
    near(root.matrix_world.translation, FOOT)
    arm, = [o for o in root.children if o.get('jointId') == 'arm']
    near(arm.matrix_world.translation, PIVOT)
    g = bpy.context.evaluated_depsgraph_get()
    parts = {}
    for o in root.children_recursive:
        if o == arm:
            continue
        key = o['partId']
        assert key and key not in parts and o['slotId'] and o.active_material, o.name
        assert o.parent in (root, arm) and not o.hide_render, key
        parts[key] = o
    assert parts['foot'].name.startswith('Lamp foot')
    assert parts['bulb'].active_material == m['bulb']
    shade = parts['shade']
    used = {shade.material_slots[p.material_index].material for p in shade.data.polygons}
    assert m['lining'] in used and len(used) >= 2
    if settings is None or 'shade' in settings:
        closed(shade.evaluated_get(g))
        tree = bvh(shade.evaluated_get(g))
        assert not tree.overlap(tree), 'Shade self-intersection'
    xyz = {k: points(o.evaluated_get(g)) for k, o in parts.items()}
    assert all(len(q) and np.isfinite(q).all() for q in xyz.values())
    return root, arm, parts, xyz


def margin(cloud):
    return (w.WIDTH / 2 - w.FOCAL * cloud[:, 0] / (w.EYE.z - cloud[:, 2])).min()


def placement(xyz, desk, cup, book):
    foot = xyz['foot']
    near((foot.max(0)[[0, 2]] + foot.min(0)[[0, 2]]) / 2, (526, -54))
    contacts = foot[np.abs(foot[:, 1]) < TOL]
    assert len(contacts) >= 3
    gaps = [abs(y - desk.ray_cast((x, 4, z), (0, -1, 0))[0].y) for x, y, z in contacts]
    assert max(gaps) < TOL
    n = np.asarray((FOOT - reading.TEA).normalized())
    r = np.linalg.norm((foot - FOOT)[:, [0, 2]], axis=1).max()
    clearance = (FOOT - reading.TEA).length - r - 53
    assert clearance > 22.7, clearance
    cloud = np.vstack(list(xyz.values()))
    assert cloud[:, 1].min() >= -TOL
    # Each part has to clear the obstacle vertically OR on a separating plane.
    def gap(other, normal):
        top, extent = other[:, 1].max(), (other @ normal).max()
        return min(max(q[:, 1].min() - top, (q @ normal).min() - extent) for q in xyz.values())

    cup_gap, book_gap = gap(cup, n), gap(book, np.array([1., 0., 0.]))
    assert min(cup_gap, book_gap) > 0
    right = margin(cloud)
    print(f'{len(xyz)} pieces / {len(cloud):,} vertices, bounds {cloud.min(0).round(2)} to {cloud.max(0).round(2)} mm')
    print(f'{len(contacts)} foot contacts, worst error {max(gaps):.6f} mm, saucer foot clearance {clearance:.3f} mm')
    print(f'Separating gaps to cup {cup_gap:.3f} mm, atlas {book_gap:.3f} mm, right margin {right:.2f} px at 1672 px')
    return clearance, right


def rotation(angle):
    return Matrix.Translation(PIVOT) @ Matrix.Rotation(radians(angle), 4, 'Z') @ Matrix.Translation(-PIVOT)


def optical(parts, angle):
    result = rotation(angle)
    near(parts['shade'].matrix_world.translation, result @ reading.LAMP)
    near(parts['bulb'].matrix_world.translation, result @ reading.BULB)


def aperture(parts, xyz, lamp):
    """Conservative clearance of the complete rectangular area emitter.

    The largest axial and radial coordinates of the rectangle occur at its
    corners. Clip each shade face at that axial height. Projection onto a unit
    radial vector gives a lower bound on radius everywhere on a clipped face.
    """
    shade = parts['shade']
    local = shade.matrix_world.inverted()
    corners = np.array([local @ lamp.matrix_world @ V((sx * lamp.data.size / 2, sy * lamp.data.size_y / 2, 0))
                        for sx in (-1, 1) for sy in (-1, 1)])
    top = corners[:, 2].max()
    radius = np.linalg.norm(corners[:, :2], axis=1).max()
    stock = shade.data
    assert len(stock.loops) == len(stock.polygons) * 4 and all(len(p.vertices) == 4 for p in stock.polygons)
    indices = np.empty(len(stock.loops), dtype='i')
    stock.loops.foreach_get('vertex_index', indices)
    q = transformed(xyz['shade'], local)[indices.reshape(-1, 4)]
    direction = q[:, :, :2].mean(1)
    direction /= np.linalg.norm(direction, axis=1)[:, None]
    r = np.einsum('ijk,ik->ij', q[:, :, :2], direction)
    h = q[:, :, 2]
    cross = (h <= top) != (np.roll(h, 1, 1) <= top)
    f = (top - h[cross]) / (np.roll(h, 1, 1)[cross] - h[cross])
    ring = r[cross] + f * (np.roll(r, 1, 1)[cross] - r[cross])
    free = min(r[h <= top].min(), ring.min())
    normal = lamp.matrix_world.to_3x3() @ w.FRONT
    plane = normal.dot(reading.BULB - lamp.matrix_world.translation)
    globe = np.linalg.norm(xyz['bulb'] - reading.BULB, axis=1).max()
    near(globe, 14)
    assert plane - globe > 2 and free - radius > 7
    # The truncated globe terminates on the first ring of its offset neck.
    bulb, neck, socket = [transformed(xyz[k], local) for k in ('bulb', 'globe.neck', 'socket')]
    near(bulb[bulb[:, 2] > bulb[:, 2].max() - TOL], neck[neck[:, 2] < neck[:, 2].min() + TOL])
    near(neck[:, 2].max(), socket[:, 2].min())
    print(f'52 x 52 mm panel, distance to bulb centre {plane:.3f} mm, glass clearance {plane-globe:.3f} mm')
    print(f'Panel top {top:.3f} mm, radius {radius:.3f} mm, clear aperture >= {free:.3f} mm, '
          f'radial clearance >= {free-radius:.3f} mm')


def beam(root, parts, angle, light, leaves):
    original = light.matrix_world.copy()
    power = light.data.energy
    study.aim_light(root, light)
    study.aim_light(root, light)  # re-binding must not double the angle
    bpy.context.view_layer.update()
    near(light.matrix_world, rotation(angle) @ original)
    assert light.data.energy == power
    if angle == 0:
        assert light.matrix_world == original and light.parent is None
    origin = light.matrix_world.translation
    ray = light.matrix_world.to_3x3() @ V((0, 0, -1))
    assert ray.y < 0
    plane = origin - ray * (origin.y / ray.y)
    if angle == 0:
        near(plane, TARGET)
    g = bpy.context.evaluated_depsgraph_get()
    hits = [(t, side, p) for side, leaf in zip(('left', 'right'), leaves)
            for p, _, _, t in [leaf.ray_cast(origin, ray)] if p is not None]
    distance, side, page = min(hits)
    for k, obj in parts.items():
        hit = bvh(obj.evaluated_get(g)).ray_cast(origin, ray, distance)[0]
        assert hit is None, (k, hit)
    print(f'{angle:+g} deg beam at desk {np.array(plane).round(2)}, {side} page {np.array(page).round(2)} mm')
    light.parent = None
    light.matrix_world = original
    bpy.context.view_layer.update()


def examples(leaves, light):
    """Reproject rays from the actual beam camera, checking the offline guide."""
    jobs = render.examples()
    js = "console.log(JSON.stringify(require('./scenes/studies/reading_lamp/examples.js')))"
    book = json.loads(subprocess.check_output(['node', '-e', js], cwd=STUDIO))
    scene = bpy.context.scene
    render.room_build.camera(scene)
    scene.render.resolution_x = render.SIZES['beam']
    render.frame(scene, 'beam', scene.render.resolution_x)
    bpy.context.view_layer.update()

    def uv(p):
        x, y, depth = world_to_camera_view(scene, scene.camera, p)
        assert depth > 0
        return x, 1 - y

    count, aim, saved = 0, set(), {}
    for view in book['views']:
        for frame in view['frames']:
            key = frame['id']
            expected = jobs[f"{view['id']}-{key}"]
            assert frame['settings'] == saved.setdefault(key, expected) == expected, key
            if frame.get('diagnostic'):
                assert frame['method'] == render.DIAGNOSTICS[key] and expected is None
            elif key == 'original':
                assert expected is None
            else:
                assert study.resolve(expected) == expected, key
                assert (expected == DEFAULT) == (key == 'atlas'), key
            count += 1
            if view['id'] != 'beam':
                continue
            angle = expected['angleDeg']
            transform = rotation(angle) @ light.matrix_world
            origin = transform.translation
            ray = transform.to_3x3() @ V((0, 0, -1))
            strikes = [leaf.ray_cast(origin, ray) for leaf in leaves]
            page = min((h for h in strikes if h[0] is not None), key=lambda h: h[3])[0]
            near(frame['ray'], [uv(origin), uv(page)], frame['id'], tol=.000006)
            aim.add(angle)
    assert aim == {-12, 0, 12} and count == len(jobs)
    print(f'{count} saved frames agree with render settings. All three beam guides match camera projection')


def check_motion(arm, parts, xyz, angle):
    """Broad-phase boxes, then evaluated triangle tests across the two bodies."""
    g = bpy.context.evaluated_depsgraph_get()
    bounds = {k: (q.min(0), q.max(0)) for k, q in xyz.items()}
    cache = {}

    def tree(k):
        if k not in cache:
            cache[k] = bvh(parts[k].evaluated_get(g))
        return cache[k]

    moving = {k for k, o in parts.items() if o.parent == arm}
    fixed = set(parts) - moving
    for k in moving:
        lo, hi = bounds[k]
        assert lo[1] > 82, (angle, k, 'below book / cup envelope')
        for j in fixed:
            a, b = bounds[j]
            if np.any(a >= hi - TOL) or np.any(lo >= b - TOL):
                continue
            if k == 'pivot.tongue' and (angle, j) in [(12, 'pivot.left'), (-12, 'pivot.right')]:
                continue  # designed face contact, measured below
            assert not tree(k).overlap(tree(j)), (angle, k, j)


def samples(parts, xyz):
    """Vertex-to-surface distances at the shortest reach and raised stop."""
    g = bpy.context.evaluated_depsgraph_get()
    for nearby, keys in [('weight', ['stem', 'stem.collar.2']),
                         ('ferrule', ['stem.gland', 'pivot.cheek']),
                         ('rod', ['stem.crank', 'pivot.cheek', 'pivot.fibre'])]:
        for key in keys:
            target = bvh(parts[key].evaluated_get(g))
            gap = min(target.find_nearest(pt)[3] for pt in xyz['balance.' + nearby])
            assert gap > 0
            print(f'70 mm / -12 deg, {nearby} to {key}, nearest sampled distance {gap:.3f} mm')


def clutch(xyz):
    pin, wheel = [xyz[k] - PIVOT for k in ('pivot.pin', 'pivot.wheel')]
    # Measure only the section through the wheel, before the larger threaded end.
    order = pin[:, 2].argsort()
    heights = np.clip(pin[:, 2], wheel[:, 2].min(), wheel[:, 2].max())
    radius = np.interp(heights, pin[order, 2], np.linalg.norm(pin[order, :2], axis=1)).max()
    bore = np.linalg.norm(wheel[:, :2], axis=1).min()
    near((radius, bore), (3.9, 4))
    near(xyz['pivot.fibre'][:, 2].max(), xyz['pivot.wheel'][:, 2].min())
    near(xyz['pivot.pad'][:, 2].min(), xyz['pivot.wheel'][:, 2].max())
    print(f'Pin diameter {2*radius:.2f} mm, bore diameter {2*bore:.2f} mm, both drag faces seated')


def screw(parts):
    """Probe the precision head itself, excluding any backing, washer or inlay."""
    head = parts['pivot.screw'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    closed(head)
    tree = bvh(head)
    assert not tree.overlap(tree), 'Self-intersecting pivot screw'
    q = points(head) - PIVOT
    diameter = 2 * np.linalg.norm(q[:, :2], axis=1).max()
    near(diameter, 8.6, tol=.04)
    near(q[:, 2].max(), 17.15, tol=.08)
    along = Matrix.Rotation(.69, 3, 'Z') @ w.RIGHT
    across = w.FRONT.cross(along)

    def axial(x, y):
        source = PIVOT + along * x + across * y + w.FRONT * 20
        point, normal, _, _ = tree.ray_cast(source, -w.FRONT)
        assert point is not None and normal.z > 0, (x, y, 'open screw head')
        return point.z - PIVOT.z

    floor = axial(0, 0)
    near(floor, 16.37, tol=.05)
    near([axial(x, 0) for x in (-2.4, 2.4)], floor, tol=.03)
    depth = min(axial(0, y) for y in (-.8, .8)) - floor
    ends = min(axial(x, 0) for x in (-3.65, 3.65)) - floor
    assert depth > .55 and ends > .1, (depth, ends)
    # Inside the recess, below the chamfer, all four rays must meet a wall.
    walls = []
    for axis, target in ((along, 3.2), (across, .4)):
        spans = []
        for sign in (-1, 1):
            direction = sign * axis
            _, normal, _, distance = tree.ray_cast(PIVOT + w.FRONT * (floor + .10), direction)
            assert distance is not None and normal.dot(direction) < -.7, 'Missing slot wall'
            near(distance, target, tol=.05)
            spans.append(distance)
        walls.append(sum(spans))
    print(f'Closed screw head {diameter:.3f} mm, slot {walls[0]:.3f} x {walls[1]:.3f} mm, '
          f'floor {floor:.3f} mm, shoulder depth {depth:.3f} mm, end rise >= {ends:.3f} mm')


def small_caps(parts):
    """Test both stop fasteners and all four foot screws in their own fitted frames."""
    graph = bpy.context.evaluated_depsgraph_get()
    sizes = [('pivot.left.bolt', 1.56, .71), ('pivot.right.bolt', 1.56, -.71)]
    sizes += [(f'foot.screw.{i}', 2, -.5555 + np.pi * (i + .5) / 2) for i in range(4)]
    result = {}
    for key, radius, angle in sizes:
        cap = parts[key].evaluated_get(graph)
        closed(cap)
        tree = bvh(cap)
        assert not tree.overlap(tree), key
        scale = radius / 4.3
        mount = cap.matrix_world
        axis = mount.to_3x3() @ w.FRONT
        turn = mount.to_3x3() @ Matrix.Rotation(angle, 3, 'Z')
        seat = parts[key + '.seat'].evaluated_get(graph)
        near(mount, seat.matrix_world)
        near(coordinates(cap.data)[:, 2].min(), .19)
        near(coordinates(seat.data)[:, 2].max(), .19)

        def height(x, y):
            source = mount.translation + turn @ V((x * scale, y * scale, 2))
            _, _, face, distance = tree.ray_cast(source, -axis)
            assert face is not None, (key, 'open slot')
            return 2 - distance, cap.data.polygons[face].material_index

        floor, slot = height(0, 0)
        near(floor, .19 + .34 * scale)
        for x, y in ((0, .8), (0, -.8), (3.65, 0), (-3.65, 0)):
            h, surface = height(x, y)
            assert surface != slot and h > floor + .3 * scale, key
        result[key] = height(0, .8)[0] - floor
    return result


def backing(parts, xyz):
    """Measure the socket bearing land and the axial seat under the pivot head."""
    local = parts['socket'].matrix_world.inverted()
    nut = transformed(xyz['socket.nut'], local)
    bottom, top = nut[:, 2].min(), nut[:, 2].max()
    nut_height = top - bottom
    near((bottom, top, nut_height), (32.54, 33.85, 1.31))

    def spanning(key, radius):
        # A vertical edge at every azimuthal station must span the full nut.
        mesh = parts[key].evaluated_get(graph).data
        indices = np.empty(len(mesh.edges) * 2, dtype='i')
        mesh.edges.foreach_get('vertices', indices)
        edges = transformed(xyz[key], local)[indices.reshape(-1, 2)]
        span = edges[(edges[:, :, 2].min(1) <= bottom + TOL) & (edges[:, :, 2].max(1) >= top - TOL)]
        assert len(span) > 2
        near(span[:, 0, :2], span[:, 1, :2])
        near(np.linalg.norm(span[:, 0, :2], axis=1), radius)
        a = np.sort(np.arctan2(span[:, 0, 1], span[:, 0, 0]))
        steps = np.diff(np.r_[a, a[0] + 2 * np.pi])
        near(steps, 2 * np.pi / len(a), tol=.00002)
        return steps.max()

    graph = bpy.context.evaluated_depsgraph_get()
    spanning('socket', 10)
    gap = 10.02 * np.cos(spanning('socket.nut', 10.02) / 2) - 10
    assert gap > .014  # The 96-sided control has a 0.0146 mm lower bound, the final 192-sided nut 0.0186.
    well, seat = [xyz[k] - PIVOT for k in ('pivot.well', 'pivot.screw.seat')]
    near([np.linalg.norm(q[:, :2], axis=1).min() for q in (well, seat)], 3.79)
    near([well[:, 2].max(), seat[:, 2].min()], 15.79)
    # Probe the two mating flats from opposite sides, just inside both edges.
    for key, sign in [('pivot.well', -1), ('pivot.screw.seat', 1)]:
        tree = bvh(parts[key].evaluated_get(graph))
        for r in (3.81, 4.12, 4.47):
            for a in np.arange(16) * np.pi / 8:
                contact = PIVOT + V((r*np.cos(a), r*np.sin(a), 15.79))
                direction = w.FRONT * sign
                near(tree.ray_cast(contact - direction, direction)[3], 1)
    return dict(nutHeightMm=float(nut_height), landDiameterMm=20, minimumGapMm=float(gap),
                pivotBoreRadiusMm=3.79, pivotBackingHeightMm=15.79)


def index_error(ref, actual, angle):
    """Track the opposite graduation from the zero pose to the stationary tip."""
    def bearing(q):
        return np.degrees(np.arctan2(q[:, 0], -q[:, 1]))

    pointer = actual['pivot.fiducial'] - PIVOT
    tip = pointer[pointer[:, 1] <= pointer[:, 1].min() + TOL]
    target = bearing(tip).mean()
    near(target, 0, tol=.001)
    key = 'pivot.' + {0: 'zero', 4: 'scale', 8: 'scale', 12: 'ends'}[abs(angle)]
    # Identify the same evaluated vertices before and after the movement.
    select = np.abs(bearing(ref[key] - PIVOT) + angle) < 1.99
    assert select.any(), (angle, key)
    arc = bearing(actual[key][select] - PIVOT)
    error = (arc.min() + arc.max()) / 2 - target
    assert arc.min() < target < arc.max() and abs(error) < .001, (angle, error)
    return abs(error)


def index_support(parts, xyz):
    tip, riser = xyz['pivot.fiducial'], xyz['pivot.riser']
    near(tip[:, 2].max(), riser[:, 2].min())
    # A probe through the common footprint must find the tip, its stand-off
    # and the captive plate in that order. The riser seats into the plate.
    graph = bpy.context.evaluated_depsgraph_get()
    source = PIVOT - w.UP * 10.8  # On the flat, inside the plate's rim bevel.
    heights = [bvh(parts['pivot.' + k].evaluated_get(graph)).ray_cast(source, w.FRONT)[3]
               for k in ('fiducial', 'riser', 'plate')]
    near(heights, (7.24, 7.69, 8.52))
    assert riser[:, 2].max() > PIVOT.z + heights[-1]
    scale = np.vstack([xyz['pivot.' + k] for k in ('zero', 'scale', 'ends', 'rule')])
    gap = tip[:, 2].min() - scale[:, 2].max()
    near(gap, .18)
    print(f'Stationary tip thickness {np.ptp(tip[:, 2]):.3f} mm, axial scale clearance {gap:.3f} mm')


def sweep(default, leaves):
    """Measure actual constrained meshes, including attempts past each limit."""
    root, arm, parts, ref = default
    limit, = [c for c in arm.constraints if c.type == 'LIMIT_ROTATION']
    assert limit.owner_space == 'LOCAL' and limit.use_limit_z
    near((limit.min_z, limit.max_z), (radians(-12), radians(12)), tol=1e-6)
    moving = {k for k, o in parts.items() if o.parent == arm}
    assert {'shade', 'bulb', 'balance.weight', 'pivot.tongue'} <= moving
    fixed = set(parts) - moving
    assert {'foot', 'pivot.left', 'pivot.right'} <= fixed
    g = bpy.context.evaluated_depsgraph_get()
    gaps = []
    margins = []
    errors, stops = [], []
    for requested in range(-13, 14):
        arm.rotation_euler.z = radians(requested)
        bpy.context.view_layer.update()
        angle = min(12, max(-12, requested))
        pose = rotation(angle)
        optical(parts, angle)
        actual = {}
        for key in parts:
            pts = points(parts[key].evaluated_get(g))
            expected = transformed(ref[key], pose) if key in moving else ref[key]
            near(pts, expected, key)
            actual[key] = pts
        check_motion(arm, parts, actual, angle)
        margins.append(margin(np.vstack(list(actual.values()))))
        if requested % 4 == 0:
            errors.append(index_error(ref, actual, angle))
        if root['reachMm'] == 70 and requested == -12:
            samples(parts, actual)
        # Check both stop faces as planes through the +Z spindle. A real stop
        # reaches zero at travel's end and clears the tongue everywhere else.
        tongue = actual['pivot.tongue'] - PIVOT
        for sign, side in ((-1, 'right'), (1, 'left')):
            normal = Matrix.Rotation(radians(sign * 17), 3, 'Z') @ (w.RIGHT * sign)
            stop = actual['pivot.' + side] - PIVOT
            stop_edge = (stop @ np.array(normal)).max()
            near(stop_edge, 0)
            gap = (tongue @ np.array(normal)).min() - stop_edge
            assert gap >= -TOL, (sign, angle, gap)
            if angle * sign == 12:
                near(gap, 0)
                stops.append(abs(gap))
                # The two faces must also overlap axially and radially.
                for field in (lambda q: q[:, 2], lambda q: np.linalg.norm(q[:, :2], axis=1)):
                    a, b = field(stop), field(tongue)
                    assert min(a.max(), b.max()) - max(a.min(), b.min()) > 1
            elif abs(angle) < 12:
                assert gap > 0
                gaps.append(gap)
        origin = pose @ BEAM
        ray = (pose @ TARGET - origin).normalized()
        assert any(leaf.ray_cast(origin, ray)[0] is not None for leaf in leaves), angle
    arm.rotation_euler.z = 0
    bpy.context.view_layer.update()
    assert min(margins) > 0
    assert len(errors) == 7 and len(stops) == 4
    print(f'Peak index error across seven readings {max(errors):.6f} deg, '
          f'peak stop contact error including overruns {max(stops):.6f} mm')
    print(f"{root['reachMm']} mm reach, {len(moving)} moving and {len(fixed)} fixed pieces, "
          f'25 angles and both overruns clamped. Interior sampled stop gap {min(gaps):.3f} mm minimum, '
          f'right margin {min(margins):.2f} px minimum')


def surfaces(parts):
    """Compare recipes independently of Blender names and allocated data-block addresses."""
    used = {slot.material for part in parts.values() for slot in part.material_slots}
    states = shader_state({m: m for m in used})
    return {k: [states[s.material][2:] for s in o.material_slots] for k, o in parts.items()}


def variants(m, default, leaves, light):
    _, arm, parts, ref = default
    stock = surfaces(parts)
    finishes = [stock['shade']]
    extremes = [dict(angleDeg=a, reachMm=b) for a in (-12, 12) for b in (70, 82)]
    for settings in [DEFAULT.copy(), {'shade': 'dome'}, {'shade': 'cone'},
                     {'finish': 'ink'}, {'finish': 'jade'}, {'reachMm': 70}, {'reachMm': 82},
                     {'angleDeg': -12}, {'angleDeg': 12}, {'angleDeg': 3.25}, *extremes]:
        value = settings.copy()
        trial = capture(m, settings)
        root, joint, built, actual = trial
        assert settings == value and study.DEFAULTS == DEFAULT
        assert set(built) == set(parts)
        changed = set()
        angle = value.get('angleDeg', 0)
        optical(built, angle)
        check_motion(joint, built, actual, angle)
        appearance = surfaces(built)
        if value.get('finish', 'brass') != 'brass':
            assert {k for k in stock if stock[k] != appearance[k]} == {'shade'}
            assert appearance['shade'] not in finishes
            finishes.append(appearance['shade'])
        else:
            assert stock == appearance
        for k, o in built.items():
            assert o['slotId'] == parts[k]['slotId']
            assert (o.parent == joint) == (parts[k].parent == arm)
            expected = transformed(ref[k], rotation(angle)) if o.parent == joint else ref[k]
            if expected.shape != actual[k].shape or not np.allclose(expected, actual[k], rtol=0, atol=TOL):
                changed.add(k)
        if value.get('shade', 'bell') != 'bell':
            assert 'shade' in changed and all(k.startswith('shade') for k in changed), changed
            aperture(built, actual, light)
        elif value.get('reachMm', 76) != 76:
            assert 'balance.weight' in changed and all(k.startswith('balance') for k in changed), changed
            axis = built['balance.rod'].matrix_world.to_3x3() @ w.FRONT
            near(built['balance.weight'].matrix_world.translation, PIVOT + axis * value['reachMm'])
            for key in changed:
                delta = actual[key] - transformed(ref[key], rotation(angle))
                near(delta - np.asarray(axis) * (value['reachMm'] - 76), 0, key)
            if not angle:
                sweep(trial, leaves)
        else:
            assert not changed, changed
        if angle and 'reachMm' not in value:
            beam(root, built, angle, light, leaves)
        bpy.data.batch_remove(ids=[root, *root.children_recursive])
    print('Independent angle, finish, shade and reach, full settings replay and persistent part IDs passed')


def main():
    if not __debug__:
        raise RuntimeError('Run without -O so assertions are active.')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = w.materials()
    m['bulb'] = w.emittance('Reading light', (1, .41, .105), 0)
    validate(m)
    baseline = original(m)
    default, desk, cup, book, leaves, light = host(m)
    shared = shader_state(m)
    near(reading.LAMP, (440, 230, -70))
    near(reading.BULB, (435, 233, -67))
    print('Original')
    gap, _ = placement(baseline, desk, cup, book)
    print('Replacement')
    new_gap, margin = placement(default[3], desk, cup, book)
    assert new_gap >= gap - TOL and margin > 0
    aperture(default[2], default[3], light)
    clutch(default[3])
    screw(default[2])
    caps = small_caps(default[2])
    print(f'{len(caps)} seated screw caps, measured shoulder depths '
          f'{min(caps.values()):.3f} to {max(caps.values()):.3f} mm')
    seat = backing(default[2], default[3])
    print(f"Nut on a 20 mm land for {seat['nutHeightMm']:.3f} mm, radial clearance >= "
          f"{seat['minimumGapMm']:.5f} mm. Pivot seat backed at 15.79 mm to a nominal 3.79 mm bore radius")
    index_support(default[2], default[3])
    beam(default[0], default[2], 0, light, leaves)
    examples(leaves, light)
    sweep(default, leaves)
    variants(m, default, leaves, light)
    assert shared == shader_state(m)
    print(f'Blender {bpy.app.version_string}, shared shader data and optical bindings preserved')


if __name__ == '__main__':
    main()
