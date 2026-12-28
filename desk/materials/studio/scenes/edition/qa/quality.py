"""Compare Cycles settings on the same desk. No writes to the registered frames.

Run each case in a fresh process from Studio. See RENDERER.md.
"""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / '.work' / 'observatory-supervision'
FROZEN = WORK / 'optics-checkpoint'
CASES = ('reference', 'samples', 'spatial', 'paths', 'filter')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_imports(directory, revisions, modules):
    """Reject missing and unused inputs before the census traces rays or replaces its report."""
    for key, revision in revisions.items():
        folder = directory / key.replace('-', '_')
        actual = {file.relative_to(folder).as_posix() for file in modules
                  if file.is_relative_to(folder) and file.suffix == '.py'}
        expected = {p for p in revision['files'] if p.endswith('.py')}
        if actual != expected:
            raise RuntimeError(f'{key}: check runner.cjs dependencies. '
                               f'Unlisted {sorted(actual - expected)}, unused {sorted(expected - actual)}')


def current():
    # The same document and source fingerprint used by the edition worker.
    js = ("const M=require('./scenes/model.js');"
          "const E=require('./scenes/edition/runner.cjs');"
          "process.stdout.write(JSON.stringify(E.planFor(M.create(),{threads:6})))")
    return json.loads(subprocess.check_output(['node', '-e', js], cwd=ROOT, timeout=90))


def locked(plan):
    """Reuse an earlier snapshot of the three builders in a local test only."""
    saved = json.loads((FROZEN / 'plan.json').read_text('utf8'))
    for k in ('frame', 'document', 'room', 'rig', 'only', 'width', 'samples'):
        if saved[k] != plan[k]:
            raise RuntimeError(f'The original {k} has changed')
    if saved['sources']['original'] != plan['sources']['original']:
        raise RuntimeError('The original desk changed')
    for key, study in saved['sources']['revisions'].items():
        for fn, checksum in study['files'].items():
            file = FROZEN / key.replace('-', '_') / fn
            data = file.read_bytes()
            if file.suffix in ('.py', '.json', '.js', '.cjs'):
                data = data.replace(b'\r\n', b'\n')
            if digest(data) != checksum:
                raise RuntimeError('Study changed since checkpoint: '+fn)
    import scenes.studies
    scenes.studies.__path__ = [str(FROZEN)]
    plates = importlib.import_module('scenes.studies.atlas.plates')
    plates._FONT = ROOT.parents[2] / 'assets/games/wow/fonts/Cinzel.ttf'
    if not plates._FONT.is_file():
        raise FileNotFoundError(plates._FONT)
    return saved


def profile(scene):
    c = scene.cycles
    result = {k:getattr(c,k) for k in ('samples','seed','use_denoising','use_adaptive_sampling',
              'max_bounces','diffuse_bounces','glossy_bounces','transmission_bounces',
              'transparent_max_bounces','sample_clamp_indirect','blur_glossy','filter_width')}
    result.update(width=scene.render.resolution_x,height=scene.render.resolution_y)
    return result


def run(args):
    import bpy
    from scenes.trial import build
    from scenes.edition.render import replacements
    plan = current()
    if args.checkpoint:
        plan = locked(plan)
    out = WORK / 'quality' / ('checkpoint' if args.checkpoint else 'live') / plan['sourceSHA256'][:12]
    out.mkdir(exist_ok=True,parents=True)
    file = out / (args.case+'.png')
    print('Preparing', args.case, plan['frame'], plan['sourceSHA256'], flush=True)
    with replacements(plan['only'], build, edition=not args.checkpoint) as defaults:
        scene, materials = build.prepare(plan)
    build.lighting.build(materials, plan)
    scene.render.threads = args.threads
    bpy.context.view_layer.update()
    fixed = build.evidence.measure(scene)
    original = profile(scene)
    if args.case == 'spatial':
        # Set the film size *after* constructing the light rig. Passing a
        # different width to lighting would also change the sky texture.
        scene.render.resolution_x *= 2
        scene.render.resolution_y *= 2
    elif args.case != 'reference':
        scene.cycles.samples = 4*plan['samples']
    if args.case == 'paths':
        scene.cycles.max_bounces = 12
        scene.cycles.glossy_bounces = 6
        scene.cycles.diffuse_bounces = 4
        scene.cycles.transmission_bounces = 10
    if args.case == 'filter':
        scene.cycles.filter_width = 1.0
    settings = profile(scene)
    changes = {k:v for k,v in settings.items() if v != original[k]}
    print('Geometry',fixed['geometrySHA256'],'changes',changes,flush=True)
    if args.check:
        return
    passes = {}
    if args.passes:
        from .passes import attach
        passes = attach(scene, out / args.case)
    scene.render.filepath = str(file)
    start = time.monotonic()
    bpy.ops.render.render(write_still=True)
    elapsed = time.monotonic()-start
    if not args.checkpoint and current()['sourceSHA256'] != plan['sourceSHA256']:
        raise RuntimeError('Study changed during the comparison')
    result = dict(frame=plan['frame'], rig=plan['rig'], sourceSHA256=plan['sourceSHA256'],
        fixed=fixed, defaults=defaults, settings=settings, changes=changes, threads=args.threads,
        renderer=bpy.app.version_string, build=bpy.app.build_hash.decode(), case=args.case,
        linearPasses={key:digest(p.read_bytes()) for key,p in passes.items()},
        imageSHA256=digest(file.read_bytes()), seconds=round(elapsed,2))
    file.with_suffix('.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf8')
    print('Completed',file.name,'in',round(elapsed,1),'s',result['imageSHA256'],flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case',choices=CASES)
    parser.add_argument('--threads',type=int,choices=range(1,9),default=6)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--passes',action='store_true',help='Save noisy and denoised scene-linear passes before optical bloom')
    parser.add_argument('--checkpoint',action='store_true',help='Use the operator’s private frozen builders for a matched earlier iteration')
    run(parser.parse_args())
