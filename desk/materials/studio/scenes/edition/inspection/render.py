"""Render one registered, native-resolution view of the revised observatory."""
import argparse
from hashlib import sha256
import json
from math import ceil, dist
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from scenes.edition.render import TARGETS, replacements


ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / '.work/observatory-supervision/zoom'
VIEWS = Path(__file__).with_name('targets.json')
FRAMES = {'0615-off': '06:15', '0000-on': '00:00'}
FACTORS = (2, 6, 18)
WIDTH, HEIGHT = 1664, 936
MARGIN = 32  # Extra native pixels for the denoiser and compositor.


def target(data, subject, factor):
    if (data['width'], data['height']) != (WIDTH, HEIGHT) or set(data['views']) != set(TARGETS):
        raise ValueError('Expected the three studies in the original 1664 × 936 frame')
    series = data['views'][subject]
    if [v['factor'] for v in series] != list(FACTORS):
        raise ValueError('Expected 2×, 6×, 18× in order')
    left, top, right, bottom = 0, 0, WIDTH, HEIGHT
    for view in series:
        x, y, w, h = view['rect']
        if not (all(type(v) is int for v in view['rect']) and left <= x < x+w <= right
                and top <= y < y+h <= bottom):
            raise ValueError(f'Invalid or unnested {subject} crop')
        left, top, right, bottom = x, y, x+w, y+h
    return series[FACTORS.index(factor)]


def inputs(args):
    # Reuse the production resolver, full-resolution rig and source fingerprints.
    js = """const E=require('./scenes/edition/runner.cjs'), M=require('./scenes/model.js');
    const [time,threads]=process.argv.slice(1);
    console.log(JSON.stringify(E.planFor(M.create(time), {threads:Number(threads)})));"""
    job = json.loads(subprocess.check_output(
        ['node', '-e', js, FRAMES[args.frame], str(args.threads)], cwd=ROOT))
    assert job['frame'] == args.frame and job['only'] == list(TARGETS) and job['width'] == WIDTH
    job['samples'] = args.samples
    raw = VIEWS.read_bytes().replace(b'\r\n', b'\n')
    worker = Path(__file__).read_bytes().replace(b'\r\n', b'\n')
    view = target(json.loads(raw), args.subject, args.factor)
    return job, view, {'targetsSHA256': sha256(raw).hexdigest(),
                       'workerSHA256': sha256(worker).hexdigest()}


def register(scene, view):
    """Narrow the film gate around an off-axis rectangle. The lens and eye stay fixed."""
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector

    camera, render = scene.camera, scene.render
    lens = camera.data
    assert (render.resolution_x, render.resolution_y, render.resolution_percentage) == (WIDTH, HEIGHT, 100)
    assert lens.type == 'PERSP' and lens.sensor_fit == 'HORIZONTAL'
    assert render.pixel_aspect_x == render.pixel_aspect_y and not render.use_border
    pose, focal = camera.matrix_world.copy(), lens.lens
    x, y, w, h = view['rect']
    f = view['factor']
    width, height = w*f, h*f

    def gate():
        return {'sensorWidthMm': lens.sensor_width, 'shiftX': lens.shift_x, 'shiftY': lens.shift_y,
                'resolution': [render.resolution_x, render.resolution_y]}

    def project(p):
        uv = world_to_camera_view(scene, camera, p)
        assert uv.z > 0
        return [uv.x * render.resolution_x, (1-uv.y) * render.resolution_y]

    # Sample actual full-frame rays at the crop boundary, centre and corner
    # pixel centres. Reproject world points at multiple depths through both gates.
    original = gate()
    frame = lens.view_frame(scene=scene)
    lo, hi = min(p.x for p in frame), max(p.x for p in frame)
    low, high = min(p.y for p in frame), max(p.y for p in frame)
    z = frame[0].z
    samples = [(u, v) for u in (0, width/2, width) for v in (0, height/2, height)]
    samples += [(.5, .5), (width-.5, height-.5)]
    points = []
    for i, (u, v) in enumerate(samples):
        a, b = (x + u/f) / WIDTH, (y + v/f) / HEIGHT
        ray = Vector((lo + a*(hi-lo), high - b*(high-low), z))
        point = pose @ (ray * ((650, 1200, 4500)[i % 3] / -z))
        original_x, original_y = project(point)
        points.append((point, [u, v], [(original_x-x)*f, (original_y-y)*f]))

    # Margins cannot extend outside the original image. Blender imposes a
    # 1 mm sensor minimum, so very narrow gates can require more side margin.
    side = max(MARGIN, ceil(WIDTH*f / lens.sensor_width) - width)
    l, r = min(side, x*f), min(side, (WIDTH-x-w)*f)
    t, b = min(MARGIN, y*f), min(MARGIN, (HEIGHT-y-h)*f)
    rw, rh = width+l+r, height+t+b
    cx, cy = WIDTH*(.5-lens.shift_x), HEIGHT*.5 + WIDTH*lens.shift_y
    lens.sensor_width *= rw / (WIDTH*f)
    lens.shift_x = ((x-cx)*f - l + rw*.5) / rw
    lens.shift_y = ((cy-y)*f + t - rh*.5) / rw
    render.resolution_x, render.resolution_y = rw, rh
    assert camera.matrix_world == pose and lens.lens == focal
    assert (render.resolution_x, render.resolution_y) == (rw, rh)
    probes = []
    for point, intended, expected in points:
        u, v = project(point)
        actual = [u-l, v-t]
        error = max(dist(expected, actual), dist(intended, actual), dist(intended, expected))
        assert error < .1, (intended, expected, actual, error)
        probes.append({'targetPx': intended, 'mappedFullPx': expected, 'cropPx': actual, 'errorPx': error})
    return {'fullCamera': original, 'cropCamera': gate(), 'paddingLTRB': [l, t, r, b],
            'maxErrorPx': max(p['errorPx'] for p in probes), 'probes': probes}


def save_pixels(raw, path, report):
    """Discard the compositor margin after the native render, never resample it."""
    from PIL import Image
    w, h = report['width'], report['height']
    l, t, r, b = report['registration']['paddingLTRB']
    with Image.open(raw) as image:
        assert image.mode == 'RGB' and image.size == (l+w+r, t+h+b)
        pixels = image.crop((l, t, l+w, t+h))
        pixels.save(path, format='PNG')
        report['rgbSHA256'] = sha256(pixels.tobytes()).hexdigest()
    report['pngSHA256'] = sha256(path.read_bytes()).hexdigest()


def run(args):
    import bpy
    import numpy
    import PIL
    from scenes.trial import build

    if not __debug__ or bpy.app.version[:2] != (5, 2):
        raise RuntimeError('Use Blender 5.2 with Python assertions enabled')
    job, view, files = inputs(args)
    with replacements(job['only'], build) as defaults:
        scene, materials = build.prepare(job)
    scene.render.threads = args.threads
    sky = build.lighting.build(materials, job)
    bpy.context.view_layer.update()
    fixed = build.evidence.measure(scene)
    registration = register(scene, view)
    bpy.context.view_layer.update()
    cycles = scene.cycles
    assert cycles.samples == args.samples and scene.render.threads == args.threads
    assert tuple(sky.size) == (build.lighting.sky.SIZE,) * 2
    settings = {
        'engine': scene.render.engine, 'samples': cycles.samples, 'threads': scene.render.threads,
        'seed': cycles.seed, 'denoise': cycles.use_denoising, 'adaptive': cycles.use_adaptive_sampling,
        'maxBounces': cycles.max_bounces, 'glossyBounces': cycles.glossy_bounces,
        'diffuseBounces': cycles.diffuse_bounces, 'transmissionBounces': cycles.transmission_bounces,
        'clampIndirect': cycles.sample_clamp_indirect, 'skySize': list(sky.size),
        'transform': scene.view_settings.view_transform, 'look': scene.view_settings.look,
        'exposureEV': scene.view_settings.exposure, 'lensMm': scene.camera.data.lens,
        'eyeMm': list(scene.camera.location),
    }
    report = {
        **{k: job[k] for k in ('document', 'room', 'rig', 'frame', 'sources', 'sourceSHA256',
                               'samples', 'threads')},
        **files, **view, 'subject': args.subject, 'checkOnly': args.check,
        'width': view['rect'][2] * args.factor, 'height': view['rect'][3] * args.factor,
        'renderer': bpy.app.version_string, 'buildHash': bpy.app.build_hash.decode('ascii'),
        'libraries': {'numpy': numpy.__version__, 'Pillow': PIL.__version__},
        'defaults': defaults, 'fixed': fixed, 'registration': registration, 'settings': settings,
    }
    output = OUTPUT / args.subject
    output.mkdir(exist_ok=True, parents=True)
    stem = f'{args.frame}-{args.factor}'
    record = output / (stem + ('.check.json' if args.check else '.json'))
    with TemporaryDirectory(dir=output) as tmp:
        folder = Path(tmp)
        if not args.check:
            scene.render.filepath = str(folder / 'padded.png')
            result = bpy.ops.render.render(write_still=True)
            assert 'FINISHED' in result, result
            save_pixels(folder / 'padded.png', folder / 'image.png', report)
        if inputs(args) != (job, view, files):
            raise RuntimeError('Inspection source changed during this view. Retry it.')
        pending = folder / 'report.json'
        pending.write_text(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2) + '\n',
                           encoding='utf-8')
        if not args.check:
            (folder / 'image.png').replace(output / (stem + '.png'))
        pending.replace(record)
    print('INSPECTION', record, fixed['geometrySHA256'], registration['maxErrorPx'], 'px', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('subject', choices=tuple(TARGETS))
    parser.add_argument('factor', type=int, choices=FACTORS)
    parser.add_argument('frame', choices=tuple(FRAMES))
    parser.add_argument('--check', action='store_true', help='Verify the full scene and camera without rendering')
    parser.add_argument('--samples', type=int, default=28)
    parser.add_argument('--threads', type=int, choices=range(1, 9), default=6)
    args = parser.parse_args()
    if args.samples < 1:
        parser.error('Expected a positive sample count')
    run(args)


if __name__ == '__main__':
    main()
