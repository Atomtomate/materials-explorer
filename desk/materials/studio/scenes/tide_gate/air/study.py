"""Print a matched strip through the common gate. Run from Studio via cycles_device."""
import argparse
import json
from pathlib import Path
import time
import bpy
import cycles_device
from concepts.transport.bench.run import prepare, compositor, digest
from . import module, stage


CASES = ('clear', 'control', 'angle', 'height', 'field', 'unlit', 'beam')


def print_strip(args, case, pinned):
    dest = args.dest.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    s = prepare(args.width, args.samples)
    device = cycles_device.configure(s, pinned['backend'] if pinned else None)
    if pinned and device != pinned:
        raise RuntimeError('Device changed')
    r, c = s.render, s.cycles
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = .25, 1
    r.border_min_y, r.border_max_y = .25, .6875
    c.seed, c.volume_bounces, c.max_bounces = args.seed, 2, 5
    c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 1, 2, 2
    lights = stage.build(s, 'night' if case in ('unlit', 'beam') else 'dawn', case == 'beam')
    if case == 'clear':
        air = None
    elif case in ('height', 'angle'):
        air = module._install(s, module._banks(case == 'height', case == 'angle'), case)
    else:
        air = module.build(s, 'control' if case == 'control' else 'field')
    compositor(s, dest, case)
    r.filepath = str(dest/(case+'.png'))
    t0 = time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Render cancelled')
    seconds = round(time.monotonic()-t0, 3)
    dimensions = [r.resolution_x*3//4, r.resolution_y*7//16]
    record = dict(case=case, lights=lights, air=air, device=device, seconds=seconds,
                  version=bpy.app.version_string, width=args.width, size=dimensions,
                  samples=c.samples, seed=c.seed, volumeBounces=c.volume_bounces,
                  volumeBiased=c.volume_biased, exposure=s.view_settings.exposure,
                  source={f.name:digest(f) for f in (Path(__file__), Path(module.__file__),
                                                     Path(stage.__file__))},
                  files={f.name:digest(f) for f in (dest/(case+'.'+ext) for ext in ('exr', 'png'))})
    (dest/(case+'.json')).write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
    print(case, dimensions, seconds, 'seconds including queue', flush=True)
    return device


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest', type=Path)
    parser.add_argument('cases', choices=CASES, nargs='+')
    parser.add_argument('--width', type=int, default=1536)
    parser.add_argument('--samples', type=int, default=24)
    parser.add_argument('--seed', type=int, default=173)
    args = parser.parse_args()
    if args.width % 256 or args.width < 512 or args.samples < 1:
        parser.error('Choose a multiple of 256 ≥512 and at least one sample')
    pinned = None
    for case in args.cases:
        pinned = print_strip(args, case, pinned)
