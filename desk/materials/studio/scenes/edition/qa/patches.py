"""Sample the contested area of each 18x view at three ray budgets.

From Studio: python -B -m scenes.edition.qa.patches reading-lamp
Use --early only when the private 515c7fc04a8d build snapshot exists.
Images and scene-linear passes are diagnostics. No viewer files are touched.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import time

from scenes.edition.inspection import render
from scenes.edition.render import replacements
from scenes.edition.qa import passes, quality

CROPS = {'reading-lamp': (570, 418), 'star-glass': (504, 80)}
SIZE = (416, 384)
PAD = 52
SAMPLES = (12, 28, 112)


RUNNERS = (
    'ca624685192acb63dd62dee7e5e9204600c53c7b6d75f5f09808a878dc2b7684',
    '153bc31afc274a29e0832fa6827aed409aedf13d8bb088f64960ac473e87a9c5',
)
DEVICE_RUNNER = '29ecd0b4e3f55f932cbb3ac8e3568d082188f0776c51bd9b9befb655de518249'
EDITION_RUNNER = '40fa844665c0ef412d0a893b11dd046565615574063cccb7174ea9f1f2626e8c'
BASE_WORKER = 'be6ec84f9f965e389879f107b08fcbddd2d0c9c9d40c68ce510892c7fe618fc3'
EDITION_WORKER = '7381532717126c02586e3d076a188d8c6aaae9e6d012007a0fcef1f2362afedd'
REPORT_FILTER = b"""    // The atlas writes its fit results here after a build. Other JSON files
    // remain inputs so that any change to an authored definition invalidates the batch.
    .filter(s=>id!=='atlas'||s!=='measurements.json')
"""


def verify_runner(old, new):
    """Prove the exact device-launch and generated-report edits against the archive."""
    if old == new:
        return
    assert old == RUNNERS[0] and new in (RUNNERS[1], DEVICE_RUNNER, EDITION_RUNNER)
    raw = (render.ROOT / 'scenes/edition/runner.cjs').read_bytes().replace(b'\r\n', b'\n')
    assert quality.digest(raw) == new
    if new == EDITION_RUNNER:
        # Remove only the new dependency list. Prove the exact intermediate bytes.
        start = raw.index(b'  // Only dependencies loaded by the selected default builds')
        end = raw.index(b'fs.readdirSync(directory,{recursive:true})', start)
        raw = raw[:start] + b'  const inputs=' + raw[end:]
        assert quality.digest(raw) == DEVICE_RUNNER
    if new in (DEVICE_RUNNER, EDITION_RUNNER):
        # Undo just the launch flags and added device calls in memory. Both
        # intermediate files have fixed, independently measured SHA-256 values.
        raw = raw.replace(b'...devices.flags(env,plan.device)', b"'-B','-u'")
        raw = b'\n'.join(line for line in raw.split(b'\n')
                         if b'devices.' not in line and not line.startswith(b'const devices=require('))
        assert quality.digest(raw) == RUNNERS[1]
    assert raw.count(REPORT_FILTER) == 1
    assert quality.digest(raw.replace(REPORT_FILTER, b'')) == old


def verify_worker(old, new):
    """Prove the two closed builder paths and the explicit worker opt-in only."""
    assert (old, new) == (BASE_WORKER, EDITION_WORKER)
    raw = (render.ROOT / 'scenes/edition/render.py').read_bytes().replace(b'\r\n', b'\n')
    assert quality.digest(raw) == new
    raw = raw[:raw.index(b'EDITION = {')] + raw[raw.index(b'\n\n@contextmanager'):]
    raw = raw[:raw.index(b'    # Inspection requests')] + raw[raw.index(b'    settings, invoked'):]
    raw = raw.replace(b', *, edition=None', b'').replace(b', edition=True', b'')
    raw = raw.replace(b'EDITION[name] if edition else ', b'')
    assert quality.digest(raw) == old


def verify_sources(old, new):
    verify_runner(old['runner'], new['runner'])
    verify_worker(old['worker'], new['worker'])
    assert old == {**new, 'runner': old['runner'], 'worker': old['worker'], 'revisions': old['revisions']}


def plan(early, job=None):
    if job is None:
        job = quality.current()
    if not early:
        return job
    quality.FROZEN = quality.WORK / 'snapshot-2'
    archive = json.loads((render.ROOT / 'scenes/inventory/proofs/early.json').read_text('utf8'))
    saved = quality.locked(job)
    encoded = json.dumps(saved['sources'], separators=(',', ':'), ensure_ascii=False).encode()
    assert hashlib.sha256(encoded).hexdigest() == saved['sourceSHA256'] == archive['sourceSHA256']
    verify_sources(saved['sources'], job['sources'])
    return saved


def border(scene, reg, subject):
    """Keep the original film gate. Isolate a small border with denoising margins."""
    left, top = reg['paddingLTRB'][:2]
    u, v = CROPS[subject]
    x, y = u + left - PAD, v + top - PAD
    w, h = SIZE[0] + PAD*2, SIZE[1] + PAD*2
    r = scene.render
    W, H = r.resolution_x, r.resolution_y
    assert 0 < x < x+w < W and 0 < y < y+h < H
    r.use_border = True
    r.use_crop_to_border = True
    r.border_min_x = (x+.125)/W
    r.border_max_x = (x+w+.125)/W
    r.border_min_y = (H-y-h+.125)/H
    r.border_max_y = (H-y+.125)/H
    return (w, h)


def main():
    import bpy
    from PIL import Image
    from scenes.trial import build
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('subject', choices=CROPS)
    parser.add_argument('--early', action='store_true')
    parser.add_argument('--threads', type=int, default=3, choices=range(1,9))
    args = parser.parse_args()
    if args.early and os.environ.get('NOCTURNE_DEVICE', 'CPU').upper() != 'CPU':
        parser.error('This historical sample sweep requires NOCTURNE_DEVICE=CPU')
    assert __debug__ and bpy.app.version[:2] == (5, 2)
    job = plan(args.early)
    assert job['frame'] == '0615-off'
    target = render.target(json.loads(render.VIEWS.read_text('utf8')), args.subject, 18)
    dest = quality.WORK / 'patches' / job['sourceSHA256'][:12] / args.subject
    dest.mkdir(parents=True, exist_ok=True)
    print('Preparing', args.subject, job['sourceSHA256'], flush=True)
    with replacements(job['only'], build, edition=not args.early) as defaults:
        scene, materials = build.prepare(job)
    build.lighting.build(materials, job)
    scene.render.threads = args.threads
    bpy.context.view_layer.update()
    fixed = build.evidence.measure(scene)
    if args.early:
        archive = json.loads((render.ROOT / 'scenes/inventory/proofs/early.json').read_text('utf8'))
        assert fixed['geometrySHA256'] == archive['geometrySHA256']
        view = next(v for v in archive['images'].values()
                    if v['subject'] == args.subject and v['factor'] == 18)
        assert target['rect'] == view['rect']
    reg = render.register(scene, target)
    expected = border(scene, reg, args.subject)
    bpy.context.view_layer.update()
    scene.render.use_persistent_data = True
    passes.attach(scene, dest)
    output, = (n for n in scene.compositing_node_group.nodes if n.label == 'Scene-linear before glare')
    common = dict(subject=args.subject, patch=[*CROPS[args.subject], *SIZE], padding=PAD,
                  sourceSHA256=job['sourceSHA256'], geometrySHA256=fixed['geometrySHA256'],
                  frame=job['frame'], defaults=defaults, registration=reg, renderer=bpy.app.version_string,
                  rig=job['rig'], view=target, threads=args.threads)
    settings = quality.profile(scene)
    for count in SAMPLES:
        folder = dest / str(count)
        folder.mkdir(exist_ok=True)
        output.directory = str(folder)
        file = folder / 'image.png'
        scene.render.filepath = str(file)
        scene.cycles.samples = count
        assert quality.profile(scene) == {**settings, 'samples':count}
        start = time.monotonic()
        result = bpy.ops.render.render(write_still=True)
        assert 'FINISHED' in result
        with Image.open(file) as im:
            assert im.mode == 'RGB' and im.size == expected, (im.mode, im.size, expected)
        files = [file, folder / 'noisy.exr', folder / 'denoised.exr']
        checks = {f.name:quality.digest(f.read_bytes()) for f in files}
        report = dict(**common, profile=quality.profile(scene), hashes=checks,
                      seconds=round(time.monotonic()-start, 1))
        assert plan(args.early) == job
        (folder / 'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n', encoding='utf8')
        print(args.subject, count, 'samples', report['seconds'], 'seconds', flush=True)


if __name__ == '__main__':
    main()
