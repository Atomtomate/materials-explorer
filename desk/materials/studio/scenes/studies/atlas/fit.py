"""Measured fit in a disposable Blender scene. Run from Studio with -m scenes.studies.atlas.fit."""
import argparse
import json

import bpy
import numpy as np
from mathutils import Matrix

from library.components.host_qa import bvh
from library.components.test_gauge import coordinates, transformed
from scenes.trial import reading, workshop
from .profile import plan

TOL = 1e-4  # mm, following the gauge host test
BOARD = ('Left board', 'Right board')


def points(obj):
    mesh = obj.to_mesh()
    try:
        return transformed(coordinates(mesh), obj.matrix_world)
    finally:
        obj.to_mesh_clear()


def overlaps(ribbon, targets):
    """Raw pair counts by polygon, without decomposing quads into new indices."""
    trees = [bvh(obj) for obj in ribbon]
    hits = {}
    for obj in targets:
        other = bvh(obj)
        n = sum(len(tree.overlap(other)) for tree in trees)
        if n:
            hits[obj.name] = n
    return hits


def near(tree, xyz):
    """Nearest sampled vertex to support mesh. Reject a gap over 0.1 mm."""
    distances = (tree.find_nearest(p, .1)[3] for p in xyz)
    mm = min((d for d in distances if d is not None), default=None)
    assert mm is not None, 'No supporting surface within 0.1 mm'
    return round(mm, 6)


def wrap_contact(obj, cap):
    """Keep actual contact at the sewn head of the book, over the marker's width."""
    verts = points(obj)[:10*94]  # 10 glued rows of 47 paired vertices
    samples = [cap.find_nearest(p, .1)[3] for p in verts]
    touch = [d for d in samples if d is not None]
    assert len(touch) >= 300
    data = obj.data
    edges = np.empty(len(data.loops),dtype='i')
    data.loops.foreach_get('edge_index',edges)
    assert len(np.bincount(edges)) == len(data.edges) and (np.bincount(edges) == 2).all()
    return dict(sampleCount=len(touch), closestMm=round(min(touch), 6), openEdges=0)


def baseline():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    reading.atlas(workshop.materials())
    graph = bpy.context.evaluated_depsgraph_get()
    objects = {o.name: o.evaluated_get(graph) for o in bpy.context.scene.objects}
    marker = objects.pop('Bookmark')
    return overlaps([marker], objects.values())


def contact(obj, surface):
    xyz = points(obj)
    assert xyz[:, 1].min() >= -TOL, obj.name
    feet = xyz[xyz[:, 1] < TOL]
    assert len(feet) >= 3, obj.name
    gaps = []
    for x, y, z in feet:
        hit = surface.ray_cast((x, 4, z), (0, -1, 0), 5)[0]
        assert hit is not None, obj.name
        gaps.append(abs(y - hit.y))
    assert max(gaps) < TOL, (obj.name, max(gaps))
    return dict(vertices=len(feet), maxAbsGapMm=round(float(max(gaps)), 7))


def wrap(obj, inverse, x0):
    """Check every evaluated corner, including duplicated UVs on shared edges."""
    mesh = obj.to_mesh()
    try:
        nx, nz = 175, 144
        xyz = transformed(coordinates(mesh), inverse @ obj.matrix_world)
        rows = xyz.reshape(nz, nx, 3)
        layout = np.array([[plan(x,z) for x in range(x0, x0+nx)] for z in range(-143,144,2)])
        np.testing.assert_allclose(rows[:,:,(0,2)], layout, atol=TOL)
        lengths = np.linalg.norm(np.diff(rows, axis=1), axis=2)
        arc = np.cumsum(np.pad(lengths, ((0, 0), (1, 0))), axis=1)
        uv = np.empty((nz, nx, 2))
        uv[:, :, 0] = arc / arc[:, -1:]
        uv[:, :, 1] = np.linspace(1, 0, nz)[:, None]

        assert len(mesh.polygons) == (nx - 1) * (nz - 1)
        assert all(face.loop_total == 4 and face.normal.y > 0 for face in mesh.polygons)
        indices = np.empty(len(mesh.loops), dtype='i')
        mesh.loops.foreach_get('vertex_index', indices)
        quads = np.sort(indices.reshape(-1, 4), axis=1)
        cells = np.arange(nx * nz).reshape(nz, nx)[:-1, :-1].ravel()
        assert np.array_equal(np.sort(quads[:, 0]), cells)
        assert np.all(quads - quads[:, :1] == (0, 1, nx, nx + 1))
        layer = mesh.uv_layers.active
        assert layer and layer.active_render
        actual = np.empty((len(indices), 2), dtype='f')
        layer.data.foreach_get('uv', actual.ravel())
        error = float(abs(actual - uv.reshape(-1, 2)[indices]).max())
        assert error < 1e-6, (obj.name, error)

        # Verify that this UV set actually feeds the ink on the visible surface.
        nodes = obj.active_material.node_tree.nodes
        base = nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node
        images = [link.from_node for socket in base.inputs for link in socket.links
                  if link.from_node.type == 'TEX_IMAGE']
        assert base.blend_type == 'MULTIPLY' and len(images) == 1
        tex = images[0]
        source = tex.inputs['Vector'].links[0]
        assert source.from_node.type == 'TEX_COORD' and source.from_socket.name == 'UV'
        assert tex.extension == 'EXTEND' and tex.image and tex.image.has_data
        return dict(corners=len(indices), maxUvError=round(error, 9),
                    arcMm=[round(float(f(arc[:, -1])), 4) for f in (min, max)])
    finally:
        obj.to_mesh_clear()


def deck(obj, world=False):
    """Two faces per leaf, ordered from the boards to the printed plate."""
    n,r,c = obj['leaves']-int(obj['rimOnly']),obj['rows'],obj['cols']
    p = points(obj) if world else coordinates(obj.data)
    return p[:n*2*r*c].reshape(n,2,r,c,3)


def lip(obj,world=False):
    """Two ordered loops around the rim of the optically thin top sheet."""
    n,r,c = obj['leaves']-1,obj['rows'],obj['cols']
    mask = np.ones((r,c),dtype=bool)
    mask[1:-1,1:-1] = False
    start = n*2*r*c
    verts = points(obj) if world else coordinates(obj.data)
    return mask, verts[start:start+2*mask.sum()].reshape(2,-1,3)


def seams(parts):
    """Match the entire outline of each printed leaf against its real cut."""
    fold, gaps = [], {}
    for side, direction in [('left',-1),('right',1)]:
        page = points(parts['sheet.' + side]).reshape(144,175,3)[:,::direction]
        fold.append(page[:,0])
        mask, layer = lip(parts['leaves.'+side],True)
        gaps[side] = np.linalg.norm(layer[1]-page[mask],axis=1).max()
    gaps['fold'] = np.linalg.norm(fold[0]-fold[1],axis=1).max()
    assert max(gaps.values()) < TOL, gaps
    return {name:round(float(mm),7) for name, mm in gaps.items()}


def check_cuts(parts):
    """Check all independent leaf shells, especially the laterally offset tips."""
    from mathutils.bvhtree import BVHTree
    graph = bpy.context.evaluated_depsgraph_get()
    stats = {}
    for side,direction in [('left',-1),('right',1)]:
        data = {}
        trees = []
        for kind in ('edges','leaves'):
            obj = parts[kind+'.'+side]
            layers = deck(obj)
            n,two,r,c,_ = layers.shape
            assert np.all(np.diff(layers[:,:,:,:,0]*direction,axis=3)>0)
            assert np.all(np.diff(layers[:,:,:,:,2],axis=2)>0)
            thick = layers[:,1,:,:,1]-layers[:,0,:,:,1]
            air = layers[1:,0,:,:,1]-layers[:-1,1,:,:,1]
            assert min(thick.min(),air.min()) > 0
            objtree = BVHTree.FromObject(obj.original,graph)
            hits = objtree.overlap(objtree)
            assert not hits,(kind,side,len(hits),hits[:5])
            trees.append(objtree)
            data[kind] = dict(count=obj['leaves'], vertices=len(obj.data.vertices), selfPairs=0,
                              minThicknessMm=round(float(thick.min()),6),
                              minVerticalGapMm=round(float(air.min()),6),
                              peakFootGapMm=round(float(air[-1,-1].max()),6))
            if obj['rimOnly']:
                mask,loops = lip(obj)
                gap = loops[0,:,1]-layers[-1,1,:,:,1][mask]
                assert gap.min()>0 and (loops[1,:,1]-loops[0,:,1]).min()>.06
                data[kind]['topFootGapMm'] = [round(float(f(gap[-c:])),6) for f in (min,max)]
                data[kind]['topRimMinMm'] = round(float((loops[1,:,1]-loops[0,:,1]).min()),6)
        assert not trees[0].overlap(trees[1])
        plate = BVHTree.FromObject(parts['sheet.'+side].original,graph)
        assert not trees[0].overlap(plate)
        leaf = parts['leaves.'+side]
        # Only the rim of the very last leaf touches the upper face.
        start = (leaf['leaves']-1)*leaf['perLeaf']
        end = start+2*(leaf['cols']+leaf['rows'])-4
        wrong = [(a,b) for a,b in trees[1].overlap(plate) if not start<=a<end]
        assert not wrong, (side,len(wrong),wrong[:4])
        if 'fibres.'+side in parts:
            fibres = parts['fibres.'+side]
            ends = BVHTree.FromObject(fibres.original,graph)
            assert not ends.overlap(trees[0]) and not ends.overlap(plate)
            pairs = ends.overlap(trees[1])
            assert all(start<=b<end for _,b in pairs)
            assert len({a//14 for a,b in pairs})==fibres['fibres']
            data['rootedFibres'] = fibres['fibres']
        data['betweenGroups'] = data['throughPlate'] = 0
        stats[side] = data
    return stats


def hollow(parts, graph):
    """Look along the actual void from the foot and measure its height.

    All objects supplied to FromObject use the book's local frame.
    """
    from mathutils.bvhtree import BVHTree
    rays = [(x,11,156) for x in range(-12,13)]
    for key, obj in parts.items():
        if key.startswith(('tooling.', 'pastedown.', 'roll.', 'crest.')):
            continue
        tree = BVHTree.FromObject(obj.original,graph)
        assert all(tree.ray_cast(p,(0,0,-1),312)[0] is None for p in rays), key
    ceiling = BVHTree.FromObject(parts['saddle'].original,graph)
    floor = BVHTree.FromObject(parts['guard'].original,graph)
    high = ceiling.ray_cast((0,11,0),(0,1,0))[0].y
    low = floor.ray_cast((0,11,0),(0,-1,0))[0].y
    assert 14 < high-low < 15
    return dict(throughRays=len(rays), centreHeightMm=round(high-low,4))


def lining(parts, graph):
    """The backing skin must not show through the glued inner return."""
    from mathutils.bvhtree import BVHTree
    trees = {k:BVHTree.FromObject(parts[k].original,graph)
             for k in ('board.left','board.right','spine','cap.head','cap.tail','guard')}
    depths = []
    for side in (-1,1):
        for x in np.linspace(14,17.48,88):
            for z in (-145.94,-145.3,-143,0,143,145.3,145.94):
                at = (side*x,20,z)
                face = trees['guard'].ray_cast(at,(0,-1,0))[0]
                hits = [tree.ray_cast(at,(0,-1,0))[0] for k,tree in trees.items() if k!='guard']
                depths.append(face.y-max(p.y for p in hits if p is not None))
    assert min(depths)>.1, min(depths)
    return dict(samples=len(depths),minLiningOverLeatherMm=round(min(depths),5))


def test_fit(settings=None):
    from . import study, check_joint
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = workshop.materials()
    m['bulb'] = workshop.emittance('Reading light', (1, .41, .105), 0)
    scene = bpy.context.scene
    neighbours = {}
    with workshop.section('03 · Writing table'):
        reading.table(m)
        table = set(scene.objects)
        for build in (reading.optics, reading.cup, reading.lamp):
            before = set(scene.objects)
            build(m)
            neighbours[build.__name__] = set(scene.objects) - before
    with workshop.section('04 · Atlas'):
        root = study.build(m, settings)
    graph = bpy.context.evaluated_depsgraph_get()
    pose = Matrix.Translation(reading.BOOK) @ workshop.tilt(10).to_4x4()
    np.testing.assert_allclose(root.matrix_world, pose, atol=1e-6)
    inverse = pose.inverted()
    parts = {obj['partId']: obj.evaluated_get(graph) for obj in root.children}
    assert len(parts) == len(root.children) and {'edges.left', 'edges.right'} <= parts.keys()
    ribbon = [obj for key, obj in parts.items() if key.startswith('ribbon.')]
    assert ribbon
    book = [obj for obj in parts.values() if obj not in ribbon]
    host = {obj.name: obj.evaluated_get(graph) for obj in table}
    walnut = bvh(host['Walnut writing surface'])
    seats = {name: contact(scene.objects[name].evaluated_get(graph), walnut) for name in BOARD}
    assert min(points(obj)[:, 1].min() for obj in book) >= -TOL
    # Fine raised wax strokes in the trial are cosmetic. Count these separately
    # from contact with the solid and never count the boards' coplanar faces.
    wax = bvh(host['Rubbed wax'])
    wax_pairs = {obj.name: len(wax.overlap(bvh(obj))) for obj in book if obj.name in BOARD}

    for obj in ribbon:
        tree = bvh(obj)
        # A shared edge in the tight turn can register as a coplanar hit.
        mesh = obj.to_mesh()
        try:
            for a, b in tree.overlap(tree):
                assert set(mesh.polygons[a].vertices).intersection(mesh.polygons[b].vertices), (a, b)
        finally:
            obj.to_mesh_clear()
    # All the sheet shells and the marker share exactly one local coordinate
    # system. Construct their trees directly, avoiding millions of Python
    # objects for the dense pairs. World tests still cover table and boards.
    from mathutils.bvhtree import BVHTree
    dense = [obj for obj in book if obj['slotId']=='paperEdge']
    hits = overlaps(ribbon, [*[obj for obj in book if obj not in dense], *host.values()])
    marker = BVHTree.FromObject(ribbon[0].original,graph)
    if 'selvages' in parts:
        tips = parts['selvages']
        support = bvh(ribbon[0])
        roots = points(tips)[list(tips['roots'])]
        measured = [support.find_nearest(pos,.02)[3] for pos in roots]
        assert all(gap is not None for gap in measured)
        assert not overlaps([tips],host.values())
        outer = BVHTree.FromObject(tips.original,graph)
        thread = dict(anchors=len(roots),maxMm=round(max(measured),6))
    else:
        thread = None
    for obj in dense:
        assert obj.matrix_world == ribbon[0].matrix_world
        tree = BVHTree.FromObject(obj.original,graph)
        if thread:
            assert not outer.overlap(tree)
        n = len(marker.overlap(tree))
        if n:
            hits[obj.name] = n
    assert not hits, hits
    leaf = bvh(parts['sheet.right'])
    cloth = np.concatenate([points(obj) for obj in ribbon])
    gaps = []
    # The first 50 rows run underneath the lining and around the endband.
    # All rows are included in the BVH tests above. Only the free run lies
    # above the printed plate, where a downward ray measures clearance.
    free = cloth[50*94:]
    for x, y, z in free:
        hit = leaf.ray_cast((x, 100, z), (0, -1, 0))[0]
        if hit is not None:
            gaps.append(y - hit.y)
    assert gaps and -TOL <= min(gaps) < .1, min(gaps, default=None)
    paper = near(leaf, cloth)
    edge = near(walnut, cloth)
    guard_fit = None
    if 'paper.guard' in parts:
        guard = parts['paper.guard']
        tree = bvh(guard)
        assert not tree.overlap(tree)
        assert not tree.overlap(leaf)
        assert not tree.overlap(bvh(parts['sheet.left']))
        assert guard.active_material == parts['sheet.right'].active_material
        uv = np.empty((len(guard.data.loops), 2), dtype='f')
        guard.data.uv_layers.active.data.foreach_get('uv', uv.ravel())
        assert uv.min() >= 0 and uv.max() <= 1 and uv[:,0].max()*174 < 18
        guard_fit = dict(selfPairs=0, sheetPairs=0, paperGapMm=near(leaf, points(guard)),
                         ribbonGapMm=near(tree, cloth), maxPrintMm=round(float(uv[:,0].max())*174, 4))

    # Positive separation of evaluated boxes in the book frame gives a lower
    # bound on clearance, including the shade above the right-hand leaf.
    xyz = transformed(np.concatenate([points(obj) for obj in parts.values()]), inverse)
    lo, hi = xyz.min(axis=0), xyz.max(axis=0)
    limits = {}
    for key, objects in neighbours.items():
        bounds = []
        for obj in objects:
            p = transformed(points(obj.evaluated_get(graph)), inverse)
            bounds.append(max((p.min(axis=0) - hi).max(), (lo - p.max(axis=0)).max()))
        assert min(bounds) > 0, key
        limits[key] = round(float(min(bounds)), 4)
    uv = {side: wrap(parts['sheet.' + side], inverse, x)
          for side, x in [('left', -174), ('right', 0)]}
    return dict(seats=seats, cosmeticWaxPairs=wax_pairs, neighbourLowerBoundsMm=limits, guard=guard_fit,
                lining=lining(parts,graph), cover=check_joint.test(parts), turns=thread, hollow=hollow(parts,graph), freeProbes=len(free),
                spineLining=wrap_contact(parts['ribbon.marker'], bvh(parts['saddle'])),
                maxSeamGapMm=seams(parts), nearCuts=check_cuts(parts),
                wrap=uv, ribbonPairs=hits, ribbonProbes=len(cloth),
                minPaperVerticalMm=round(float(min(gaps)), 6),
                minPaperDistanceMm=paper, minWalnutDistanceMm=edge)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--settings', type=json.loads, default=None)
    args = parser.parse_args()
    print(json.dumps(dict(originalPairs=baseline(), study=test_fit(args.settings)), indent=2))
