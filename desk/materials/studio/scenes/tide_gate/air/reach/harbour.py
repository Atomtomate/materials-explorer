"""Print tight crops in the unmodified hatch-3 harbour. Run by file via cycles_device."""
import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import struct
import sys
import time
from types import SimpleNamespace
import bpy
import cycles_device

HERE = Path(__file__).resolve().parent
LOCK = Path('D:/Constellate-render-cache/TideGate/joint/hatch-3/code')
CROPS = {
    # Pixel edges in the full 16:9 gate, measured from upper left.
    'inlet': (1536, (528, 300, 1512, 594)),
    'float': (1536, (1260, 444, 1344, 508)),
    'scope': (6144, (5040, 1776, 5376, 2032)),
    'shaft': (1536, (1040, 300, 1392, 528)),
    'sketch': (1024, (352, 200, 1008, 396)),
}
STATES = ('original', 'open', 'wind')
MOODS = ('dawn','day','night')


def freeze(root):
    """Select the frozen code before importing any part of the assembly."""
    assert 'scenes.tide_gate' not in sys.modules
    sys.path.insert(0, str(root))
    from scenes.tide_gate import expose
    from scenes.tide_gate.air import module
    assert expose.ROOT.resolve() == (root/'scenes/tide_gate').resolve()
    assert expose.digest(root/'cycles_device.py') == expose.digest(Path(cycles_device.__file__))
    assert expose.digest(Path(module.__file__)) == expose.digest(HERE.parent/'module.py')
    return expose, module


def load_wind(path):
    spec = spec_from_file_location('wind', path)
    wind = module_from_spec(spec)
    spec.loader.exec_module(wind)
    return wind


def assemble(host, baseline, mood, state, crop, beam, seed, samples, pinned=None, wind=None):
    width, rect = CROPS[crop]
    # Always add T1 last so host object ordering stays fixed. All other
    # geometry, lamp circuits, materials and exposure come straight from T0.
    args = SimpleNamespace(view='inlet', width=width, lamps=[g for g in host.LIGHTS
                           if beam or g != 'Beam'], without=('air',), control=(),
                           samples=samples, seed=seed, bounces=5, groups=True, ev=0.)
    scene, rec = host.assemble(args, mood, pinned)
    before = host.signatures(scene)
    obj0 = set(scene.objects)
    if state == 'wind':
        source = wind or (HERE.parent/'wind.py')
        builder = load_wind(source)
    elif state == 'original':
        source = Path(baseline.__file__)
        builder = baseline
    else:
        source = builder = None
    if builder:
        rec['parts']['air'] = builder.build(scene, 'field')
    new = set(scene.objects)-obj0
    assert host.signatures(scene) == before
    for ob in new:
        assert ob.type == 'MESH' and ob.name.startswith('T1')
        for v in ob.data.vertices:
            x, y, z = ob.location+v.co
            assert -66<=x<=66 and 3.5<=y<=104 and .13<=z<=12
    bpy.context.view_layer.update()
    assert (not any(rec['lights'].values())) if mood == 'day' else (rec['lights']['Beam']==beam)
    if mood == 'dawn':
        assert rec['natural']['azimuth'] == 22.5 and rec['natural']['elevation'] == 8.2
    # T0 fingerprints imported neighbours even if their build is skipped.
    lock = json.loads((HERE/'lock.json').read_text(encoding='utf-8'))
    assert rec['source'].get('air/module.py') == lock['t1']
    rec['source'].pop('air/module.py')
    assert rec['source'] == lock['host'], rec['source']
    r = scene.render
    r.use_border = r.use_crop_to_border = True
    x0,y0,x1,y1 = rect
    h = r.resolution_y
    r.border_min_x, r.border_max_x = (x0+.01)/width, (x1+.01)/width
    r.border_min_y, r.border_max_y = (h-y1+.01)/h, (h-y0+.01)/h
    rec.update(state=state, variantHash=host.digest(source) if source else None,
               crop=crop, rect=rect, airObjects=len(new), totalObjects=len(scene.objects),
               driver=host.digest(Path(__file__)), hostLock=host.digest(HERE/'lock.json'))
    return scene, rec


def print_crop(args, host, baseline, case, pinned):
    mood, state, crop, mode, seed = case.split('-')
    assert mood in MOODS and state in STATES and mode in ('on','off')
    assert mood != 'day' or mode == 'off'
    tag = case+'-'+str(args.samples)
    prefix = args.dest/tag
    if prefix.with_suffix('.json').exists():
        raise FileExistsError(prefix)
    scene, rec = assemble(host, baseline, mood, state, crop, mode=='on',
                          int(seed), args.samples, pinned, args.wind)
    host.compositor(scene,args.dest,tag,rec['lightgroups'],False)
    scene.render.filepath = str(prefix.with_suffix('.png'))
    # The device selector installed its queue hook first. This callback
    # observes the frame after FIFO admission and never acquires the lock.
    marks = []
    def admitted(*_):
        marks.append(time.monotonic())
    handler = bpy.app.handlers.render_pre
    handler.append(admitted)
    start = time.monotonic()
    try:
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError('Render cancelled')
    finally:
        handler.remove(admitted)
    end = time.monotonic()
    rec['secondsAfterQueue'] = round(end-marks[0],3)
    rec['wallIncludingQueue'] = round(end-start,3)
    files = [prefix.with_suffix('.png'), prefix.with_suffix('.exr')]
    files.extend(args.dest/(tag+'-'+g+'.exr') for g in rec['lightgroups'])
    rec['files'] = {p.name:host.digest(p) for p in files}
    x,y,r,b = rec['rect']
    assert struct.unpack('>II',files[0].read_bytes()[16:24])==(r-x,b-y)
    prefix.with_suffix('.json').write_text(json.dumps(rec,indent=2)+'\n', encoding='utf-8')
    print('EXPOSED',tag,rec['secondsAfterQueue'],'s after admission',flush=True)
    return rec['device']


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('cases',nargs='+',help='MOOD-STATE-CROP-BEAM-SEED')
    p.add_argument('--root',type=Path,default=LOCK)
    p.add_argument('--samples',type=int,default=24)
    p.add_argument('--wind',type=Path)
    args = p.parse_args()
    args.dest = args.dest.resolve()
    args.dest.mkdir(exist_ok=True,parents=True)
    host,baseline = freeze(args.root)
    pin = None
    for name in args.cases:
        pin = print_crop(args,host,baseline,name,pin)
