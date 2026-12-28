"""CPU-only sightlines and liquid contacts. No camera or renderer is created."""
import argparse
from collections import Counter
import importlib.util
import json
from math import asin, degrees
from pathlib import Path
import sys
import time

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parents[2]


def load(name,path):
    spec = importlib.util.spec_from_file_location('scenes.tide_gate.'+name,path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def launchers(port, vault, fixtures, trial, sight):
    """Bound each new mesh by a sphere outside all three full spot cones."""
    bounds = []
    for ob in fixtures:
        pts = [v.co for v in ob.data.vertices]
        ctr = sum(pts,Vector())/len(pts)
        bounds.append((ctr,max((p-ctr).length for p in pts)))
    values = {}
    for key,(pupil,target,_,_,angle) in dict(Beam=port.GATE,**port.TOWERS).items():
        axis = (Vector(target)-Vector(pupil)).normalized()
        exit_pt = Vector(pupil)+axis*1.56*(.271 if key=='Beam' else .439)
        minimum = min(degrees(axis.angle(c-exit_pt)-asin(r/(c-exit_pt).length))-angle/2
                      for c,r in bounds)
        assert not sight.hit(trial,sight.EYE,(exit_pt-sight.EYE).normalized(),
                             (exit_pt-sight.EYE).length)
        assert minimum>0
        values[key] = round(minimum,3)
    # Include each sky disc and its planar reflected direction.
    under = sight.EYE.copy()
    under.z *= -1
    for mood,(az,el,_,diameter,_) in vault.KEY.items():
        sun = sight.direction(az,el)
        glint = under-sun*under.z/sun.z
        for name,p in [('disc',sight.EYE),('glint',glint)]:
            minimum = min(degrees(sun.angle(c-p)-asin(r/(c-p).length))-diameter/2
                          for c,r in bounds)
            assert minimum>0 and not sight.hit(trial,p,sun)
            values[mood+'_'+name] = round(minimum,3)
    return values


def first(bank,origin,d,maximum):
    best = None
    for name,bvh,field in bank:
        p,n,i,dist = bvh.ray_cast(origin,d,maximum)
        if p is not None and dist<maximum:
            best = (name,i,field[i] if field is not None else 0.)
            maximum = dist
    return best


def angular(sight,base,legacy,trial):
    """Compare the lip with its cap removed, with the cap, and with slips."""
    counts = Counter()
    region = Counter()
    weights = Counter()
    for j in range(159,381):
        for i in range(367,540):
            d = (sight.FORWARD + sight.RIGHT*((i+.5-512)/sight.FOCAL)
                 + sight.UP*((287.5-j)/sight.FOCAL)).normalized()
            held = sight.hit(base,sight.EYE,d)
            cap = held[-1] if held else 40.
            prior = first(legacy,sight.EYE,d,cap)
            proposed = first(trial,sight.EYE,d,cap)
            if held and 'Copper barrel' in held[0] and 199<=j<222:
                counts['wetMetal'] += 1
                counts['retainedByCap'] += int(prior is None)
                counts['retainedByRace'] += int(proposed is None)
            if 211<=j<225 and 402<=i<490:
                counts['lipRays'] += 1
                counts['capHits'] += int(prior is not None)
                counts['raceHits'] += int(proposed is not None)
                weights['cap'] += prior[2] if prior else 0.
                weights['race'] += proposed[2] if proposed else 0.
            if proposed:
                label,idx,scatter = proposed
                if 'Crossing water' in label:
                    arc = idx//1118
                    band = 'upper' if j<247 else ('lower' if j>314 else 'middle')
                    region[f'{arc+1}_{band}'] += 1
                counts['newHits'] += 1
    return {'counts':dict(counts), 'arcSightlines':dict(region),
            'meanLipScatter':{k:round(v/counts['lipRays'],5) for k,v in weights.items()}}


def contacts(base,trial):
    sheet = next(tree for name,tree,field in base if 'Free sheet' in name)
    foot = next(tree for name,tree,field in base if name.endswith('Whitewater • Froth'))
    solid = {name:tree for name,tree,_ in base if any(p in name for p in
             ('Copper barrel','Stone arch','Water worn abutment','Headlands'))}
    assert len(solid)>=4
    information = {}
    for label,tree,_ in trial:
        is_jet = 'Crossing water' in label
        stride = 1118 if is_jet else 182
        routes = Counter(i//stride for i,j in tree.overlap(sheet))
        active = sorted(set((i//stride+1,j//102+1)
                            for i,j in tree.overlap(foot) if j<408))
        information[label] = {'sheet':dict(routes),'jetAndTuft':active,
                              'solidHits':{n:len(tree.overlap(rock)) for n,rock in solid.items()}}
    return information


def aperture(sight, origin, v, duration):
    points = []
    for f in (0.,.20,.50,.80,1.):
        t = duration*f
        r = (origin+v*t+Vector((0,0,-4.905*t*t)))-sight.EYE
        dist = r.dot(sight.FORWARD)
        x = 512+sight.FOCAL*r.dot(sight.RIGHT)/dist
        y = 288-sight.FOCAL*r.dot(sight.UP)/dist
        points.append((round(x,2),round(y,2)))
    return points


def transmission(ob,race,clear):
    """Unscattered light at normal incidence through a matched pair of faces."""
    m = ob.data
    clear_path = m.attributes[race._THROUGH].data
    scatter = m.attributes[race._SCATTER].data
    shader = m.materials[0].node_tree
    wet = next(n for n in shader.nodes if n.type=='BSDF_GLASS')
    index = wet.inputs['IOR'].default_value
    assert wet.inputs['Color'].links[0].from_node.attribute_name==race._THROUGH
    assert clear == all(n.type!='MIX_SHADER' for n in shader.nodes)
    if not clear:
        field = next(n for n in shader.nodes if n.type=='ATTRIBUTE' and n.attribute_name==race._SCATTER)
        assert field.outputs['Fac'].links[0].to_node.type=='MIX_SHADER'
    through = 1.-((index-1.)/(index+1.))**2
    wet_sum,net_sum,area = Vector(),Vector(),0.
    for poly in m.polygons:
        for i in poly.vertices:
            w = poly.area/len(poly.vertices)
            direct = Vector((through*v)**2 for v in clear_path[i].vector)
            assert 0<min(direct)<=max(direct)<1
            loss = 0. if clear else scatter[i].value
            assert 0<=loss<1
            wet_sum += w*direct
            net_sum += w*(1.-loss)**2*direct
            area += w
    return {'clear':[round(v/area,4) for v in wet_sum],
            'active':[round(v/area,4) for v in net_sum]}


def run(snapshot, clear, short, seconds):
    if snapshot:
        sys.path.insert(0,str(snapshot))
    import cycles_device
    from scenes.tide_gate import cascade,spring,port,vault,whitewater
    from scenes.tide_gate.water import turned
    if snapshot:
        for host in (cascade,spring,whitewater,turned):
            assert Path(host.__file__).resolve().is_relative_to(snapshot.resolve())
    race = load('race',HERE/'race.py')
    sight = load('race_probes',HERE/'bench'/'whitewater'/'check.py')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    adapter = cycles_device.configure(s,'CPU')
    assert adapter['backend']=='CPU'
    s['tideMood'],s['tideWaterTime'] = 'dawn',seconds
    water = turned.build(s)
    cascade.build(s,'field',spillway=True,water=water)
    spring.replace(s,water)
    whitewater.build(s,water,crest=False)
    sight.local_rocks(s)
    bpy.context.view_layer.update()
    saved = {ob.name:sight.fingerprint(ob) for ob in s.objects}
    def stamp():
        return (s.camera,s.world,s.render.engine,s.cycles.samples,s.view_settings.exposure,
                s.render.resolution_x,s.render.resolution_y,tuple(s.items()))
    held = stamp()
    start = time.monotonic()
    report = race.build(s,water,entrained=not clear,carry=not short)
    report['elapsed_s'] = round(time.monotonic()-start,4)
    bpy.context.view_layer.update()
    added = [s.objects[name] for name in report['objects']]
    assert stamp()==held and len(s.objects)==len(saved)+len(added)
    assert all(sight.fingerprint(s.objects[n])==before for n,before in saved.items())
    # Reference cap is queried separately and excluded from the trial bank.
    original_cap = whitewater._crest(s.collection,spring._noise())
    original_cap.hide_render = original_cap.hide_viewport = True
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    active = [s.objects[n].evaluated_get(deps) for n in saved if not s.objects[n].hide_render
              and not n.startswith('Water · ')]
    base = sight.bank(active)
    report['tuftContacts'] = sight.contact_counts(
        [t for t in base if t[0].endswith('Whitewater • Froth')],base)
    trial = []
    for ob in added:
        name,tree,_ = sight.bank([ob])[0]
        field = [v.value for v in ob.data.attributes[race._SCATTER].data]
        aver = [sum(field[k] for k in f.vertices)/len(f.vertices) for f in ob.data.polygons]
        trial.append((name,tree,aver if not clear else [0.]*len(aver)))
    report['bounds_m'] = {ob.name:sight.check_mesh(ob) for ob in added}
    report['geometry'] = {ob.name:sight.fingerprint(ob)[0] for ob in added}
    report['straightThrough'] = {ob.name:transmission(ob,race,clear) for ob in added}
    report['selfCrossings'] = [sight.crossing_count(ob) for ob in added]
    report['betweenMeshes'] = 0 if short else len(trial[0][1].overlap(trial[1][1]))
    report['contacts'] = contacts(base,trial)
    report['angular'] = angular(sight,base,sight.bank([original_cap]),trial)
    report['arcCentres_px'] = [aperture(sight,Vector(p['start_m']),Vector(p['speed_m_s']),p['time_s'])
                               for p in report['paths']]
    report['clearance_deg'] = launchers(port,vault,added,trial,sight)
    report['device'] = adapter
    report['host'] = whitewater.__file__
    report['seconds'] = seconds
    print(json.dumps(report,indent=2,allow_nan=False))
    assert not any(report['selfCrossings'])
    assert not report['betweenMeshes']
    assert all(not any(x['solidHits'].values()) for x in report['contacts'].values())
    assert all(set(report['contacts'][obj.name]['sheet'])==set(range(n))
               for obj,n in zip(added,(report['slips'],len(report['paths']))))
    for part in ('Free sheet','Waterline foam'):
        assert all(next(v for n,v in report['tuftContacts'].items() if n.endswith(part)))
    directions = report['angular']
    hits = directions['counts']
    assert hits['wetMetal']==hits['retainedByRace']>hits['retainedByCap']
    assert 0<hits['raceHits']<hits['capHits']/2
    assert directions['meanLipScatter']['race']<directions['meanLipScatter']['cap']/2
    if not short:
        assert report['contacts'][added[-1].name]['jetAndTuft']==[(1,3),(2,4)]
        for i in (1,2):
            assert all(directions['arcSightlines'][f'{i}_{b}']>0 for b in ('upper','middle','lower'))


if __name__=='__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--snapshot',type=Path)
    args.add_argument('--seconds',type=float,default=0.)
    args.add_argument('--clear',action='store_true')
    args.add_argument('--short',action='store_true')
    req = args.parse_args()
    run(req.snapshot,req.clear,req.short,req.seconds)

