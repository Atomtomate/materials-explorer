"""One optional surroundings pass over the three selected studies. Run from Studio."""
import argparse
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from unittest.mock import patch
from scenes.edition.render import EDITION, TARGETS, replacements
from scenes.edition.inspection.render import register, save_pixels

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parents[2]
OUT = STUDIO / '.work' / 'room_pass'
BASE = 'e4bdd08624d79e919d94bc078b83f3e1d41e31eccc69b13fcc2182e4548e63b8'
VIEWS = {'dawn': ('0615-off', None), 'night': ('0000-on', None),
         'press': ('0615-off', [48, 398, 648, 488])}
# Choose the same three builders even when the main viewer still uses the earlier studies.
STUDIES = dict(zip(TARGETS, (
    'scenes.studies.star_glass.examples.orrery.terminal.study',
    'scenes.studies.reading_lamp.examples.reflector.study',
    'scenes.studies.atlas.study')))
LAYERS = ('desk', 'interior', 'sky')


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def setup(frame):
    # Resolve time and lamp using the same closed room model as the viewer.
    code = """const m=require('./scenes/model.js'), r=require('./scenes/edition/runner.cjs');
    const doc=r.all().find(d=>m.resolve(d).frame===process.argv[1]);
    const {rig,document,width,samples,threads}=r.planFor(doc,{threads:6});
    console.log(JSON.stringify({rig,document,width,samples,threads}))"""
    return json.loads(subprocess.check_output(['node', '-e', code, frame], cwd=STUDIO))


def sources(stage):
    paths = [HERE / 'render.py']
    if stage == 'pass':
        paths.extend(HERE / (name + '.py') for name in LAYERS)
    return {f.name: sha256(f.read_bytes().replace(b'\r\n', b'\n')).hexdigest() for f in paths}


def rig_state(scene):
    return {o.name: [list(map(list, o.matrix_world)), o.data.energy, list(o.data.color)]
            for o in scene.objects if o.type == 'LIGHT'}


def apply_layers(scene, materials, job):
    import bpy
    report = {}
    for layer in LAYERS:
        module = import_module('scenes.studies.room_pass.' + layer)
        args = {**materials, '_sky': job['rig']['sky']} if layer == 'sky' else materials
        changes = module.apply(scene, args)
        bpy.context.view_layer.update()
        if set(report) & changes.keys():
            raise ValueError('Two layers own the same row')
        for role, names in changes.items():
            if not isinstance(names, list) or not names or any(n not in scene.objects for n in names):
                raise ValueError((role, names))
            report[role] = sorted(set(names))
        print('Applied', layer, len(changes), flush=True)
    return report


def run(stage, view, check):
    import bpy
    import cycles_device
    from scenes.trial import build

    OUT.mkdir(exist_ok=True, parents=True)
    stem = view + '-' + stage
    png, record = OUT / (stem + '.png'), OUT / (stem + '.json')
    if not check and (png.exists() or record.exists()):
        raise FileExistsError(stem)
    files = sources(stage)
    job = setup(VIEWS[view][0])
    assert (job['width'], job['samples'], job['threads']) == (1664, 28, 6)
    with patch.dict(EDITION, STUDIES), replacements(list(TARGETS), build, edition=True) as defaults:
        scene, materials = build.prepare(job)
    scene.render.threads = job['threads']
    build.lighting.build(materials, job)
    bpy.context.view_layer.update()
    assert defaults['star-glass']['terminalDeg'] == -15
    initial = build.evidence.measure(scene)
    if initial['geometrySHA256'] != BASE:
        raise ValueError(('Unexpected study geometry', initial['geometrySHA256']))
    lights = rig_state(scene)
    changes = apply_layers(scene, materials, job) if stage == 'pass' else {}
    final = build.evidence.measure(scene) if changes else initial
    assert lights == rig_state(scene)
    for k in ('framing', 'eyeMm', 'lensMm', 'shiftY', 'exposureEV', 'transform', 'look', 'seed'):
        assert initial[k] == final[k], k
    device = cycles_device.configure(scene)
    rect = VIEWS[view][1]
    result = dict(stage=stage, view=view, base=BASE, settings=defaults, sources=files, fixed=final,
                  rigSHA256=digest([job, lights]), changes=changes, device=device, seed=scene.cycles.seed,
                  samples=scene.cycles.samples, version=bpy.app.version_string, width=1664, height=936,
                  document=job['document'], registration={'paddingLTRB': [0, 0, 0, 0]})
    if rect:
        result.update(rect=rect, factor=2, width=2*rect[2], height=2*rect[3],
                      registration=register(scene, dict(rect=rect, factor=2)))
    print('ROOM_PASS', stem, final['pieces'], final['vertices'], len(changes), result['rigSHA256'], flush=True)
    if check:
        record = OUT / (stem + '-check.json')
    else:
        with TemporaryDirectory(dir=OUT) as tmp:
            raw = Path(tmp) / 'capture.png'
            scene.render.filepath = str(raw)
            bpy.ops.render.render(write_still=True)
            assert sources(stage) == files, 'Layer source changed during exposure'
            save_pixels(raw, png, result)
    with record.open('w' if check else 'x', encoding='utf8') as fp:
        json.dump(result, fp, allow_nan=False, sort_keys=True, indent=2)
    print('Verified', record.name, device, flush=True)


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('stage', choices=('base', 'pass'))
    args.add_argument('view', choices=VIEWS)
    args.add_argument('--check', action='store_true')
    run(**vars(args.parse_args()))
