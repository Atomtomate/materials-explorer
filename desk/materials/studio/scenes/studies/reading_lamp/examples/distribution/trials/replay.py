"""Rebuild one registered comparison in a fresh queued CUDA process."""
import argparse
import json
import os
from pathlib import Path
from tempfile import mkdtemp
from types import SimpleNamespace
from .. import check


def change(trial, scene, root, before):
    """Measure the edit against the same freshly assembled Dressed lamp."""
    import bpy
    from ...reflector import hostcheck
    a = before[4]
    if trial == 'axial':
        from . import axial
        b, audit = axial.apply(scene, root, before, check.receipt('side')['matched']['guard'])
        return dict(axial=audit, shaders=[check.digest(a), check.digest(b)],
                    inner=b['globe.envelope'][1])
    if trial == 'side':
        from . import guard, side
        old = guard.sample(root, 'night')
        side.apply(root)
        bpy.context.view_layer.update()
        after = hostcheck.measure(scene, root, 'night')
        audit = guard.match(before, after, old, guard.sample(root, 'night'))
        return dict(assigned=check.digest(after[3]), shaders=check.digest(a),
                    inner=a['globe.envelope'][1], guard=audit)

    from . import opal84
    assert trial == opal84.CHOICE
    opal84.apply(root)
    bpy.context.view_layer.update()
    after = hostcheck.measure(scene, root, 'night')
    assert before[:4] == after[:4], 'Fixture, power, ray or geometry moved'
    b = after[4]
    assert a.keys() == b.keys() and all(len(a[k]) == len(b[k]) for k in a)
    assert [(k, i) for k in a for i, h in enumerate(a[k]) if h != b[k][i]] == [('globe.envelope', 1)]
    return dict(shaders=[check.digest(a), check.digest(b)],
                inner=[m['globe.envelope'][1] for m in (a, b)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', nargs='?', const='opal84', choices=check.SEALS,
                      help='Build and measure without exposing. Defaults to opal84')
    mode.add_argument('--expose', choices=['dressed', *check.SEALS])
    opts = parser.parse_args()
    trial = opts.check or opts.expose
    pair = check.check('opal84' if trial == 'dressed' else trial)
    assert Path.cwd().resolve() == check.STUDIO
    assert os.environ.get('NOCTURNE_DEVICE') == 'CUDA' and os.environ.get('PYTHONHASHSEED') == '0'

    import cycles_device
    from ...reflector import hostcheck
    from ...reflector.parts import inspect_pass as worker

    args = SimpleNamespace(threads=3, width=1120, samples=28, tag='', deep=False,
                           settings=worker.study.resolve({'angleDeg': 0}), linear=True, check=False)
    scene, root, info = worker.setup('night', 'whole', 'dressed', args)
    device = cycles_device.configure(scene, 'CUDA')
    assert scene.render.threads_mode == 'FIXED' and scene.render.threads == args.threads
    assert scene.cycles.samples == args.samples and not scene.cycles.use_animated_seed
    info.update(name=pair['control']['name'], device=device, mode=scene.cycles.device)
    check.setup(pair, json.loads(json.dumps(info)), 'control')
    before = hostcheck.measure(scene, root, 'night')
    fixture, power, ray, geometry, a = before
    fixed = check.receipt('side')['matched'] if trial == 'axial' else pair['matched']
    assert fixture == info['fixture'] and power == fixed['power'] and ray == fixed['ray']
    baseline = fixed['shaders'] if 'guard' in fixed else fixed['shaders'][0]
    assert check.digest(geometry) == fixed['geometry'] and check.digest(a) == baseline

    case = 'control' if opts.expose == 'dressed' else 'pilot'
    row = pair[case]
    if case == 'pilot':
        measured = change(trial, scene, root, before)
        if trial == 'axial':
            power = info['geometry']
            power['values']['bulb'] = measured['axial']['actual']
        match = dict(control=info['name'], controlPNG=pair['control']['pngSHA256'], device=device,
                     sources=info['sources']['sha256'], addon=check.source(Path(__file__).with_name(trial+'.py')),
                     geometry=check.digest(geometry), parts=len(a), slots=sum(map(len, a.values())),
                     fixture=check.digest(fixture), registration=check.digest(info['registration']),
                     power=power, ray=ray, **measured)
        info.update(name=row['name'], version=trial, variant=row['variant'], trial=match)
        check.setup(pair, json.loads(json.dumps(info)), case)
    print('Matched', row['name'], device, len(a), 'parts,', sum(map(len, a.values())), 'slots')
    if opts.check:
        return

    # Only this worker process sees the audited scene and the new output directory.
    folder = Path(mkdtemp(prefix=row['name'] + '-', dir=check.STUDIO / '.work'))
    print('Output', folder, flush=True)
    worker.OUTPUT = folder / 'plates'
    worker.OUTPUT.mkdir()
    worker.study = SimpleNamespace(TRIALS={row['version']: row['variant']}, DEFAULTS=worker.study.DEFAULTS)
    worker.setup = lambda *unused: (scene, root, info)
    worker.shot('night:whole:' + row['version'], args, device)
    check.native(pair, case, folder, archive=False)


if __name__ == '__main__':
    main()
