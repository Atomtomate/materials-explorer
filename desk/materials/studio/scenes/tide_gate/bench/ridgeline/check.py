"""CPU mesh checks on the frozen model-8 host. No render or GPU selection."""
import argparse
from collections import Counter
import importlib.util
import json
from math import ceil, radians, sin
import os
from pathlib import Path
from statistics import median
import sys
from time import perf_counter

os.environ['NOCTURNE_DEVICE'] = 'CPU'
ARCHIVE = Path('D:/Constellate-render-cache/TideGate/joint/model-8')
OUT = ARCHIVE.parents[1]/'city/ridgeline'
HOME = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ARCHIVE/'code'))

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scenes.tide_gate import city, expose, gardens, paint, port, transit, vault
from scenes.tide_gate.bench import paths, sight, solar
from scenes.tide_gate.joinery import Hull, X, Z, collection

assert Path(expose.__file__).resolve().is_relative_to(ARCHIVE.resolve())
PROOF = json.loads((ARCHIVE/'night.json').read_text('utf-8'))
SUN = json.loads((ARCHIVE/'sun.json').read_text('utf-8'))
EYE = Vector(PROOF['camera'][0])
LOOK = (Vector(PROOF['camera'][1])-EYE).normalized()
UP = X.cross(LOOK)
FOCAL = 1024*PROOF['camera'][2]/36
REGIONS = {'west':(554, 646, 199), 'saddle':(718, 879, 294), 'east':(960, 1024, 201)}


def fitting():
    spec = importlib.util.spec_from_file_location('scenes.tide_gate.ridgeline', HOME/'ridgeline.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def launch(quick):
    if not quick:
        args = argparse.Namespace(view='inlet', width=1024, seed=PROOF['seed'],
            samples=1, bounces=PROOF['volumeBounces'], lamps=['all'], groups=True,
            without=[], control=[], fit=list(PROOF['fit'].values()),
            fittings=PROOF['fittings'], craft=PROOF['craft'])
        s, rec = expose.assemble(args, 'dawn')
        assert rec['device']['backend'] == 'CPU'
        assert rec['fit'] == PROOF['fit'] and rec['craft'] == SUN['craft']
        return s
    s = bpy.context.scene
    city.build(s)
    m = paint.palette()
    g = collection(s, 'Isolated horizon')
    gardens.mountains(g, m)
    transit.paints(m)
    for k in port.TOWERS:
        h = Hull(g, m, k+' · Tower on the rocks')
        port.lighthouse(h, k, True)
        h.finish()
    bpy.context.view_layer.update()
    return s


def bank_for(s, names):
    deps = bpy.context.evaluated_depsgraph_get()
    return [(s.objects[k], BVHTree.FromObject(s.objects[k], deps)) for k in names]


def check_mesh(obj):
    """Require paired, opposite edges on each of the closed components."""
    assert obj.type == 'MESH' and not obj.data.validate()
    assert all(m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value==0
               for m in obj.data.materials)
    remaining = set()
    for poly in obj.data.polygons:
        assert poly.area > .0000001, (obj.name, poly.index)
        ids = list(poly.vertices)
        for a,b in zip(ids,ids[1:]+ids[:1]):
            if (b,a) in remaining:
                remaining.remove((b,a))
            else:
                assert (a,b) not in remaining
                remaining.add((a,b))
    assert not remaining, obj.name


def shot(bank, p, d, limit=900.):
    item = None
    for obj, tree in bank:
        point, n, k, dist = tree.ray_cast(p, d, limit)
        if point is not None and dist < limit:
            item, limit = (obj, point, n, k), dist
    return item


def project(p):
    q = Vector(p)-EYE
    t = FOCAL/q.dot(LOOK)
    return 512+q.x*t, 288-q.dot(UP)*t


def top_edge(bank):
    # Numerical upper envelope of projected triangle edges. No shader,
    # atmosphere, 2-D imagery or foreground object enters this measurement.
    profile = [600.]*1024
    for obj, _ in bank:
        points = [project(p.co) for p in obj.data.vertices]
        for edge in obj.data.edges:
            (a, y), (b, z) = (points[i] for i in edge.vertices)
            if a > b:
                a, b, y, z = b, a, z, y
            for i in range(max(0, ceil(a-.5)), min(1024, ceil(b-.5))):
                profile[i] = min(profile[i], y+(z-y)*(i+.5-a)/(b-a))
    return profile


def turns(edges):
    # Count changes of direction with at least a 1.1 px excursion.
    top = bottom = edges[0]
    direction = peaks = 0
    for y in edges[1:]:
        top, bottom = min(top, y), max(bottom, y)
        if y-top > 1.1 and direction != 1:
            peaks += 1
            direction, bottom = 1, y
        elif bottom-y > 1.1 and direction != -1:
            peaks += 1
            direction, top = -1, y
    return peaks


def section(bank, profile, area):
    start, stop, bottom = area
    facets = Counter()
    sources = {key: paths.axis(*spec[:2]) for key,spec in vault.KEY.items()}
    direct = {key: set() for key in sources}
    values = []
    for x in range(start, stop):
        for y in range(int(profile[x]), bottom):
            aim = (FOCAL*LOOK+(x+.5-512)*X+(288-y-.5)*UP).normalized()
            point = shot(bank, EYE, aim)
            if not point:
                continue
            obj, p, n, i = point
            key = (obj.name, i)
            facets[key] += 1
            for name,d in sources.items():
                if key not in direct[name] and n.dot(d)>0 and not shot(bank, p+d*.006, d):
                    direct[name].add(key)
            mat = obj.data.materials[obj.data.polygons[i].material_index]
            c = mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value
            values.append(.2126*c[0]+.7152*c[1]+.0722*c[2])
    coverage = sorted(k for k in facets.values() for _ in range(k))
    edge = profile[start:stop]
    return dict(turns=turns(edge), highestRow=round(min(edge), 2),
                samples=len(values), faces=len(facets), largest=max(coverage),
                largestID=facets.most_common(1)[0][0],
                p90=coverage[int(.90*len(coverage))],
                exposed={name: len(items) for name,items in direct.items()},
                medianBase=round(median(values),4))


def geometry(bank):
    profile = top_edge(bank)
    result = {k:section(bank, profile, rect) for k, rect in REGIONS.items()}
    for key in ('Near','Far'):
        x,y = project(port.TOWERS[key][0])
        roof = min(profile[round(x)-5:round(x)+6])
        result[key+'GapPx'] = round(roof-y, 2)
    result['skyTop'] = min(profile)
    return result, profile


def paths_to_water(bank):
    # Sample the actual angular cone as far as the calm water plane, with
    # a 245 m cap for directions above the horizon.
    results = {}
    for key, spec in PROOF['parts']['port']['lights'].items():
        p, d = Vector(spec['exit']), Vector(spec['axis'])
        distance = SUN['spots'][key]['metres']
        assert shot(bank, p, d, distance) is None
        blocked = 0
        for direction in solar.disc(d, spec['degrees'], 497):
            reach = min(245., -p.z/direction.z) if direction.z < 0 else 245.
            blocked += int(shot(bank, p, direction, reach) is not None)
        assert not blocked, (key,blocked)
        results[key] = dict(toWaterM=distance, coneSamples=497, blocked=blocked)
    for key, settings in port.TOWERS.items():
        direction = Vector(settings[0])-EYE
        assert not shot(bank, EYE, direction.normalized(), direction.length-.739)
    return results


def footings(s, bank):
    """Check dry access and the ideal reflected pupils of the two towers."""
    out = {}
    reef = [row for row in bank if row[0].name.endswith('Lighthouse reefs')]
    towers = bank_for(s, ['T0 · '+k+' · Tower on the rocks' for k in port.TOWERS])
    middle = sum(point[1] for point,*_ in port.TOWERS.values())*.5
    coverage = {}
    mirror = Vector((EYE.x, EYE.y, -EYE.z))
    for label, (point,*_) in port.TOWERS.items():
        x,y,_ = point
        axis = Vector(point)-mirror
        assert not shot(bank, mirror, axis.normalized(), axis.length)
        # Tread centres on the upper surface of the model-8 stairway.
        access = [Vector((x+.138*i,y-1.992-.144*i,1.931-.108*i)) for i in range(14)]
        blocked = [i for i,p in enumerate(access)
                   if shot(reef, EYE, (p-EYE).normalized(), (p-EYE).length)]
        assert not blocked, (label,blocked)
        left, top = project((x-9.,y,2.4))
        right, base = project((x+11.,y,0.))
        covered = set()
        samples = 0
        for u in range(int(left),ceil(right)):
            for v in range(int(top),ceil(base)):
                d = (FOCAL*LOOK+(u+.5-512)*X+(288-v-.5)*UP).normalized()
                hit = shot(towers+reef, EYE, d)
                if (hit and hit[0]==reef[0][0] and hit[1].z>0
                        and (hit[1].y<middle)==(label=='Near')):
                    samples += 1
                    covered.add(u)
        assert samples>10
        coverage[label] = covered
        out[label] = dict(reefSamples=samples, columns=len(covered), treadCentres=len(access),
                          left=min(covered),right=max(covered))
    out['betweenNewReefs'] = min(coverage['Far'])-max(coverage['Near'])-1
    assert out['betweenNewReefs']>=4, out
    return out


def continuous_sun(bank):
    """Conservative bounds over the complete dawn disc, including its rim.

    Every component of a unit direction changes by no more than the chord
    of the outer angular radius. Work in X/Y and Z/Y, which are monotone on
    a straight edge at positive Y. A triangle cannot exceed its vertex bounds.
    """
    natural = SUN['natural']
    d = Vector(natural['direction'])
    eps = 2*sin(radians(natural['angle'])/4)
    slopes = ((d.x-eps)/(d.y+eps), (d.x+eps)/(d.y-eps), (d.z-eps)/(d.y+eps))
    sources = [EYE, Vector((EYE.x, EYE.y, -EYE.z))]
    sources += [Vector(sight.locker.world(p)) for p,_,_ in sight.locker.layout()]
    upper = 0.
    nearest = min(v.co.y for obj,_ in bank for v in obj.data.vertices)
    assert nearest > 100.
    left = min([slopes[0]]+[(p.x+slopes[0]*(nearest-p.y))/nearest for p in sources])
    right = max([slopes[1]]+[(p.x+slopes[1]*(nearest-p.y))/nearest for p in sources])
    lower = min([slopes[2]]+[(p.z+slopes[2]*(nearest-p.y))/nearest for p in sources])
    for obj,_ in bank:
        assert obj.matrix_world.is_identity
        horizontal = [v.co.x/v.co.y for v in obj.data.vertices]
        vertical = [v.co.z/v.co.y for v in obj.data.vertices]
        for face in obj.data.polygons:
            ids = face.vertices[:]
            if max(horizontal[i] for i in ids) < left or min(horizontal[i] for i in ids) > right:
                continue
            upper = max(upper, *(vertical[i] for i in ids))
    assert upper < lower, (upper, lower)
    return dict(sources=len(sources), minY=round(nearest,3), slopeX=[round(left,5),round(right,5)],
                minSolarSlope=round(lower,5), maxTerrainSlope=round(upper,5))


def sun_paths(s):
    """Reuse the frozen finite-disc setup including the internal louvre."""
    key = SUN['natural']
    directions = list(solar.disc(Vector(key['direction']), key['angle'], SUN['sun']['eye']['total']))
    bank = list(paths.visible_shells(s, bpy.context.evaluated_depsgraph_get()))
    rays = sight.beams(s, bank, directions)
    return rays, bank


def first_hits(s, bank, rays):
    # Reject only objects whose whole world box is outside the axis-aligned
    # envelope of every outgoing ray in the family. The final BVH intersections
    # still use the original meshes and the original ray positions.
    axes = {}
    for i in (0, 2):
        slopes = [d[i]/d.y for p,d in rays]
        zeros = [p[i]-p.y*sl for (p,d), sl in zip(rays,slopes)]
        axes[i] = min(slopes), max(slopes), min(zeros), max(zeros)
    filtered = []
    for name, inv, tree in bank:
        obj = s.objects[name]
        box = [obj.matrix_world@Vector(p) for p in obj.bound_box]
        skip = False
        for i, (a, b, near, far) in axes.items():
            low = near+min(v.y*sl for v in box for sl in (a,b))
            high = far+max(v.y*sl for v in box for sl in (a,b))
            if min(v[i] for v in box) > high+.003 or max(v[i] for v in box) < low-.003:
                skip = True
                break
        if not skip:
            filtered.append((name,inv,tree))
    return [paths.trace(filtered,p,d)[0] for p,d in rays]


def matched(s, original, fitted, families, all_shapes):
    old_names = {obj.name for obj, _ in original}
    other = [row for row in all_shapes if row[0] not in old_names
             and not row[0].startswith(sight.locker.PREFIX)]
    summary = {}
    for family, rays in families.items():
        static = [row for row in other if family!='glint' or row[0]!='Water · Open tide']
        prior = first_hits(s, static, rays)
        base = [hit is None and shot(original,p,d) is None for hit,(p,d) in zip(prior,rays)]
        trial = [hit is None and shot(fitted,p,d) is None for hit,(p,d) in zip(prior,rays)]
        ref = SUN['sun'][family]
        summary[family] = dict(total=len(rays), before=sum(base), after=sum(trial),
                               changed=sum(a!=b for a,b in zip(base,trial)),
                               addedMountainHits=sum(shot(fitted,p,d) is not None for p,d in rays))
        print(family,summary[family],flush=True)
        assert len(rays)==ref['total'] and sum(base)==ref['clear']
        assert base==trial
    for key in ('Near','Far','Beam'):
        source = s.objects['T0 · '+key+' · Directional throw']
        p = source.matrix_world.translation
        d = (source.matrix_world.to_3x3()@(-Z)).normalized()
        shape, dist = paths.trace(other, p, d, 245.)
        ref = SUN['spots'][key]
        assert shape==ref['hit'] and abs(dist-ref['metres']) < .001
        assert shot(fitted, p, d, dist) is None
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--quick', action='store_true')
    args = parser.parse_args()
    choice = fitting()
    s = launch(args.quick)
    before = bank_for(s, choice._STOCK)
    if not args.quick:
        lock = expose.signatures(s)
        rays, all_shapes = sun_paths(s)
    assert not choice.build(s, 'control')['objects']
    started = perf_counter()
    report = choice.build(s)
    bpy.context.view_layer.update()
    report['buildSeconds'] = round(perf_counter()-started, 3)
    print('Fitting', json.dumps(report), flush=True)
    after = bank_for(s, report['objects'])
    for obj, _ in after:
        check_mesh(obj)
    original, old = geometry(before)
    fitted, new = geometry(after)
    print('Original', json.dumps(original), flush=True)
    print('Fitted', json.dumps(fitted), flush=True)
    assert fitted['skyTop'] > 120
    assert min(fitted['NearGapPx'],fitted['FarGapPx'])>12
    for region in REGIONS:
        assert fitted[region]['turns']>original[region]['turns']
        assert fitted[region]['p90']<original[region]['p90']
        assert fitted[region]['largest']<original[region]['largest']
    results = dict(host=str(ARCHIVE), build=report, original=original, fitted=fitted,
                   footings=footings(s, after),
                   spots=paths_to_water(after), continuous=continuous_sun(after))
    print('Footings', json.dumps(results['footings']), flush=True)
    print('Spots', json.dumps(results['spots']), flush=True)
    print('Bounds', json.dumps(results['continuous']), flush=True)
    if not args.quick:
        assert expose.signatures(s)==lock
        results['disc'] = matched(s, before, after, rays, all_shapes)
    OUT.mkdir(parents=True,exist_ok=True)
    name = 'preview' if args.quick else 'verified'
    (OUT/(name+'.json')).write_text(json.dumps(results,indent=2), encoding='utf-8')
    (OUT/(name+'.csv')).write_text('x,before,after\n'+''.join(
        f'{x},{old[x]:.3f},{new[x]:.3f}\n' for x in range(470,1024)),encoding='utf-8')


if __name__ == '__main__':
    main()

