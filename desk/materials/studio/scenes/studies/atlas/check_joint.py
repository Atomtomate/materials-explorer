"""Audit the atlas leather on an unlinked, exactly welded copy in millimetres.

From Studio, with the same Python environment as fit.py:
    python -B -m scenes.studies.atlas.check_joint
"""
import json
from collections import defaultdict

import bpy  # Import before bmesh in the standalone Python environment.
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree


BOARDS = ('board.left', 'board.right')
CAPS = ('cap.head', 'cap.tail')
PARTS = (*BOARDS, 'spine', *CAPS)
JOINTS = {(board, part) for board in BOARDS for part in ('spine', *CAPS)}
JOINTS.update(('spine', cap) for cap in CAPS)


def _require(ok, message):
    if not ok:
        raise AssertionError(message)


def _triangles(parts):
    """Use Blender's actual tessellation, keeping names and source face IDs."""
    by_point, positions, triangles, sources = {}, {}, [], []
    frame = parts['spine'].matrix_world
    for name in PARTS:
        obj = parts[name]
        _require(obj.type == 'MESH' and obj.matrix_world[:] == frame[:],
                 f'{name} must share the local frame of the spine')
        data = obj.data
        xyz = [v.co[:] for v in data.vertices]
        _require(xyz and np.isfinite(xyz).all(), f'{name} has missing or invalid coordinates')
        _require(len(set(xyz)) == len(xyz), f'{name} has duplicate vertices within one surface')
        _require(not any(e.is_loose for e in data.edges), f'{name} has loose edges')
        # An exact key prevents a tolerance weld from concealing a sliver of air.
        ids = [by_point.setdefault(p, len(by_point)) for p in xyz]
        positions[name] = dict(zip(ids, xyz))
        used = set()
        for tri in data.loop_triangles:
            face = tuple(ids[i] for i in tri.vertices)
            used.update(face)
            triangles.append(face)
            sources.append((name, tri.polygon_index))
        _require(len(used) == len(ids), f'{name} has {len(ids)-len(used)} loose vertices')
    return list(by_point), positions, triangles, sources


def _topology(bm, xyz, positions, triangles, sources):
    vertices = [bm.verts.new(p) for p in xyz]
    for tri, source in zip(triangles, sources):
        try:
            face = bm.faces.new([vertices[i] for i in tri])
        except ValueError as exc:
            raise AssertionError(f'Duplicate triangle at {source}') from exc
        _require(face.calc_area() > 0., f'Zero area at {source}')
    bm.verts.index_update()
    bm.faces.index_update()
    bm.normal_update()
    seams = defaultdict(list)
    for edge in bm.edges:
        adjacent = [sources[f.index] for f in edge.link_faces]
        if not edge.is_manifold or not edge.is_contiguous:
            issue = 'Bad winding' if edge.is_manifold else 'Open or branching seam'
            raise AssertionError(f'{issue} at {[v.co[:] for v in edge.verts]} on {adjacent}')
        a, b = [part for part, _ in adjacent]
        if a != b:
            pair = tuple(sorted((a, b), key=PARTS.index))
            _require(pair in JOINTS, f'Unexpected seam {pair}')
            seams[pair].append(edge)
    _require(seams.keys() == JOINTS, f'Missing seams {JOINTS-seams.keys()}')
    _require(all(v.is_manifold for v in vertices), 'Disconnected face fans at a welded vertex')
    reached, stack = set(), [vertices[0]]
    while stack:
        v = stack.pop()
        if v.index not in reached:
            reached.add(v.index)
            stack.extend(e.other_vert(v) for e in v.link_edges)
    _require(len(reached) == len(vertices), 'Leather contains detached shells')
    volume = bm.calc_volume(signed=True)
    _require(volume > 0., f'Inward leather shell, signed volume {volume} mm³')

    measured = {}
    for (a, b), edges in sorted(seams.items()):
        ids = {v.index for edge in edges for v in edge.verts}
        left, right = positions[a], positions[b]
        residual = max(max(abs(x-y) for x, y in zip(left[i], right[i])) for i in ids)
        measured[a+' / '+b] = dict(edges=len(edges), vertices=len(ids),
                                    lengthMm=round(sum(e.calc_length() for e in edges), 5),
                                    maxGapMm=residual)
    return dict(seams=measured, weldedVertices=len(vertices), weldedEdges=len(bm.edges),
                triangles=len(triangles), signedVolumeMm3=round(volume, 4),
                looseVertices=0, openEdges=0, nonManifoldVertices=0, reversedEdges=0)


def _intersections(xyz, triangles, sources):
    """Ignore incidental edge and corner contact, never a shared-face foldover.

    Blender supplies candidate triangle pairs. Test their interiors in double
    precision using separating axes, including in-plane axes for coplanar faces.
    The tiny inset only affects this overlap test, never the seam measurements.
    """
    tree = BVHTree.FromPolygons(xyz, triangles, all_triangles=True)
    pairs = np.asarray([(a, b) for a, b in tree.overlap(tree) if a < b], dtype=int)
    coords = np.asarray(xyz)[np.asarray(triangles)]
    coords += (coords.mean(axis=1, keepdims=True)-coords)*1e-9
    collisions = set()
    for start in range(0, len(pairs), 4096):
        group = pairs[start:start+4096]
        a, b = coords[group[:, 0]], coords[group[:, 1]]
        origin = a[:, :1]
        a, b = a-origin, b-origin
        ea, eb = np.roll(a, -1, axis=1)-a, np.roll(b, -1, axis=1)-b
        na, nb = np.cross(ea[:, 0], ea[:, 1]), np.cross(eb[:, 0], eb[:, 1])
        axes = [na, nb]
        for i in range(3):
            axes.extend((np.cross(na, ea[:, i]), np.cross(nb, eb[:, i])))
            axes.extend(np.cross(ea[:, i], eb[:, j]) for j in range(3))
        hit = np.ones(len(group), dtype=bool)
        for axis in axes:
            u = np.einsum('ijk,ik->ij', a, axis)
            v = np.einsum('ijk,ik->ij', b, axis)
            hit &= (u.max(1) >= v.min(1)) & (v.max(1) >= u.min(1))
        collisions.update((int(i), int(j)) for i, j in group[hit])
    if collisions:
        detail = {}
        for i, j in sorted(collisions):
            point = coords[[i, j]].mean(axis=(0, 1))
            key = (sources[i][0], sources[j][0], 'left' if point[0] < 0 else 'right')
            detail.setdefault(key, []).append((sources[i][1], sources[j][1], point))
        lines = []
        for key, hits in detail.items():
            a, b, point = hits[0]
            lines.append(f'{key} {len(hits)} pairs, e.g. polygons {a} and {b} '
                         f'near {point.round(4).tolist()}')
        raise AssertionError('Leather intersections: ' + '; '.join(lines))
    return dict(bvhCandidates=len(pairs), penetratingPairs=0)


def _turn_in(parts):
    """Check the landing and the impressed lines on both ends of each board.

    Folded coplanar faces on a two-millimetre ledge can pass a test for
    penetrating shells. Inspect the direction of each flat triangle as well.
    """
    sides = defaultdict(list)
    for name in PARTS:
        if name == 'spine':
            continue
        mesh = parts[name].data
        edge = {v.index: v.co[:] for v in mesh.vertices
                if abs(v.co.x) == 23 and abs(v.co.z) > 150.8 and 2 <= v.co.y <= 7}
        for loop in mesh.loops:
            if loop.vertex_index in edge:
                normal = mesh.corner_normals[loop.index].vector.copy()
                sides[name, edge[loop.vertex_index]].append(normal)

    angles, grooves = [], []
    for (name, xyz), vectors in sides.items():
        if name not in BOARDS:
            continue
        mate = 'cap.head' if xyz[2] < 0 else 'cap.tail'
        _require((mate,xyz) in sides, 'Missing roll endpoint')
        error = max(a.angle(b) for a in vectors for b in sides[mate,xyz])
        angles.append(error)
        if abs(xyz[2]) < 151:
            grooves.append(error)
    _require(len(angles)==32 and len(grooves)==8, 'Unexpected tooling profile')
    _require(max(grooves) < np.deg2rad(.1) and max(angles) < np.deg2rad(3),
             'Shading split across the end of a fillet')

    count = 0
    for name in CAPS:
        mesh = parts[name].data
        for tri in mesh.loop_triangles:
            y = [mesh.vertices[i].co.y for i in tri.vertices]
            if y[0] in (2,7) and y[0] == y[1] == y[2]:
                _require(tri.normal.y * (1 if y[0]==7 else -1) > .999,
                         f'Flat foldover in {name}, triangle {tri.index}')
                count += 1
    _require(count > 0, 'No flat landings in the leather')
    return dict(landingTriangles=count, endpointCount=len(grooves),
                maxGrooveAngleDegrees=round(float(np.degrees(max(grooves))),4),
                maxTurnAngleDegrees=round(float(np.degrees(max(angles))),4))


def test(parts):
    """Accept evaluated partId → object entries. Leave all scene meshes intact."""
    xyz, positions, triangles, sources = _triangles(parts)
    copy = bmesh.new()
    try:
        result = _topology(copy, xyz, positions, triangles, sources)
    finally:
        copy.free()
    result.update(_intersections(xyz, triangles, sources))
    result['turn'] = _turn_in(parts)
    return result


if __name__ == '__main__':
    from . import cover

    objects = {}
    def add(obj, key, slot):
        objects[key] = obj

    leather = bpy.data.materials.new('Cover geometry check')
    cover.board(-1, 'left', leather, add)
    cover.board(1, 'right', leather, add)
    cover.back(leather, add)
    graph = bpy.context.evaluated_depsgraph_get()
    parts = {key: obj.evaluated_get(graph) for key, obj in objects.items()}
    print(json.dumps(test(parts), indent=2))
