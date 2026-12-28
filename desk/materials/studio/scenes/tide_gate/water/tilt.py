"""Repeat only the caustic strip with the sun 12 degrees off zenith."""
import hashlib
import json
from math import radians
from pathlib import Path
import sys
import time
import bpy
import cycles_device
from . import run


def main(dest):
    meta = json.loads((dest/'focus.json').read_text(encoding="utf-8"))
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    for name,value in meta['source'].items():
        assert value == digest(Path(__file__).with_name(name))
    s = run.prepare(meta['width'],meta['samples'])
    device = cycles_device.configure(s,meta['device']['backend'])
    assert device == meta['device']
    s.cycles.seed = meta['seed']
    s.cycles.max_bounces, s.cycles.volume_bounces = 10, meta['volumeBounces']
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.threads = 4
    params = run.focus(s,meta['width'])
    assert params == meta['parameters']
    s.objects['Test sun'].rotation_euler = (0,radians(12),0)
    params['zenith_deg'] = 12.
    run.compositor(s,dest,'tilt')
    png, raw = dest/'tilt.png', dest/'tilt.exr'
    s.render.filepath = str(png)
    start = time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Render cancelled')
    meta['source']['tilt.py'] = digest(Path(__file__))
    meta.update(tag='tilt',parameters=params,device=device,version=bpy.app.version_string,
                seconds=round(time.monotonic()-start,3),files={p.name:digest(p) for p in (png,raw)})
    (dest/'tilt.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8')
    print("Printed tilt",meta['seconds'],"s incl. queue")


if __name__ == '__main__':
    main(Path(sys.argv[1]))
