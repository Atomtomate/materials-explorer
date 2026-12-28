"""Default-pose mechanical check in mm. Run in a fresh Blender Python process.

From Studio run python -B -m scenes.studies.reading_lamp.examples.fitting.fit
with Studio and Blender's Python runtime on PYTHONPATH.
The stem and gland are solid seats, so margins describe outer coverage,
not bore clearance. No rendering, saved scene or host lighting is needed.
"""
import bpy
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree

from .hardware import coordinates
from scenes.studies.reading_lamp import study
from scenes.trial import workshop as w
from . import hardware


def near(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=.0005)


def triangles(mesh):
    mesh.calc_loop_triangles()
    ids = np.empty(3*len(mesh.loop_triangles), dtype='i')
    mesh.loop_triangles.foreach_get('vertices', ids)
    return ids.reshape(-1, 3)


def tube(obj, graph):
    part = obj.evaluated_get(graph)
    mesh = part.to_mesh()
    try:
        xyz = coordinates(mesh).astype(float)
        tri = triangles(mesh)
        edges = np.vstack([tri[:, [i, (i+1) % 3]] for i in range(3)])
        path, = part.data.splines
        centres = np.array([p.co.xyz for p in path.points])
        n = len(centres)
        sides, rem = divmod(len(xyz), n+2)
        assert not rem and part.data.use_fill_caps
        rings = xyz[-n*sides:].reshape(n, sides, 3)
        near(rings.mean(1), centres)
        radii=np.array([p.radius for p in path.points])*6.9
        assert radii.min()>=6.259 and radii.max()<=6.9001
        near(radii[[0,-1]],6.9)
        near(np.linalg.norm(rings-centres[:, None], axis=2), np.repeat(radii[:,None],sides,axis=1))
        m = np.array(part.matrix_world)
        near(m[:3, :3], np.eye(3))
        xyz += m[:3, 3]
        caps = rings[[0, -1]]
        print(f'  {n} rings x {sides} sides, centres at ends {caps.mean(1).round(5).tolist()}, '
              f'axial cap spans {np.ptp(caps[:, :, 1], axis=1).round(5).tolist()}')
        return xyz[edges], rings
    finally:
        part.to_mesh_clear()


def section(edges, y):
    """Include actual tessellation diagonals and coplanar vertices."""
    a, b = edges.transpose(1, 0, 2)
    cut = (a[:, 1] < y) != (b[:, 1] < y)
    v = b[cut]-a[cut]
    return np.vstack((a[cut]+v*((y-a[cut, 1])/v[:, 1])[:, None], a[a[:, 1] == y]))


def seat(part, edges, rings, low_end):
    """Bound the entire evaluated tube within each polygonal frustum.

    Side-plane slack is linear in XYZ. On each tube triangle clipped to a
    frustum the minimum must occur at an original vertex or a plane cut.
    """
    m = np.array(part.matrix_world)
    near(m[:3, :3], [[1,0,0],[0,0,1],[0,-1,0]])
    data = coordinates(part.data).astype(float)
    heights, counts = np.unique(data[:, 2], return_counts=True)
    sides = int(counts[0])
    assert np.all(counts == sides)
    profile = data.reshape(-1, sides, 3)
    near(profile[:, :, 2].mean(1), heights)
    radii = profile[:, 0, 0]
    step = 2*np.pi/sides
    t = step*np.arange(sides)
    near(profile[:, :, :2], radii[:, None, None]*np.stack((np.cos(t), np.sin(t)), axis=1))
    heights += m[1, 3]
    centre = m[[0, 2], 3]
    first, last = rings[0, :, 1].max(), rings[-1, :, 1].min()
    cuts = heights[(heights >= first) & (heights <= last)]
    key = part['partId']
    end = 0 if low_end else -1
    near(rings[end].mean(0)[[0, 2]], centre)
    print(f'  {key}, outer profile {sides} sides')
    if low_end:
        assert first < heights[-1] < last
        print(f'    minimum lower insertion {heights[-1]-first:.5f}')
    else:
        assert first < heights[0] < heights[-1] < last
        print(f'    minimum upper insertion {last-heights[0]:.5f}, past far lip {last-heights[-1]:.5f}')

    def margins(p):
        x, z = (p[:, [0, 2]]-centre).T
        r = np.hypot(x, z)
        envelope = np.interp(p[:, 1], heights, radii)
        angle = np.arctan2(z, x) % step - step/2
        slack = envelope*np.cos(step/2)-r*np.cos(angle)
        return r, envelope-r, slack

    keep = (rings[:, :, 1] >= heights[0]) & (rings[:, :, 1] <= heights[-1])
    cloud = [rings[keep]]
    for y in cuts:
        points = section(edges, y)
        cloud.append(points)
        r, gap, slack = margins(points)
        print(f'    y {y:.4f}, tube r {r.min():.5f}..{r.max():.5f}, '
              f'round gap {gap.min():+.5f}, facet margin {slack.min():+.5f}')
    p = np.vstack(cloud)
    r, gap, slack = margins(p)
    i = slack.argmin()
    print(f'    least facet margin {slack[i]:+.5f} at {p[i].round(5).tolist()}, '
          f'peak tube r {r.max():.5f}, least round gap {gap.min():+.5f}')
    offenders = np.nonzero(keep)[0][margins(cloud[0])[2] < -.0005]
    if len(offenders):
        outside = cloud[0][margins(cloud[0])[2] < -.0005, 1]
        print(f'    outside vertices {len(offenders)} on rings {offenders.min()}..{offenders.max()} '
              f'(zero-based), sampled y {outside.min():.5f}..{outside.max():.5f}')
    return slack.min()


def crank(parts, label):
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    print(label)
    edges, rings = tube(parts['stem.crank'], graph)
    return [seat(parts[key].evaluated_get(graph), edges, rings, key != 'stem.gland')
            for key in ('stem.collar.2', 'stem', 'stem.gland')]


def envelope(xyz):
    r = np.hypot(*xyz[:, :2].T)
    return np.array([xyz[:, 2].min(), xyz[:, 2].max(), r.min(), r.max()])


def sleeve(part, original):
    mesh = part.data
    xyz = coordinates(mesh).astype(float)
    faces = triangles(mesh)
    dims = envelope(xyz)
    near(dims, original)
    lo, hi, bore, peak = dims
    solid = bmesh.new()
    try:
        solid.from_mesh(mesh)
        assert all(e.is_contiguous and e.is_manifold for e in solid.edges)
        assert all(v.is_manifold for v in solid.verts)
        assert len(solid.verts)-len(solid.edges)+len(solid.faces) == 0
        volume = solid.calc_volume(signed=True)
        assert volume > 0
    finally:
        solid.free()
    tree = BVHTree.FromPolygons(xyz.tolist(), faces.tolist(), all_triangles=True)
    assert not tree.overlap(tree), part.name
    print(f"{part['partId']} {len(faces):,} triangles, z {lo:.4f}..{hi:.4f}, "
          f'width {hi-lo:.4f}, bore diameter {2*bore:.4f}, OD {2*peak:.4f}, '
          f'signed volume {volume:.4f} mm3, closed and oriented, no BVH self-overlaps')


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = w.materials()
    m['bulb'] = w.emittance('Reading light', (1,.41,.105), 0)
    root = study.build(m)
    parts = {obj['partId']: obj for obj in root.children_recursive if 'partId' in obj}
    old = crank(parts, 'Production')
    hardware.crank(parts)
    new = crank(parts, 'Two bends')
    original = {key: envelope(coordinates(parts[key].data)) for key in hardware.SLEEVES}
    hardware.mixed(parts)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    for key, dims in original.items():
        sleeve(parts[key].evaluated_get(graph), dims)
    assert old[-1] < 0 and min(new) > 0, (old, new)


if __name__ == '__main__':
    main()
