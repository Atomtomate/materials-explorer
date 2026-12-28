"""Bounded geometry checks only. Run from Studio with bpy on the Python path."""
from math import cos, sin, radians, pi
from pathlib import Path
from time import perf_counter
import json

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from scenes.tide_gate import cascade, city, hill, spillway
from scenes.tide_gate.joinery import X, Y, Z
from scenes.tide_gate.vault import KEY


CACHE = Path("D:/Constellate-render-cache/TideGate/city/round3")
EYE = Vector((0, -3.4, 1.64))
AIM = (Y+.012*Z).normalized()
FOCAL = 1024*32/36


def tree(obj):
    m = obj.data
    return BVHTree.FromPolygons([p.co for p in m.vertices], [p.vertices[:] for p in m.polygons])


def open_ray(bank, origin, aim, reach=310.):
    return not any(b.ray_cast(origin, aim, reach)[0] is not None for b in bank)


def outlet(host):
    """Include the real spring parapet and plants just below the tower."""
    collection = bpy.data.collections.new("Hill bench · Outlet")
    host.collection.children.link(collection)
    cascade._outlet(collection, dressed=True)
    keys = ('rind', 'myrtle', 'laurel', 'heath', 'juniper', 'sea thrift', 'blossom',
            'stone', 'shale')
    spillway.terraces(host, dict.fromkeys(keys, bpy.data.materials['City • shale']))
    return [tree(o) for o in host.objects if not o.name.startswith("City • ")]


def clear(bank, p, eye=EYE):
    to = eye-p
    return open_ray(bank, p+.002*to.normalized(), to.normalized(), to.length)


def area_px(p, normal, ds, eye=EYE):
    to = eye-p
    return FOCAL**2*ds*max(0, to.dot(normal))/(-to.dot(AIM))**3


def through(bank, setback, eye=EYE):
    # Uniform samples in the physical arch. Report the visible fraction of
    # its area. The glass sits at a different depth in the two runs.
    report = {}
    for name, base, n, r, h in hill._openings():
        centre = base+(hill._CASE-setback)*n
        across = Z.cross(n)
        total = visible = 0
        projection = 0.
        for i in range(25):
            x = (2*(i+.5)/25-1)*r
            for j in range(39):
                z = (j+.5)*(r+h)/39
                if z > h and x*x+(z-h)**2 > r*r:
                    continue
                total += 1
                p = centre+across*x+Z*z
                if clear(bank, p, eye):
                    visible += 1
                    projection += area_px(p, n, 2*r*(h+r)/(25*39), eye)
        report[name] = dict(clear=visible, samples=total, percent=round(100*visible/total, 2),
                            footprintPx2=round(projection, 2))
    return report


def original_watch(base, bank):
    # Sample the original occupied panes at their front faces, skipping
    # solid wall and old mullions before testing the added hoods and sprays.
    before = after = fittings = shoots = 0
    full = kept = 0.
    for c, radius, count in hill._DOMES:
        drum = radius*1.075
        width = drum*pi/count*.49
        for i in range(-count//4, count//4+1):
            if i % 5 not in (0, 1, 3):
                continue
            n = hill._radial(i*2*pi/count+.18)
            centre = c+n*drum*1.0335-Z*.827*radius
            for j in range(13):
                x = (2*(j+.5)/13-1)*width
                for k in range(25):
                    z = .53*radius*(k+.5)/25
                    if x*x+max(z-.53*radius+width, 0)**2 > width*width:
                        continue
                    p = centre+Z.cross(n)*x+Z*z
                    if clear(base, p):
                        before += 1
                        projected = area_px(p, n, 2*width*.53*radius/(13*25))
                        full += projected
                        if clear(bank[:2], p):
                            if clear(bank[2:], p):
                                after += 1
                                kept += projected
                            else:
                                shoots += 1
                        else:
                            fittings += 1
    return dict(before=before, after=after, hoods=fittings, foliage=shoots,
                originalPx2=round(full, 2), remainingPx2=round(kept, 2),
                retainedPercent=round(after*100/before, 2))


def axis(a, e):
    az, el = radians(a), radians(e)
    return Vector((sin(az)*cos(el), cos(az)*cos(el), sin(el)))


def keep_clear(bank):
    # Test the supplement alone. Other parts of the harbour can intersect a
    # given ray, including the gate itself, its piers or the optical housings.
    for p in ((34.5, 123, 10.5), (68.4, 194, 11.5), (-1.92, 21.6, 4)):
        assert clear(bank, Vector(p)), p
    aim = axis(22.5, 8.2)
    u = Z.cross(aim).normalized()
    v = aim.cross(u)
    for i in range(33):
        a = i*pi/16
        direction = (aim+(cos(a)*u+sin(a)*v)*(radians(.325) if i else 0)).normalized()
        assert open_ray(bank, EYE, direction)
    centre, r, _ = hill._DOMES[0]
    telescope = axis(180-hill._AXIS*180/pi, .345*180/pi)
    lens = centre+Z*.084*r+telescope*1.665*r
    d = Z.cross(telescope).normalized()
    for i in range(25):
        a = i*pi/12
        q = cos(a)*d+sin(a)*telescope.cross(d)
        assert clear(bank, lens+(.22 if i else 0)*q), 'objective'
        dial = hill._CLOCK+hill._F*1.17
        assert clear(bank, dial+(.7 if i else 0)*(cos(a)*hill._U+sin(a)*Z)), 'clock'


def sun_access(obj, bank, thin=False):
    # First-order projected face area in 1024 px camera coordinates. Count
    # direct access only for front faces with a clear ray from their centre.
    axes = {k: axis(a, e) for k, (a, e, *_) in KEY.items()}
    direct = {k: 0. for k in KEY}
    footprint = 0.
    for face in obj.data.polygons:
        c, n = face.center, face.normal
        delta = EYE-c
        area = FOCAL**2*face.area*delta.dot(n)/(-delta.dot(AIM))**3
        if thin:
            area = abs(area)
        if area <= 0 or not clear(bank, c):
            continue
        footprint += area
        for key, direction in axes.items():
            if (thin or n.dot(direction) > 0) and open_ray(bank, c+.003*direction, direction):
                direct[key] += area
    return dict(visiblePx2=round(footprint, 2),
                directPercent={k: round(v*100/footprint, 2) for k, v in direct.items()})


def emissions(obj):
    powers = []
    for m in obj.data.materials:
        powers.append(sum(n.inputs['Emission Strength'].default_value
                          for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'))
    return sum(p.area*powers[p.material_index] for p in obj.data.polygons)


def check():
    # Keep the host city fixed. Each trial links it to a new empty scene,
    # leaving the user's current scene and render settings alone.
    host = bpy.data.scenes.new('Hill bench · Day guard')
    host['tideMood'], host['tideWatch'] = 'day', True
    base = city.build(host)
    original = bpy.data.collections[base['collection']]
    original_trees = [tree(o) for o in original.objects]
    original_trees.extend(outlet(host))
    assert not base['watch'] and not any(emissions(o) for o in original.objects)
    # Use the nominal 3.1 from city.build. This is a geometric budget for
    # comparison, including the hidden faces of the existing occupied panes.
    original_energy = 3.1*sum(face.area for obj in original.objects for face in obj.data.polygons
                              if obj.data.materials[face.material_index].name == 'City • watch')
    assert original_energy > 0
    measurements = {}
    trials = [('field', 'night', True), ('control', 'night', True),
              ('field', 'day', True), ('field', 'dawn', True), ('field', 'night', False)]
    for state, mood, on in trials:
        scene = bpy.data.scenes.new('Hill bench · '+mood)
        scene.collection.children.link(original)
        if mood != 'day':
            scene.view_layers[0].lightgroups.add(name='Watch')
        scene['tideMood'], scene['tideWatch'] = mood, on
        start = perf_counter()
        report = hill.build(scene, state)
        elapsed = perf_counter()-start
        added = [scene.objects[name] for name in report['objects']]
        assert scene.camera is None and scene.world is None
        assert len(added) == 3 and all(o.type == 'MESH' for o in added)
        assert all(not obj.data.validate() for obj in added)
        assert added[1]['tideCircuit'] == 'Watch'
        if mood != 'day':
            assert added[1].lightgroup == 'Watch'
        power = sum(emissions(o) for o in added)
        assert report['watch'] == (mood != 'day' and on) == (power > 0)
        assert report['panes'] == 4 and power/original_energy < .10, power/original_energy
        assert report['triangles'] < 20000 and report['sprays'] > 250
        name = f'{mood}-{state}' if on else 'night-off'
        row = dict(buildSeconds=round(elapsed, 4), triangles=report['triangles'],
                   sprays=report['sprays'], setbackM=report['setbackM'],
                   paneAreaM2=report['paneAreaM2'], emissionStrength=report['power'],
                   relativeAreaStrength=round(power/original_energy, 5))
        if mood == 'night' and on:
            new_trees = [tree(o) for o in added]
            keep_clear(new_trees)
            bank = original_trees+new_trees
            row['openings'] = through(bank, report['setbackM'])
            if state == 'field':
                row['originalWatch'] = original_watch(original_trees, new_trees)
                row['offsetPercent'] = {
                    str(x): [p['percent'] for p in through(bank, report['setbackM'], EYE+x*X).values()]
                    for x in (-.25, .25)}
                row['sunAccess'] = sun_access(added[0], bank)
                row['pineAccess'] = sun_access(added[2], bank, True)
        measurements[name] = row
        print(name, json.dumps(row), flush=True)
    shallow = measurements['night-field']
    deep = measurements['night-control']
    assert abs(shallow['paneAreaM2']-deep['paneAreaM2']) < 1e-5
    assert shallow['openings']['Clock oriel']['percent'] > deep['openings']['Clock oriel']['percent']
    assert all(v['percent'] > 50 for v in shallow['openings'].values())
    assert all(min(row) > 50 for row in shallow['offsetPercent'].values())
    assert shallow['originalWatch']['retainedPercent'] > 70
    assert len({row['triangles'] for row in measurements.values()}) == 1
    plain = bpy.data.scenes.new('Hill bench · No pines')
    assert hill.build(plain)['state'] == 'absent'
    for obj in original.objects:
        if obj.name != 'City • Stone pines':
            plain.collection.objects.link(obj)
    variant = hill.build(plain)
    assert variant['sprays'] == 0 and not variant['watch']
    return measurements


if __name__ == '__main__':
    data = check()
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE/'check.json').write_text(json.dumps(data, indent=2), encoding='utf-8')

