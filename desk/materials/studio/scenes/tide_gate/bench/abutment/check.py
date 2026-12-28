"""Read-only mesh probes against the archived 7c coast, glazing and jewel."""
from collections import Counter
import importlib.util
import json
from math import cos, radians, sin, sqrt, pi
from pathlib import Path
from statistics import median, fmean, pstdev
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HOME = Path(__file__).resolve().parents[2]
ROOT = Path('D:/Constellate-render-cache/TideGate')
CACHE = ROOT/'city/abutment'
ARCHIVE = ROOT/'joint/model-7c'
sys.path.insert(0, str(ARCHIVE/'code'))
from scenes.tide_gate import cascade, city, gardens, hill, paint, spillway, vault
from scenes.tide_gate.glass import option
from scenes.tide_gate.signal import kite
from scenes.tide_gate.joinery import X, Y, Z

assert Path(city.__file__).resolve().is_relative_to(ARCHIVE.resolve())
PROOF = json.loads((ARCHIVE/'dawn.json').read_text('utf-8'))
EYE = Vector(PROOF['camera'][0])
C = Vector(PROOF['parts']['glass']['centre'])
U = Vector((3.15, .98, 0)).normalized()


def extension():
    # Keep every host module, including the mesh utilities, in its frozen version.
    spec = importlib.util.spec_from_file_location('scenes.tide_gate.abutment', HOME/'abutment.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def host():
    scene = bpy.context.scene
    scene['tideMood'], scene['tideWatch'], scene['tideStar'] = 'day', False, False
    city.build(scene)
    group = bpy.data.collections.new('Outlet probe')
    scene.collection.children.link(group)
    cascade._outlet(group, dressed=True)
    m = paint.palette()
    report = gardens.build(scene, m)
    assert report['coast'] == PROOF['parts']['gardens']['coast'], report
    assert spillway.terraces(scene, m) == PROOF['parts']['cascade']['terraces']
    assert hill.build(scene)['triangles'] == PROOF['parts']['hill']['triangles']
    option.build(scene)
    kite.build(scene)
    bpy.context.view_layer.update()
    return scene


def static(obj):
    graph = bpy.context.evaluated_depsgraph_get()
    return obj, BVHTree.FromObject(obj, graph)


def cast(bank, origin, aim, reach=90.):
    first = None
    for obj, tree in bank:
        p, n, k, d = tree.ray_cast(origin, aim, reach)
        if p is not None and d < reach:
            first, reach = (obj, p, n, k), d
    return first


def optical(obj):
    # The crown and jewel use their own local origins.
    inv = obj.matrix_world.inverted()
    tree = static(obj)[1]
    def hit(origin, aim):
        p, n, i, _ = tree.ray_cast(inv@origin, inv.to_3x3()@aim, 6.)
        if p is None:
            return None
        return obj.matrix_world@p
    return hit


def path(eye, a, b, sphere=None, jewel=None):
    """Trace the sightline across four physical interfaces in the clear cap."""
    p = eye
    d = (C+a*U+b*Z-eye).normalized()
    index = PROOF['parts']['glass']['ior']
    for i, eta in enumerate((1/index, index, 1/index, index)):
        if i == 2:
            obscured = jewel(p, d) is not None if jewel else False
        if sphere is not None:
            pos = sphere(p, d)
            assert pos is not None
            n = (pos-C).normalized()
            if d.dot(n) > 0:
                n = -n
            proj = -n.dot(d)
            root = 1-eta*eta*(1-proj*proj)
            assert root > 0
            d = (eta*d+(eta*proj-sqrt(root))*n).normalized()
            p = pos+.00005*d
    return p, d, obscured


def inspect(s, bank, sphere):
    print('Local offset, left and right extent and nearest coast depths')
    for j in range(7, -8, -1):
        row = []
        for i in range(-8, 9):
            p, d, _ = path(EYE, i*.025, j*.025, sphere)
            obj, q, _, k = cast(bank, p, d)
            key = obj.data.materials[obj.data.polygons[k].material_index].name
            row.append(('G' if 'gardens' in obj.name else key.split(' ')[-1][0])+str(round(q.y, 1)))
        print(j, ' '.join(row))
    print('At the 18.5 m cross section')
    for a, b in ((0,0),(-.17,0),(.17,0),(0,.17),(0,-.17),(.17,.17),(-.17,.17)):
        p, d, _ = path(EYE, a,b, sphere)
        print(a,b, tuple(round(v,3) for v in p+(18.5-p.y)/d.y*d))


def main():
    s = host()
    sphere = optical(s.objects['Glass · Hollow crown'])
    jewel = optical(s.objects['Signal · Wind rose'])
    bank = [static(s.objects[n]) for n in ('City • Headlands', 'T0 · Terrace gardens',
                                            'T0 · Thrift at the spring', 'T0 · Water worn abutment')]
    if '--survey' in sys.argv:
        inspect(s, bank, sphere)
        return
    check(s, bank, sphere, jewel)


def sun_axis(mood):
    az, el, energy, _, colour = vault.KEY[mood]
    a, e = radians(az), radians(el)
    return Vector((sin(a)*cos(e), cos(a)*cos(e), sin(e))), energy/pi, colour


KEYS = {m: sun_axis(m) for m in ('dawn', 'day')}
WEIGHTS = Vector((.2126, .7152, .0722))
_TINT = {}


def nominal(mat):
    if mat.name not in _TINT:
        if mat.name.startswith('City • '):
            rgb = city._FINISH[mat.name.split(' • ')[1]][0]
        elif mat.name.endswith('Blue whinstone'):
            rgb = mat.diffuse_color[:3]
        else:
            p = next(node for node in mat.node_tree.nodes if node.type == 'BSDF_PRINCIPLED')
            rgb = p.inputs['Base Color'].default_value[:3]
        _TINT[mat.name] = Vector(rgb)
    return _TINT[mat.name]


def probe(bank, origin, aim):
    hit = cast(bank, origin, aim)
    if hit is None:
        return None
    obj, p, n, k = hit
    key = obj.data.materials[obj.data.polygons[k].material_index]
    plant = ('gardens' in obj.name or 'Thrift' in obj.name or
             key.name in ('City • moss', 'City • sunbud', 'City • needle', 'City • spruce'))
    if n.dot(aim) > 0:
        n = -n
    albedo = nominal(key)
    value = albedo.dot(WEIGHTS)
    # This is deliberately a geometric contrast control. A unit-radiance
    # upper hemisphere and the measured key direction act on matte faces.
    tones = {}
    for mood, (d, power, rgb) in KEYS.items():
        direct = max(0., n.dot(d))
        if direct and cast(bank, p+.003*d, d, 270.) is not None:
            direct = 0.
        lit = sum(q*a*w for q,a,w in zip(rgb, albedo, WEIGHTS))
        tones[mood] = value*.5*(1+n.z)+lit*power*direct
    return {'mat':key.name, 'depth':p.y, 'n':n, 'plant':plant, 'albedo':value, **tones}


def sight(sphere, jewel, eye=EYE, step=.007, radius=.18):
    r = int(radius/step)
    for i in range(-r, r+1):
        for j in range(-r, r+1):
            if (i*i+j*j)*step*step > radius*radius:
                continue
            p, d, inside = path(eye, i*step, j*step, sphere, jewel)
            if not inside:
                yield (i, j), p, d


def reach(rows, metric):
    values = [r[metric] for r in rows.values()]
    spread = pstdev(values)/fmean(values)
    return dict(median=round(median(values), 4), relativeSD=round(spread, 4))


def meter(bank, rays, step):
    rows = {ij:probe(bank, p, d) for ij, p, d in rays}
    assert all(rows.values())
    keys = Counter(r['mat'] for r in rows.values())
    edges = sharp = 0
    boundary = []
    for (i,j), v in rows.items():
        # Ignore the outside of the sampled disc. Every missing interior
        # neighbour here corresponds to a real front-facet intersection.
        close = ((i+1, j),(i, j+1),(i-1, j),(i, j-1))
        if any((u,w) not in rows and step*step*(u*u+w*w) < .18**2 for u,w in close):
            boundary.append(v)
        for pair in ((i+1, j),(i, j+1)):
            if pair not in rows:
                continue
            w = rows[pair]
            edges += 1
            if (v['n'].dot(w['n']) < cos(radians(24)) or
                    abs(v['albedo']-w['albedo']) > .25*max(v['albedo'], w['albedo'])):
                sharp += 1
    return dict(samples=len(rows), material=keys,
                edgeSamples=len(boundary), edgeFoliage=sum(q['plant'] for q in boundary),
                edgeWall=sum(q['mat'].endswith('Blue whinstone') for q in boundary),
                foliagePercent=round(sum(r['plant'] for r in rows.values())*100/len(rows), 2),
                depthM=[round(min(v['depth'] for v in rows.values()), 2),
                        round(max(v['depth'] for v in rows.values()), 2)],
                discontinuities=sharp, neighbours=edges, sharpPercent=round(100*sharp/edges,2),
                **{m:reach(rows,m) for m in ('albedo', 'dawn', 'day')})


def protect(original, new, sphere):
    def retained(rays):
        before = after = 0
        for p, d in rays:
            old = probe(original, p, d)
            if old and old['plant']:
                before += 1
                after += int(cast([new], p, d, (old['depth']-p.y)/d.y) is None)
        assert before
        return dict(original=before, remaining=after, retainedPercent=round(100*after/before, 2))

    # Off-axis foliage around the shoulder is measured through the shell.
    # Measure the western edge in direct coastal rays outside the glass.
    crest = retained(path(EYE, x*.01, z*.01, sphere)[:2]
                     for x in range(-17, 18) for z in range(20, 29)
                     if (x*x+z*z) <= 29*29)
    edge = retained((EYE, Vector((x*.01, 1, z*.01)).normalized())
                    for x in range(-53,-43) for z in range(1,21))
    for x in (-3.82, -3.49, -2.812, -1.92, -.97, -.14):
        for z in (.1, 2.67, 3.19, 4., 5.3, 6.03):
            d = Vector((x, 21.98, z))-EYE
            assert cast([new], EYE, d.normalized(), d.length) is None, (x,z)
    for p in ((-3.9,19,0), (-1.17,19,0), (-7.24,40.55,14.48), (-2.84,45.4,11.43),
              (34.5,123,10.5), (68.4,194,11.5)):
        d = Vector(p)-EYE
        assert cast([new], EYE, d.normalized(), d.length) is None, p
    for axis, _, _ in KEYS.values():
        assert cast([new], EYE, axis) is None
    return dict(upperGreen=crest, westGreen=edge)


def check(s, bank, sphere, jewel):
    module = extension()
    before = len(s.objects), s.world, s.camera
    assert not module.build(s, 'control')['objects'] and len(s.objects)==before[0]
    result = module.build(s)
    bpy.context.view_layer.update()
    assert before[0]+1 == len(s.objects) and (s.world, s.camera) == before[1:]
    obj = s.objects[result['objects'][0]]
    assert obj.type == 'MESH' and not obj.data.validate()
    assert all(n.inputs['Emission Strength'].default_value==0
               for m in obj.data.materials for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    wall = static(obj)
    # Deliberately lower just the new dry masonry by ten percent. Identical
    # footprint, materials, geometry below the water and underlying coastline.
    mesh = obj.data
    def alternate(height):
        test = BVHTree.FromPolygons(
            [(p.co.x, p.co.y, p.co.z*(height if p.co.z > 0 else 1)) for p in mesh.vertices],
            [f.vertices[:] for f in mesh.polygons])
        return (obj, test)

    low, high = alternate(.90), alternate(1.01)
    output = dict(host=str(ARCHIVE), build=result, protection=protect(bank, wall, sphere))
    output['highProtection'] = protect(bank, high, sphere)
    if '--sweep' in sys.argv:
        rays = list(sight(sphere, jewel))
        for height in (1.01, 1., .99, .98, .97, .96, .94, .9):
            trial = alternate(height)
            row = meter(bank+[trial], rays, .007)
            green = protect(bank, trial, sphere)['upperGreen']
            print(height, row['edgeWall'], row['sharpPercent'], row['foliagePercent'],
                  green['retainedPercent'], row['day']['relativeSD'], flush=True)
        return
    for label, model, eye in (('clear', sphere, EYE), ('bare', None, EYE),
                              ('left', sphere, EYE-.035*X), ('right', sphere, EYE+.035*X)):
        step = .007 if label in ('clear','bare') else .011
        rays = list(sight(model, jewel, eye, step=step))
        output[label] = dict(original=meter(bank, rays, step), fitted=meter(bank+[wall], rays, step))
        if label == 'clear':
            output[label]['lower'] = meter(bank+[low], rays, step)
            output[label]['higher'] = meter(bank+[high], rays, step)
        for tag, row in output[label].items():
            print(label, tag, row['edgeWall'], '/', row['edgeSamples'], row['edgeFoliage'],
                  row['sharpPercent'], row['dawn']['relativeSD'],row['day']['relativeSD'], flush=True)
        control, fitted = output[label]['original'], output[label]['fitted']
        assert fitted['edgeWall'] == fitted['edgeSamples'] > 0
        assert fitted['sharpPercent'] < .1*control['sharpPercent']
        assert all(fitted[m]['relativeSD'] < control[m]['relativeSD']*.25 for m in KEYS)
    assert output['clear']['lower']['edgeWall'] < output['clear']['fitted']['edgeWall']
    assert min(v['retainedPercent'] for v in output['protection'].values()) >= 90
    print('Protection', json.dumps(output['protection']), json.dumps(result), flush=True)
    print('Higher', json.dumps(output['highProtection']), flush=True)
    CACHE.mkdir(exist_ok=True, parents=True)
    (CACHE/'check.json').write_text(json.dumps(output,indent=2),encoding='utf-8')


if __name__ == '__main__':
    main()

