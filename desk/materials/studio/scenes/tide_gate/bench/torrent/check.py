"""One CPU Blender process. Geometry, contacts and local lighting paths only."""
import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path
import sys
import time

import bpy

HERE = Path(__file__).resolve().parents[2]


def load(name,path):
    spec = importlib.util.spec_from_file_location('scenes.tide_gate.'+name,path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def contacts(base,trial,strides):
    report = {}
    for step,(label,tree,_) in enumerate(trial):
        solid = Counter()
        links = {}
        for old,other,_ in base:
            if any(k in old for k in ('Stone arch','Copper barrel','Water worn','Headlands')):
                solid[old] = len(tree.overlap(other))
            elif old.endswith(('Free sheet','Whitewater • Froth','Crossing water')):
                links[old] = sorted({i//strides[step]+1 for i,j in tree.overlap(other)})
        for n,(name,other,_) in enumerate(trial[:step]):
            links[name] = sorted({(i//strides[step]+1,j//strides[n]+1) for i,j in tree.overlap(other)})
        report[label] = {'solids':dict(solid),'liquid':links}
    return report


def pathbank(added,sight,torrent):
    result = []
    for ob in added:
        name,tree,_ = sight.bank([ob])[0]
        field = [1.-item.value for item in ob.data.attributes[torrent._FIELD].data]
        assert all(0<=v<=1 for v in field)
        values = [sum(field[k] for k in f.vertices)/len(f.vertices) for f in ob.data.polygons]
        result.append((name,tree,values))
    return result


def measure(base,trial,sight,vault):
    """Fixed inlet sightlines and unclipped local sky access."""
    names,covered = Counter(),Counter()
    windows = dict(sight.WINDOWS)
    windows['turn'] = (412,224,489,251)
    windows['flight'] = (420,284,500,316)
    windows['bank'] = (390,318,430,355)
    stats = {k:Counter() for k in windows}
    exposure = Counter()
    clear = [item for item in base if any(p in item[0] for p in
             ('Copper barrel','Stone arch','Headlands','Water worn','Thrift at'))]
    # The existing slivers, openings and key all belong to model 9.
    sky = {m:sight.direction(a,e) for m,(a,e,*_) in vault.KEY.items()}
    for name,a,e in (('wide',-134,32),('cool',124,47),('rim',152,34)):
        sky[name] = sight.direction(a,e)
    for j in range(159,381):
        for i in range(367,540):
            d = (sight.FORWARD+sight.RIGHT*((i+.5-512)/sight.FOCAL)
                 +sight.UP*((287.5-j)/sight.FOCAL)).normalized()
            held = sight.hit(base,sight.EYE,d)
            if held:
                label = held[0]
                names[label] += 1
            added = sight.hit(trial,sight.EYE,d,held[-1] if held else 40.)
            if not added:
                continue
            if held:
                covered[label] += 1
            title,p,n,w,distance = added
            for key,(x0,y0,x1,y1) in windows.items():
                if x0<=i<x1 and y0<=j<y1:
                    stats[key]['hits'] += 1
                    stats[key]['weight'] += w
                    stats[key]['dense'] += int(w>.60)
            exposure['sampled'] += 1
            ray = d.reflect(n)
            if ray.z>.01 and sight.hit(clear,p+ray*.001,ray,40.) is None:
                exposure['reflection'] += 1
            for mood,axis in sky.items():
                if n.dot(axis)>0 and sight.hit(clear,p+.001*axis,axis,40.) is None:
                    exposure[mood] += 1
    fractions = {}
    for key,(x0,y0,x1,y1) in windows.items():
        area = (x1-x0)*(y1-y0)
        obs = stats[key]
        fractions[key] = dict(area=area,hit=round(obs['hits']/area,4),
                              scatter=round(obs['weight']/area,4),
                              dense=round(obs['dense']/area,4))
    protected = {k:dict(firstHit=names[k],kept=names[k]-covered[k]) for k in names
                 if 'Race' in k or 'Copper barrel' in k or 'Waterline foam' in k}
    return dict(preserved=protected,openSky=dict(exposure),windows=fractions)


def run(snapshot,seconds):
    if snapshot:
        sys.path.insert(0,str(snapshot))
    import cycles_device
    from scenes.tide_gate import cascade,port,spring,race,whitewater,vault
    from scenes.tide_gate.water import smalt,turned
    if snapshot:
        for host in (race,whitewater,spring,cascade,smalt,turned,vault,port):
            assert Path(host.__file__).resolve().is_relative_to(snapshot.resolve())
    torrent = load('torrent',HERE/'torrent.py')
    sight = load('water_check',HERE/'bench'/'whitewater'/'check.py')
    path = load('race_check',HERE/'bench'/'race'/'check.py')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    adapter = cycles_device.configure(s,'CPU')
    assert adapter['backend']=='CPU'
    s['tideMood'],s['tideWaterTime'] = 'dawn',seconds
    water = turned.build(s)
    smalt.apply(s)
    cascade.build(s,'field',spillway=True,water=water)
    spring.replace(s,water)
    whitewater.build(s,water,crest=False)
    race.build(s,water)
    sight.local_rocks(s)
    bpy.context.view_layer.update()
    saved = {o.name:sight.fingerprint(o) for o in s.objects}
    def stamp():
        return (s.camera,s.world,s.render.engine,s.cycles.samples,s.view_settings.exposure,
                s.render.resolution_x,s.render.resolution_y,tuple(s.items()))
    held = stamp()
    start = time.monotonic()
    report = torrent.build(s,water)
    elapsed = time.monotonic()-start
    bpy.context.view_layer.update()
    added = [s.objects[n] for n in report['objects']]
    assert stamp()==held and len(s.objects)==len(saved)+len(added)
    assert all(sight.fingerprint(s.objects[n])==before for n,before in saved.items())
    deps = bpy.context.evaluated_depsgraph_get()
    active = [s.objects[n].evaluated_get(deps) for n in saved
              if not s.objects[n].hide_render and not n.startswith('Water · ')]
    base = sight.bank(active)
    trial = pathbank(added,sight,torrent)
    strides = [len(o.data.polygons)//n for o,n in zip(added,(1,len(report['paths']),report['rebounds']))]
    audit = dict(device=adapter,host=race.__file__,seconds=seconds,build_s=round(elapsed,4),
                 faces=report['faces'],bounds_m={o.name:sight.check_mesh(o) for o in added},
                 selfCrossings=[sight.crossing_count(o) for o in added],
                 contacts=contacts(base,trial,strides),lighting=measure(base,trial,sight,vault),
                 clearance_deg=path.launchers(port,vault,added,trial,sight))
    print(json.dumps(audit,allow_nan=False))
    assert not any(audit['selfCrossings'])
    for item in audit['contacts'].values():
        assert len(item['solids'])==4 and not any(item['solids'].values())
    for name,n in zip(report['objects'][1:],(len(report['paths']),report['rebounds'])):
        joins = audit['contacts'][name]['liquid']
        assert len(next(v for k,v in joins.items() if k.endswith('Froth')))==n
    for name,obs in audit['lighting']['preserved'].items():
        if 'Copper barrel' in name:
            assert obs['firstHit']==obs['kept']
        if 'Crossing water' in name:
            assert obs['kept']>.80*obs['firstHit']


if __name__=='__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--snapshot',type=Path)
    args.add_argument('--seconds',type=float,default=0.)
    opts = args.parse_args()
    run(opts.snapshot,opts.seconds)
