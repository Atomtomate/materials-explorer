"""Blender contract, contact and published evidence checks. No renders."""
import argparse
from collections import Counter
import json
from hashlib import sha256
from pathlib import Path
from math import sqrt

import bpy
import cycles_device
from mathutils import Vector

from . import optics

ROOT = Path(__file__).parent


def boundary(mesh, material=None):
    """Count directed faces along an edge. Return geometric boundary segments."""
    counts = Counter()
    for poly in mesh.polygons:
        if material is not None and poly.material_index != material:
            continue
        indices = tuple(poly.vertices)
        for a,b in zip(indices, indices[1:]+indices[:1]):
            counts[a,b] += 1
    assert max(counts.values()) == 1
    def point(v):
        return tuple(mesh.vertices[v].co)
    return {(point(a),point(b)) for a,b in counts if (b,a) not in counts}


def runoff(glass, water, shell):
    """Integrate the largest water cap, closing it on the wetted triangles."""
    gamma, rho, g = .07274, 998, 9.81
    (i,j), (radius,height) = max(glass.DEW.items(), key=lambda p:p[1][1])
    n = glass._axis((i+.5)*glass.PITCH, (j+.5)*glass.PITCH)
    centre = n * glass.OUTER
    def volume(mesh, slot):
        mesh.calc_loop_triangles()
        total = 0
        for tri in mesh.loop_triangles:
            if tri.material_index != slot:
                continue
            a,b,c = (mesh.vertices[k].co - centre for k in tri.vertices)
            if max(a.length,b.length,c.length) < .012:
                total += a.dot(b.cross(c))/6
        return total
    v = volume(water,0) - volume(shell,2)
    assert 0 < v < 3e-6
    tangential = rho*g*v*sqrt(1-n.z**2)
    # Local planar estimate, Furmidge k=1 and the largest possible cosine gap.
    force = 2*gamma*(2*radius*.001)
    print('Largest splash: height %.1f mm, %.3f mL, downslope %.2f mN, '
          'retention estimate at most %.2f mN (k=1)' %
          (height,v*1e6,tangential*1000,force*1000))
    assert tangential > force


def check_mesh(scene, glass, field):
    shell = scene.objects['Glass · Hollow crown']
    m = shell.data
    assert not m.validate() and not boundary(m)
    assert min(p.area for p in m.polygons) > 0
    assert all(.378 <= v.co.length <= .402 for v in m.vertices)
    assert all(.378 <= p.center.length <= .402 for p in m.polygons)
    outer = [p for p in m.polygons if p.normal.dot(p.center) > 0]
    inner = [p for p in m.polygons if p.normal.dot(p.center) < 0]
    assert len(outer) + len(inner) == len(m.polygons)
    assert len(inner) == glass.STEPS**2 // 2
    assert all(p.material_index == 0 and abs(p.center.length - .382) < .00025 for p in inner)
    assert all(p.material_index != 1 or p.center.y < -.255 for p in outer)
    assert len([p for p in outer if not p.use_smooth]) == (0 if not field else 24*24)
    assert abs(max(v.co.length for v in m.vertices) - .398) < 1e-6
    shader = next(n for n in m.materials[1].node_tree.nodes if n.type == 'BSDF_GLASS')
    nm = shader.inputs['Thin Film Thickness'].default_value
    assert abs(nm - (optics.D if field else 0)) < 1e-4
    if not field:
        assert len(scene.objects) == 1
        return
    drops = scene.objects['Glass · Dew']
    water = drops.data
    assert not water.validate() and len(scene.objects) == 2
    assert all(.39799 <= v.co.length <= .409 and v.co.z < -.12 for v in water.vertices)
    join = boundary(m, 2)
    assert len(join) == len(glass.DEW)*24
    assert join == boundary(water), 'Free surface must meet exactly the wetted perimeter'
    shader = next(n for n in m.materials[2].node_tree.nodes if n.type == 'BSDF_GLASS')
    assert abs(shader.inputs['IOR'].default_value * optics.W - optics.N) < 1e-6
    assert all(p.area > 0 for p in water.polygons)
    assert (shell.matrix_world == drops.matrix_world)
    if scene['tideMood'] == 'dawn':
        runoff(glass, water, m)


def geometry():
    for mood, state in [('dawn','control'), ('dawn','field'), ('day','field'), ('night','field')]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        cycles_device.configure(s)
        s['tideMood'] = mood
        s['tideStar'] = True
        snapshot = (s.world, s.camera, s.render.engine, s.cycles.device, s.view_settings.exposure)
        from . import module as glass
        assert not len(s.objects)
        assert glass.CROWN == optics.N and glass.FILM == optics.F
        assert (glass.OUTER, glass.INNER, glass.WATER) == (optics.A, optics.B, optics.W)
        info = json.loads(json.dumps(glass.build(s, state), allow_nan=False))
        bpy.context.view_layer.update()
        assert info['mood'] == mood and info['state'] == state
        assert info['emitters'] == 0 and s['tideStar'] and s['tideMood'] == mood
        assert snapshot == (s.world, s.camera, s.render.engine, s.cycles.device, s.view_settings.exposure)
        for obj in s.objects:
            assert obj.type == 'MESH' and obj.name.startswith('Glass · ')
            assert (obj.location - Vector(glass.CENTRE)).length < 1e-6
            for mat in obj.data.materials:
                assert mat.name.startswith('Glass · ')
                assert not any(n.type in ('EMISSION', 'BSDF_PRINCIPLED') for n in mat.node_tree.nodes)
        check_mesh(s, glass, state == 'field')
        print(mood, state, 'passed')
    optics.reference()


def evidence():
    report = json.loads((ROOT/'report.json').read_text(encoding='utf-8'))
    assert report['id'] == 'glass' and report['ready'] and report['status'] == 'verified'
    for k in ('title','control','field','held','result','limits','next'):
        assert report[k].strip()
    assert len(report['sources']) >= 3
    for s in report['sources']:
        assert s['title'] and s['use'] and s['url'].startswith('https://')
    ledger = json.loads((ROOT/'measurements.json').read_text(encoding='utf-8'))
    assert ledger['width'] == 544 and ledger['seed'] == 173 and ledger['samples'] == 32
    data = ledger['readings']
    for pair in [('cut','film'), ('angle-bare','angle-field')]:
        before, after = (data[key]['glare'] for key in pair)
        assert before['pixels'] == after['pixels']
        assert before['contrast'] < after['contrast'] and before['dark'] > after['dark']
        for item in (before,after):
            assert f"{item['contrast']:.3f}" in report['result']
    for a,b in [('control','cut'), ('film','field')]:
        assert abs(data[a]['target']['contrast'] - data[b]['target']['contrast']) < .0005
    assert ledger['cuts']['above01'] > .1 and ledger['centreCuts']['above01'] == 0
    assert ledger['edge']['beads']['above01'] > 5 * ledger['edge']['surround']['above01']
    assert ledger['centreDew']['above01'] == 0
    plates = report['plates']
    assert len(set(p['label'] for p in plates)) == len(plates) == len(ledger['webp']) == 8
    hashes = set()
    for p in plates:
        path = (ROOT / p['file']).resolve()
        assert path.parent == (ROOT / 'plates').resolve()
        img = bpy.data.images.load(str(path))
        assert tuple(img.size) == (ledger['width'],)*2
        bpy.data.images.remove(img)
        digest = sha256(path.read_bytes()).hexdigest()
        assert digest == ledger['webp'][path.stem]
        hashes.add(digest)
    assert len(hashes) == len(plates)
    for name in ('module.py','study.py'):
        assert sha256((ROOT / name).read_bytes()).hexdigest() == ledger['source'][name]
    print('Evidence passed', len(plates), 'plates')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--geometry-only', action='store_true')
    args = parser.parse_args()
    geometry()
    if not args.geometry_only:
        evidence()
