"""An equal-camera-sample study. One render per shared queue turn."""
import argparse
import json
from pathlib import Path
import time

import bpy
import numpy as np

from . import module as locker
from .study import CACHE, CLOSE, digest, stage

TARGET = CACHE/'resolution'
BOX = (224,16,688,352)
CASES = {'double':(2,32,True),'double-air':(2,32,False),'fibre':(1,128,True),
         'tuft':(1,128,True)}


def run(tag, seed, pinned):
    k, samples, lint = CASES[tag]
    s,adapter = stage(CLOSE,720*k,samples,seed,pinned)
    r = s.render
    build = locker.build(s)
    r.use_border = r.use_crop_to_border = True
    x,y,b,d = BOX
    # Account for the integer truncation in Cycles' border conversion.
    r.border_min_x,r.border_max_x = (x+.03)/720, (b+.03)/720
    r.border_min_y,r.border_max_y = (405-d+.03)/405,(405-y+.03)/405
    s.objects[locker.PREFIX+locker.MOTES].hide_render = not lint
    meta = dict(case=tag,seed=seed,device=adapter,samples=samples,scale=k,box=BOX,
                blender=bpy.app.version_string,module=digest(locker.__file__),
                runner=digest(__file__),base=digest(Path(__file__).with_name('study.py')),
                layout=build['layoutSeed'])
    if tag in ('tuft','fibre'):
        from . import treatment
        meta.update(treatment=digest(treatment.__file__),change=treatment.apply(s,tag))
    path = TARGET/(tag+'-'+str(seed))
    print('CROP',path,flush=True)
    r.image_settings.file_format = 'OPEN_EXR'
    r.image_settings.color_mode,r.image_settings.color_depth = 'RGB','32'
    r.filepath = str(path.with_suffix('.exr'))
    start = time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Render cancelled')
    raw = bpy.data.images.load(r.filepath)
    w,h = raw.size
    print('SIZE',w,h,flush=True)
    assert (w,h)==((b-x)*k,(d-y)*k)
    a = np.empty((h,w,4),dtype=np.float32)
    raw.pixels.foreach_get(a.ravel())
    np.save(path.with_suffix('.npy'),a[::-1,:,:3])
    meta.update(linear=digest(path.with_suffix('.npy')),elapsedWithQueue=round(time.monotonic()-start,2))
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode,r.image_settings.color_depth = 'RGB','8'
    bpy.data.images['Render Result'].save_render(str(path.with_suffix('.png')),scene=s)
    path.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
    print('PRINT',tag,seed,meta['elapsedWithQueue'],flush=True)
    return adapter


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases',nargs='+',choices=list(CASES))
    parser.add_argument('--seeds',type=int,nargs='+',default=[173,881])
    args = parser.parse_args()
    TARGET.mkdir(exist_ok=True,parents=True)
    pin = json.loads((CACHE/'survey.json').read_text(encoding='utf8'))['adapter']
    for seed in args.seeds:
        for tag in args.cases:
            pin = run(tag,seed,pin)
