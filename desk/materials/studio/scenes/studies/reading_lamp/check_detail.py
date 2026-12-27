"""Optional gilt inspection. Run python -B -m scenes.studies.reading_lamp.check_detail from Studio.

Use a fresh Blender process. No images are rendered. Dimensions are local mm.
Slit widths are centreline arcs on the nominal cone. Their projections measure
endpoint separation in the hem camera, independent of shading and occlusion.
"""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import numpy as np

from library.components.test_gauge import coordinates
from scenes.trial import workshop as w
from . import check, density, proof, render, study


HEIGHT, RADIUS = -1.6, 51.4


def geometry(mesh):
    mesh.calc_loop_triangles()
    faces = density.array(mesh.loop_triangles, 'vertices', 3)
    xyz = coordinates(mesh).astype(float)
    tree = BVHTree.FromPolygons(xyz.tolist(), faces.tolist(), all_triangles=True)
    return tree, xyz, faces


def islands(mesh, xyz, faces):
    neighbours = [[] for _ in xyz]
    for i, j in density.array(mesh.edges, 'vertices', 2):
        neighbours[i].append(j)
        neighbours[j].append(i)
    labels = np.full(len(xyz), -1)
    groups = []
    for i in range(len(xyz)):
        if labels[i] >= 0:
            continue
        todo = [i]
        while todo:
            j = todo.pop()
            if labels[j] < 0:
                labels[j] = len(groups)
                todo.extend(neighbours[j])
        groups.append(xyz[labels == len(groups)])
    # Identify diamonds, dots and stars by axial span, independent of sampling.
    check.near(sorted(np.ptp(p[:, 2]) for p in groups), [.56]*48 + [1.24]*24 + [5.54]*24)
    tags = labels[faces[:, 0]]
    centres = np.array([p.mean(0) for p in groups])
    a, b, c = (xyz[faces] - centres[tags, None]).transpose(1, 0, 2)
    volumes = np.bincount(tags, weights=(np.cross(a, b)*c).sum(-1)/6, minlength=len(groups))
    assert volumes.min() > 0, 'Reversed or empty motif'
    return groups


def projected_slits(obj, ends, starts,radius):
    scene = bpy.context.scene
    cam = scene.camera
    size = V((scene.render.resolution_x, scene.render.resolution_y))

    def project(angle):
        x, y = np.cos(angle), np.sin(angle)
        point = obj.matrix_world @ V((radius*x, radius*y, HEIGHT))
        normal = obj.matrix_world.to_3x3() @ V((x, y, .25))
        u, v, z = world_to_camera_view(scene, cam, point)
        if 0 < u < 1 and 0 < v < 1 and z > 0 and normal.dot(cam.location-point) > 0:
            return V((u*size.x, v*size.y))

    gaps = []
    for end, start in zip(ends, starts):
        a, b = project(end), project(start)
        if a is not None and b is not None:
            gaps.append((a-b).length)
    assert gaps and min(gaps) > 0
    return gaps


def inspect(builder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.ops.object.camera_add()
    scene.camera = bpy.context.object
    view, width, _ = proof.GATES['hem']
    scene.render.resolution_x = width
    render.frame(scene, view, width)
    root = builder(dict(bulb=w.emittance('Reading light', (1,.41,.105), 0),
                        lining=w.emittance('Milk glass', (1,.46,.106), 0)))
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    parts = {o.get('partId'): o for o in root.children_recursive}
    gilt, shade = (parts[k].evaluated_get(graph) for k in ('shade.chasing', 'shade'))
    assert gilt.matrix_world == shade.matrix_world
    if builder is study.build:
        assert 'Chased gilt' in gilt.active_material.name
    check.closed(gilt)
    tree, xyz, faces = geometry(gilt.data)
    shell, skirt, _ = geometry(shade.data)
    assert not tree.overlap(tree), 'Gilt intersects itself'
    for edge, sign in ((-4.81, 1), (1.61, -1)):
        assert np.any(np.isclose(skirt[:, 2], edge, atol=check.TOL))
        check.near((sign*(xyz[:, 2]-edge)).min(), .44, 'Band margin')

    rows = []
    buried_edges=[]
    z=np.linalg.norm(xyz[:,:2],axis=1)-51+.25*xyz[:,2]
    pooled=z.max()>.30
    expected=.255 if pooled else 0
    # Inspect the buried contour as well as the front. A crown fitted
    # only at the centre of a star can leave the long tips floating.
    for x,y,h in xyz:
        r=np.hypot(x,y)
        direction=V((x/r,y/r,0))
        start=V((x,y,h))+direction
        depth=shell.ray_cast(start,-direction,2)[3]
        assert depth is not None
        seat=51-.25*h+expected*(1-((h+1.6)/3.21)**2)
        if r<seat:
            assert .04 < 1-depth < .056
            buried_edges.append(1-depth)
        else:
            assert depth>1.027, 'Motif buried at an exposed vertex'
    if builder is study.build:
        assert len(buried_edges)==(16+8+48)*24
    else:
        assert buried_edges
    for p in islands(gilt.data, xyz, faces):
        x, y, _ = p.mean(0)
        angle = np.arctan2(y, x)
        delta = (np.arctan2(p[:, 1], p[:, 0])-angle+np.pi) % (2*np.pi)-np.pi
        ray = V((np.cos(angle), np.sin(angle), 0))
        centre = ray*RADIUS + V((0, 0, HEIGHT))
        front = tree.ray_cast(centre+ray, -ray, 2)[3]
        back = tree.ray_cast(centre-ray, ray, 2)[3]
        surface = shell.ray_cast(centre+ray, -ray, 2)[3]
        assert None not in (front, back, surface), angle
        rows.append((angle, angle+delta.min(), angle+delta.max(), 2-back-surface, surface-front))
    _, starts, ends, buried, proud = np.array(sorted(rows)).T
    assert .04 < buried.min() and buried.max() < .06, 'Base seating'
    assert .149 < proud.min() and proud.max() < .230, 'Crown relief'
    if proud.max()>.16:
        assert np.all((proud<.154)|(proud>.225)) and (proud>.225).sum()==24, 'Die crests'
    else:
        assert proud.max()<.154
    starts = np.roll(starts, -1)
    starts[-1] += 2*np.pi
    slits = np.sort((starts-ends)*RADIUS)
    check.near(slits, [.13695]*48 + [.27212]*48, 'Centreline clearance')
    pixels = projected_slits(gilt, ends, starts,RADIUS+expected)
    print(f'  {len(buried_edges)} buried perimeter vertices | '
          f'{min(buried_edges):.5f} to {max(buried_edges):.5f} mm')
    print(f'{builder.__name__} | {len(faces):,} gilt triangles | {len(rows)} closed solids\n'
          f'  Nominal arc gaps {slits[:48].mean():.5f} and {slits[48:].mean():.5f} mm (48 each)\n'
          f'  At r{RADIUS+expected:.3f}: {(slits[0]*(1+expected/RADIUS)):.5f} to {(slits[-1]*(1+expected/RADIUS)):.5f} mm\n'
          f'  Radial burial {buried.min():.5f} to {buried.max():.5f} mm, '
          f'crown {proud.min():.5f} to {proud.max():.5f} mm\n'
          f'  {width}px hem | {len(pixels)} front-facing gaps project to '
          f'{min(pixels):.2f} to {max(pixels):.2f} px')


if __name__ == '__main__':
    inspect(study.coarse)
    inspect(study.build)
