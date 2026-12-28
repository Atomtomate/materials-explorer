"""CPU geometry, coverage and contact checks against the frozen torrent."""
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


def check_run(a,b,builder,torrent):
    """Check that the upstream and terminal rings stay fixed."""
    old,new = a.data,b.data
    assert len(old.vertices)==len(new.vertices)
    prior = old.attributes[torrent._FIELD].data
    field = new.attributes[torrent._FIELD].data
    changed = held = 0
    for i,(before,after) in enumerate(zip(old.vertices,new.vertices)):
        ring = i//torrent._SIDES % builder._NR
        moved = before.co!=after.co or prior[i].value!=field[i].value
        if ring<builder._FIRST or ring>=builder._NR-2:
            held += 1
            assert not moved
        changed += int(moved)
    return dict(heldVertices=held,changedVertices=changed)


def contacts(all_banks,trial):
    stats = {}
    body = trial[0][1]
    for name,bvh,_ in all_banks:
        if name.endswith(('Free sheet','Whitewater • Froth','Waterline foam')):
            streams = sorted({i//1042+1 for i,j in body.overlap(bvh)})
            assert len(streams)==7
            stats[name] = dict(streams=streams,
                hits=[len({i//8 for i,j in bank.overlap(bvh)}) for _,bank,_ in trial[1:]])
        if any(s in name for s in ('Copper barrel','Stone arch','Headlands','Water worn')):
            counts = [len(tree.overlap(bvh)) for _,tree,_ in trial]
            assert not any(counts),name
            stats[name] = counts
    return stats


def column(bank,sight,d,limit):
    """Straight, unrefracted coverage over both boundaries of each spray parcel."""
    distance,seen = 0.,1.
    for i in range(64):
        if distance>=limit:
            return 1.-seen,i
        hit = sight.hit(bank,sight.EYE+d*distance,d,limit-distance)
        if not hit:
            return 1.-seen,i
        seen *= 1.-hit[3]
        distance += hit[-1]+.00018
    raise AssertionError('Too many transparent faces')


def longest(mask,threshold,y0=215,y1=320):
    # Allow a one pixel shift left or two right at each successive row.
    prev,best = {},0
    for j in range(y0,y1):
        next_row = {}
        for i in range(407,500):
            if mask.get((i,j),0.)>=threshold:
                depth = 1+max(prev.get(x,0) for x in range(i-2,i+2))
                next_row[i] = depth
                best = max(best,depth)
        prev = next_row
    return best


def raster(before,after):
    """Mean interception in 2 by 3 pixel cells. This is a geometric mask."""
    chars = ' .:-=+*#%@'
    def row(mask,j):
        samples = [sum(mask[x,y] for x in (i,i+1) for y in range(j,j+3))/6
                   for i in range(380,506,2)]
        return ''.join(chars[round((len(chars)-1)*a)] for a in samples)
    print('    Model 10'+' '*56+'Breakers')
    for j in range(208,364,3):
        print(f'{j:3}',row(before,j),' | ',row(after,j))


def measure(sight,base,prior,trial,chart=False):
    """Paired first hits and integrated fine spray in the original inlet."""
    rects = dict(sight.WINDOWS)
    rects.update(turn=(412,224,489,251),flight=(420,284,500,316),
                 bank=(390,318,430,355),join=(433,310,492,334))
    windows = {key:Counter() for key in rects}
    before,after = {},{}
    counts = Counter()
    layers,through = [],[]
    core = [t for t in base if t[0].endswith('Whitewater • Froth')]
    solid = [t for t in base if t not in core]
    for j in range(196,377):
        for i in range(365,528):
            d = (sight.FORWARD + sight.RIGHT*((i+.5-512)/sight.FOCAL)
                 +sight.UP*((287.5-j)/sight.FOCAL)).normalized()
            held = sight.hit(base,sight.EYE,d)
            limit = held[-1] if held else 40.
            was = sight.hit(prior,sight.EYE,d,limit)
            now = sight.hit(trial[:2],sight.EYE,d,limit)
            spray,n = column(trial[2:],sight,d,now[-1] if now else limit)
            w = was[3] if was else 0.
            v = now[3] if now else 0.
            after[i,j] = v+(1.-v)*spray
            before[i,j] = w
            if j<235:
                counts['changedThrough234'] += int(abs(w-after[i,j])>.00001)
            if held and 'Copper barrel' in held[0]:
                counts['grille'] += 1
                counts['grilleLoss'] += int(now is not None or n>0)
            if n>0:
                layers.append(n)
                keep = sight.hit(solid,sight.EYE,d)
                end = keep[-1] if keep else 40.
                if now:
                    end = min(now[-1],end)
                _,depth = column(core+trial[2:],sight,d,end)
                through.append(depth)
            counts['newRays'] += int(now is not None or n>0)
            counts['priorRays'] += int(was is not None)
            for key,(x0,y0,x1,y1) in rects.items():
                if x0<=i<x1 and y0<=j<y1:
                    bucket = windows[key]
                    bucket['previous'] += w
                    bucket['now'] += after[i,j]
                    bucket['veil'] += spray
                    bucket['sprayFaces'] += n
                    bucket['fragments'] += int(now is not None and 'Detached' in now[0])
    stats = {}
    for key,(x0,y0,x1,y1) in rects.items():
        area = (x1-x0)*(y1-y0)
        stats[key] = {k:round(v/area,4) for k,v in windows[key].items()}
    layers.sort()
    through.sort()
    if chart:
        raster(before,after)
    report = dict(windows=stats,sightlines=dict(counts),sprayRays=len(layers),
                  extraFacesP95=layers[int(.95*len(layers))],maxFaces=max(layers),
                  allFacesP95=through[int(.95*len(through))],allMaxFaces=max(through),
                  firstHits={t:[longest(m,t) for m in (before,after)] for t in (.26,.42,.58)})
    return report

def run(snapshot,seconds,chart=False):
    if snapshot:
        sys.path.insert(0,str(snapshot))
    import cycles_device
    from scenes.tide_gate import cascade,port,spring,race,whitewater,vault,torrent
    from scenes.tide_gate.water import smalt,turned
    if snapshot:
        for host in (race,whitewater,spring,cascade,smalt,turned,vault,port,torrent):
            assert Path(host.__file__).resolve().is_relative_to(snapshot.resolve())
    builder = load('breakers',HERE/'breakers.py')
    sight = load('water_check',HERE/'bench'/'whitewater'/'check.py')
    path = load('race_check',HERE/'bench'/'race'/'check.py')
    optical = load('torrent_check',HERE/'bench'/'torrent'/'check.py')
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
    original = torrent.build(s,water)
    sight.local_rocks(s)
    bpy.context.view_layer.update()
    saved = {o.name:sight.fingerprint(o) for o in s.objects}
    def stamp():
        return (s.camera,s.world,s.render.engine,s.cycles.samples,s.view_settings.exposure,
                s.render.resolution_x,s.render.resolution_y,tuple(s.items()),len(bpy.data.materials))
    held = stamp()
    start = time.monotonic()
    report = builder.build(s,water)
    elapsed = time.monotonic()-start
    bpy.context.view_layer.update()
    assert stamp()==held and len(s.objects)==len(saved)+3
    assert report['replaced']==original['objects'][1:]
    for n,before in saved.items():
        expected = (before[0],True,True,before[3]) if n in report['replaced'] else before
        assert sight.fingerprint(s.objects[n])==expected,n
    deps = bpy.context.evaluated_depsgraph_get()
    active = [s.objects[n].evaluated_get(deps) for n in saved
              if not s.objects[n].hide_render and not n.startswith('Water · ')]
    base = sight.bank(active)
    previous = [s.objects[n] for n in report['replaced']]
    added = [s.objects[n] for n in report['objects']]
    prior = optical.pathbank(previous,sight,torrent)
    trial = optical.pathbank(added[:1],sight,torrent)+sight.bank(added[1:])
    audit = {k:v for k,v in report.items() if k not in ('roots_m','objects','replaced')}
    audit.update(device=adapter,host=torrent.__file__,seconds=seconds,build_s=round(elapsed,4),
                 bounds_m={o.name:sight.check_mesh(o) for o in added},
                 locked=check_run(previous[0],added[0],builder,torrent),
                 selfCrossings=sight.crossing_count(added[0]),
                 contacts=contacts(base,trial),coverage=measure(sight,base,prior,trial,chart),
                 clearance_deg=path.launchers(port,vault,added,trial,sight))
    print(json.dumps(audit,allow_nan=False))
    assert not audit['selfCrossings']
    assert not audit['coverage']['sightlines']['grilleLoss']
    assert not audit['coverage']['sightlines']['changedThrough234']
    assert audit['coverage']['firstHits'][.42][1]<audit['coverage']['firstHits'][.42][0]
    for window in ('join','foot'):
        values = audit['coverage']['windows'][window]
        assert values['previous']<values['now']


if __name__=='__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--snapshot',type=Path)
    args.add_argument('--seconds',type=float,default=0.)
    args.add_argument('--map',action='store_true',help='Print the paired coverage masks')
    opts = args.parse_args()
    run(opts.snapshot,opts.seconds,opts.map)
