"""Evaluated-mesh checks in a disposable Blender process. No render or file writes."""
import json
from itertools import combinations, product
from pathlib import Path
import re

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from library.components.test_gauge import coordinates, transformed
from scenes.trial import instrument, workshop
from . import study

EXAMPLES = Path(__file__).with_name('examples')
C = np.array(instrument.CENTER)
EPS = .0002  # mm


class Skin:
    """Keep faces for Blender's overlap counts, triangles for conservative bounds."""
    def __init__(self, obj, graph):
        self.part = obj.get('partId', obj.name)
        self.slot = obj.get('slotId')
        self.key = obj.get('pieceId', obj.name)
        self.finish = re.sub(r'\.\d{3}$', '', obj.active_material.name)
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        try:
            xyz = self.xyz = transformed(coordinates(mesh).astype(float), evaluated.matrix_world)
            assert len(xyz) and np.isfinite(xyz).all() and len(mesh.polygons), self.key
            self.low, self.high = xyz.min(0), xyz.max(0)
            self.tree = BVHTree.FromPolygons(xyz.tolist(), [tuple(f.vertices) for f in mesh.polygons])
            self.faces = np.empty((len(mesh.loop_triangles), 3), dtype=np.int32)
            mesh.loop_triangles.foreach_get('vertices', self.faces.ravel())
        finally:
            evaluated.to_mesh_clear()

    def hits(self, other):
        if self.high[1] < other.low[1] or other.high[1] < self.low[1]:
            return 0
        if np.any(self.high < other.low) or np.any(other.high < self.low):
            return 0
        return len(self.tree.overlap(other.tree))


def snapshot(collection):
    graph = bpy.context.evaluated_depsgraph_get()
    parts = {}
    for obj in collection.objects:
        if obj.type == 'EMPTY':
            continue
        skin = Skin(obj, graph)
        assert skin.key not in parts, skin.key
        parts[skin.key] = skin
    return parts


def baseline(m):
    instrument.build(m)
    press = snapshot(bpy.data.collections['01 · Cobalt press'])
    old = bpy.data.collections['02 · Star glass']
    glass = snapshot(old)
    counts = [glass['Blue meridian'].hits(glass['Armilla.'+suffix]) for suffix in ('001', '004')]
    spindle = press['Spindle'].hits(glass['Star glass · cut flint'])
    assert min(*counts, spindle) > 0
    print(f'Original meridian × hoops 001/004: {counts} face pairs. Spindle × glass: {spindle}.')
    bpy.data.batch_remove(ids=[*old.objects, old])
    return press


def material_state(m):
    def value(v):
        return tuple(v) if hasattr(v, '__iter__') and not isinstance(v, str) else v
    return {key: (mat, tuple((node.name, tuple(value(getattr(i, 'default_value', None))
                  for i in node.inputs)) for node in mat.node_tree.nodes),
                  tuple((e.from_socket, e.to_socket) for e in mat.node_tree.links))
            for key, mat in m.items()}


def assembly(m, settings=None, omit=None, trial=None):
    before = material_state(m)
    expected = study.resolve(settings)
    with workshop.section('02 · Star glass'):
        if trial:
            from .render import TRIALS
            root = study._assemble(m,settings,omit=omit,detail=False,**TRIALS[trial])
        else:
            root = study.build(m) if settings is None else study.build(m, settings)
    assert before == material_state(m), 'shared materials changed'
    assert root['componentId'] == 'nocturne.star-glass.transit@1'
    assert all(root[k] == v for k,v in expected.items())
    group = bpy.data.collections['02 · Star glass']
    assert set(group.objects) == {root, *root.children_recursive}
    for obj in group.objects:
        if obj.type != 'EMPTY':
            assert obj['pieceId'] and obj['partId'] and obj['slotId'] and obj.active_material
            assert (obj['partId']=='vernier') == (obj.parent.get('jointId')=='equator.slide')
    parts = snapshot(group)
    bpy.data.batch_remove(ids=[*group.objects, group])
    return parts


def radial_bounds(tri):
    """Every point in a triangle lies beyond its lowest projection onto the centroid ray.

    A support plane yields a lower radius bound even where a long chord cuts inside
    all three vertex radii. The upper bound follows from convexity of the norm.
    """
    centre = tri.mean(1)
    rays = centre / np.maximum(np.linalg.norm(centre, axis=1, keepdims=True), 1.e-12)
    near = np.einsum('ijk,ik->ij', tri, rays).min(1)
    far = np.linalg.norm(tri, axis=2).max(1)
    return np.maximum(0, near), far


def contact(bottom, top, height, from_top=False):
    """Probe the narrower contact face against the other body's actual surface."""
    assert abs(bottom.high[1]-height) < EPS and abs(top.low[1]-height) < EPS
    src, dst, sign = (top, bottom, -1) if from_top else (bottom, top, 1)
    errors = []
    for x, y, z in src.xyz[np.abs(src.xyz[:,1]-height) < EPS]:
        hit = dst.tree.ray_cast((x, y-sign, z), (0, sign, 0), 2)[0]
        assert hit is not None, (src.key, dst.key)
        errors.append(abs(y-hit.y))
    assert errors and max(errors) < EPS, (src.key, dst.key, errors)
    print(f'{src.key} / {dst.key}: {len(errors)} vertices, max gap {max(errors):.6f} mm.')


def connected(parts):
    """Audit the assembly graph at mesh-object granularity, including the lettering.

    The binary, ray effects and floating inclusions are optical artwork. Every
    other mesh needs a surface-contact path back to its own supporting piece.
    """
    metal = [p for p in parts.values() if p.part != 'stars']
    links = {p.key: set() for p in metal}
    for p,q in combinations(metal, 2):
        if p.hits(q):
            links[p.key].add(q.key)
            links[q.key].add(p.key)
    assert {'vernier.'+k for k in ('carriage','ticks','index','number0','number5','number10')} <= links['vernier.register']
    assert 'vernier.foot' in links['vernier.carriage']
    for mobile, root in [(False, 'seat.socket'), (True, 'vernier.carriage')]:
        expected = {p.key for p in metal if (p.part=='vernier') == mobile}
        reached = {root}
        frontier = [root]
        while frontier:
            more = links[frontier.pop()] - reached
            frontier.extend(more)
            reached.update(more)
        assert reached == expected, (root, sorted(reached ^ expected))
        print(f'{root}: {len(reached)} connected mesh objects.')


def glazing(shell):
    """Separate, closed outer and inner skins with opposite enclosed volumes."""
    split = len(shell.xyz)//2
    assert len(shell.xyz) == 2*split
    assert not np.any((shell.faces.min(1)<split) & (shell.faces.max(1)>=split))
    for first,sign in ((0,1), (split,-1)):
        faces = shell.faces[(shell.faces[:,0]//split)*split == first]
        directed = [(i,j) for face in faces for i,j in zip(face, np.roll(face,-1))]
        assert len(directed) == len(set(directed))
        assert set(directed) == {(j,i) for i,j in directed}
        a,b,c = (shell.xyz[faces]-C).transpose(1,0,2)
        assert sign * np.sum(a * np.cross(b,c)) > 0


def bearings(parts):
    """Measure between the two retaining shoulders, excluding the thrust faces."""
    for sign in (-1, 1):
        axis = sign*np.asarray(study.ARBOR, dtype=float)
        axis /= np.linalg.norm(axis)
        pin = parts[f'bearing.arbor{sign}']
        bush = parts[f'bearing.bush{sign}']
        h = (pin.xyz-C) @ axis
        bh = (bush.xyz-C) @ axis
        np.testing.assert_allclose([bh.min(), bh.max()], [116,141], rtol=0, atol=EPS)
        rings = np.linalg.norm(pin.xyz-C-h[:,None]*axis, axis=1)
        for bound in (116,141):
            assert rings[np.abs(h-bound)<EPS].max() > 6, 'missing shoulder'
        faces = h[pin.faces]
        shaft = pin.faces[(faces.min(1)<141-EPS) & (faces.max(1)>116+EPS)]
        bore, _ = radial_bounds((bush.xyz-C-bh[:,None]*axis)[bush.faces])
        gap = bore.min()-rings[shaft].max()
        assert gap > .39, (pin.key, gap)
        sockets = [p for p in parts.values() if p.part.startswith('hoop.') and '.rim' in p.key]
        assert len(sockets) == 8
        for end in sockets:
            assert end.hits(bush) and not end.hits(pin), (end.key, bush.key)
        print(f'{pin.key}: {gap:.5f} mm radial bound. Eight arc ends seated in hub.')


def check_fit(parts, press):
    glazing(parts['globe.shell'])
    connected(parts)
    bearings(parts)
    contact(press['Seal.006'], parts['seat.socket'], 204, from_top=True)
    contact(press['Spindle'], parts['seat.cap'], 229)
    contact(parts['seat.gasket'], parts['globe.shell'], 234)
    for p, host in product(parts.values(), press.values()):
        if (p.key, host.key) not in [('seat.socket','Seal.006'), ('seat.cap','Spindle')]:
            assert not p.hits(host), (p.key, host.key)
    socket = parts['seat.socket']
    bore, _ = radial_bounds((socket.xyz[socket.faces]-np.array(instrument.BASE))[:,:,[0,2]])
    assert bore.min() > 18.3
    print(f'Spindle to bore bound: {bore.min()-18:.5f} mm.')

    shells = []
    for name in ('globe', 'hoop.1', 'hoop.2', 'hoop.3', 'hoop.4', 'yoke', 'equator'):
        intervals = [radial_bounds(p.xyz[p.faces]-C) for p in parts.values() if p.part == name
                     and not p.key.startswith(('yoke.pole', 'yoke.polar-ring', 'yoke.fillet'))]
        shells.append((min(a.min() for a,b in intervals), max(b.max() for a,b in intervals), name))
    shells.sort()
    for a,b in zip(shells, shells[1:]):
        assert b[0] > a[1], (a, b)
        print(f'{a[2]} to {b[2]} radial bound: {b[0]-a[1]:.5f} mm.')
    names = {name for _,_,name in shells} | {'guide', 'finial'}
    for p,q in combinations(parts.values(), 2):
        if p.part != q.part and {p.part, q.part} <= names:
            if {p.part,q.part} in ({'equator','guide'}, {'yoke','finial'}):
                continue
            assert not p.hits(q), (p.key, q.key)
        if p.part == 'globe' or q.part == 'globe':
            if 'seat.gasket' not in (p.key,q.key):
                assert not p.hits(q), (p.key, q.key)
    for i,offset in enumerate([(-27,-2,30), (59,29,30)]):
        star = parts[f'stars.binary{i}']
        np.testing.assert_allclose((star.low+star.high)*.5, C+offset, rtol=0, atol=EPS)
        assert star.slot == 'star'
        for j in range(4):
            seat = parts['stars.reticle%d.%d'%(i,j)]
            assert seat.hits(star), seat.key
        for j in range(2):
            clip = parts['stars.ray%d.%d'%(i,j)]
            assert clip.hits(star), clip.key
    print('Both opal beads contact four stepped seats and two pairs of clips.')


def frame():
    axis = np.array(study.AXIS)
    axis /= np.linalg.norm(axis)
    zero = np.array(study.ZERO)
    side = np.cross(axis, zero)
    side /= np.linalg.norm(side)
    return np.stack((np.cross(side, axis), side, axis), axis=1)


def angle(v):
    return np.degrees(np.arctan2(v[...,1], v[...,0]))


def ticks(parts, reading):
    for key, labels in [('equator', np.arange(360)), ('vernier', reading + .9*np.arange(11))]:
        pts = parts[key+'.ticks'].xyz.reshape(len(labels), 8, 3).mean(1)
        actual = angle((pts-C) @ frame())+26
        error = (actual-labels+180) % 360-180
        assert np.max(np.abs(error)) < .001, (key, error)


def inlays(parts):
    """Check actual pockets and ink heights on the fixed and moving cylinders."""
    basis = frame()
    def rz(key):
        v = (parts[key].xyz-C) @ basis
        return np.linalg.norm(v[:,:2],axis=1),v[:,2]
    for group,r in [('equator',166.),('vernier',166.22)]:
        keys = [k for k in parts if k.startswith(group+'.number')]+[group+'.ticks']
        assert len(keys)==(37 if group=='equator' else 4)
        for key in keys:
            radius,z = rz(key)
            from .lettering import rise, rule_rise
            radius -= rise(z) if group=='equator' else rule_rise(z)
            np.testing.assert_allclose([radius.min(),radius.max()],[r-.115,r-.035],rtol=0,atol=EPS)
            assert np.max(np.minimum(abs(radius-r+.115),abs(radius-r+.035)))<EPS
    radius,z = rz('vernier.index')
    np.testing.assert_allclose([radius.min(),radius.max()],[166.105,166.21],rtol=0,atol=EPS)
    gap = rz('vernier.ticks')[1][:8].min()-z.max()
    assert abs(gap-.25)<EPS and not parts['vernier.ticks'].hits(parts['vernier.index'])
    print(f'39 figures and 371 ticks seated. Red pointer to zero gap {gap:.6f} mm.')


def sweep(parts, press, reading):
    """Project every triangle into the guide's (radius, axial height) plane.

    Both coordinates are invariants of rotation. The entire vernier stays in a
    convex sector. Cull static triangles only if a separating plane proves at
    least 1 mm clearance even at the ends. Each retained rectangle contains the
    *whole* projected triangle. Its distance to another is a safe lower bound.
    """
    basis = frame()
    moving = [p for p in parts.values() if p.part == 'vernier']
    arcs = angle((np.vstack([p.xyz for p in moving])-C) @ basis)
    ends = np.radians([arcs.min()-reading, arcs.max()+50-reading])
    assert 0 < ends[1]-ends[0] < np.pi
    planes = np.array([-np.sin(ends), np.cos(ends)]) * [1,-1]
    for side in (-1, 1):
        stop = parts[f'guide.stop{side}']
        gap = -(((stop.xyz-C) @ basis)[:,:2] @ planes).max(0).min()
        assert gap > 1., stop.key
        print(f'{stop.key} to swept sector: {gap:.5f} mm lower bound.')
    regions = {True: [], False: []}
    for p in [*parts.values(), *press.values()]:
        tri = ((p.xyz-C) @ basis)[p.faces]
        mobile = p.part == 'vernier'
        if not mobile:
            keep = ((tri[:,:,:2] @ planes).max(1) >= -1).all(1)
            tri = tri[keep]
        if len(tri):
            near, far = radial_bounds(tri[:,:,:2])
            regions[mobile].append(np.column_stack((near, tri[:,:,2].min(1), far, tri[:,:,2].max(1))))
    a, b = [np.vstack(regions[i]) for i in (True, False)]
    keep = ((b[:,2:] >= a[:,:2].min(0)-1) & (b[:,:2] <= a[:,2:].max(0)+1)).all(1)
    b = b[keep]
    assert len(b)
    smallest = 1.
    for batch in np.array_split(a, 1 + len(a)//64):
        delta = np.maximum(0, np.maximum(batch[:,None,:2]-b[:,2:], b[:,:2]-batch[:,None,2:]))
        smallest = min(smallest, np.linalg.norm(delta, axis=2).min())
    print(f'Full 0–50° sweep: lower clearance bound {smallest:.5f} mm.')
    assert smallest > .20


def controls(m):
    assert study.resolve() == study.DEFAULTS == study.resolve({})
    for i in range(501):
        assert study.resolve({'readingDeg': i/10}) == {**study.DEFAULTS, 'readingDeg': i/10}
    for bad in [True, [], 0, 'transit', {'other': 1}, {'scale': 'Ink'}, {'cut': None},
                *({'readingDeg': x} for x in (True, '1', -1, .05, 50.1, float('nan'), float('inf')))]:
        try:
            study.build(m, bad)
        except ValueError:
            continue
        raise AssertionError(f'Accepted {bad!r}')
    assert not bpy.context.scene.objects[:]


def comparisons(m, ref):
    """Prove that the three method controls have isolated deltas."""
    for omit in ('facets','chart','wear','quiet'):
        trial = assembly(m, omit=omit, trial='checkpoint')
        removed = ref.keys()-trial.keys()
        changed = set()
        assert trial.keys() <= ref.keys()
        for key,p in trial.items():
            r = ref[key]
            if omit == 'facets' and key=='globe.shell':
                assert len(p.faces) < len(r.faces)
                glazing(p)
                continue
            if omit == 'quiet' and key=='stars.galaxy':
                assert len(p.faces)>len(r.faces)
                before = set(map(tuple,p.xyz.round(4)))
                after = set(map(tuple,r.xyz.round(4)))
                assert after < before, 'Retained sky points moved'
                continue
            assert np.array_equal(p.faces,r.faces), key
            np.testing.assert_allclose(p.xyz,r.xyz,rtol=0,atol=EPS,err_msg=key)
            if p.finish != r.finish:
                changed.add(key)
        expected = {k for k,p in ref.items() if p.slot=='gilt'}
        assert changed == (expected if omit=='wear' else set())
        if omit=='chart':
            assert removed and all(ref[k].part=='stars' for k in removed)
            assert all(f'stars.binary{i}' in trial for i in range(2))
        else:
            assert not removed
        print(omit, 'removed', len(removed),'finish changes',len(changed))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = workshop.materials()
    controls(m)
    press = baseline(m)
    ref = assembly(m)
    reading = study.DEFAULTS['readingDeg']
    check_fit(ref, press)
    ticks(ref, reading)
    inlays(ref)
    sweep(ref, press, reading)
    for name in ('transit', 'brass', 'prism', 'west', 'east'):
        doc = json.loads((EXAMPLES/(name+'.json')).read_text())
        assert doc == study.resolve(doc)
        if name == 'transit':
            assert doc == study.DEFAULTS
        actual = assembly(m, doc)
        assert ref.keys() == actual.keys()
        ticks(actual, doc['readingDeg'])
        inlays(actual)
        if name == 'prism':
            check_fit(actual, press)
        delta = np.radians(doc['readingDeg']-reading)
        c,s = np.cos(delta), np.sin(delta)
        rot = frame() @ [[c,s,0],[-s,c,0],[0,0,1]] @ frame().T
        changed = {k for k,p in actual.items() if p.finish != ref[k].finish}
        assert changed == {k for k,p in ref.items() if name == 'brass' and p.slot in ('plate','figures')}
        for key,p in actual.items():
            old = ref[key]
            assert p.part == old.part
            assert p.slot == old.slot
            if name == 'prism' and p.part == 'globe':
                assert len(p.faces) != len(old.faces)
                continue
            assert np.array_equal(p.faces, old.faces), key
            expected = old.xyz
            if delta and p.part == 'vernier':
                expected = (expected-C) @ rot+C
            np.testing.assert_allclose(p.xyz, expected, rtol=0, atol=EPS, err_msg=key)
    comparisons(m,assembly(m,trial='checkpoint'))
    print(f'{len(ref)} pieces. Five saved builds and all 501 input readings passed.')


if __name__ == '__main__':
    main()
