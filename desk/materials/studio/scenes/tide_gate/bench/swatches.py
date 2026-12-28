"""Sample the AgX print between, at and beyond the first display cube's limits."""
from pathlib import Path
import hashlib
import json
import sys
import bpy
import numpy as np


def main(dest):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look,s.view_settings.exposure = 'AgX - Medium High Contrast',0
    s.render.dither_intensity = 0.
    fmt = s.render.image_settings
    fmt.file_format,fmt.color_mode,fmt.color_depth = 'PNG','RGB','8'
    bases = dict(white=(1.,1.,1.),dawn=(1.,.68,.385),moon=(.217,.376,1.),
                 star=(.014,.29,1.),mantle=(1.,.559,.165),cabin=(1.,.34,.051),
                 ruby=(1.,.008,.0003),reed=(.178,1.,.06),horizon=(.029,.11,.866),
                 foam=(.675,.925,.99),copper=(.96,.384,.111))
    h,w = len(bases),2049
    # Offset from the knots of each lookup table. Include dark samples inside
    # a single code interval and saturated water glints up to 2^14.
    stops = np.linspace(-19.05,14.,w)
    levels = np.exp2(stops)
    levels[0] = 0.
    a = np.ones((h,w,4),dtype='float32')
    a[:,:,:3] = np.asarray(list(bases.values()))[:,None,:]*levels[None,:,None]
    im = bpy.data.images.new('AgX strip',w,h,float_buffer=True,alpha=False)
    im.colorspace_settings.name = 'Linear Rec.709'
    im.pixels.foreach_set(a[::-1].copy().ravel())
    im.update()
    dest.mkdir(exist_ok=True,parents=True)
    out = dest/'swatches.png'
    im.save_render(str(out),scene=s)
    values=dict(bases=bases,levels=levels.tolist(),sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
                look=s.view_settings.look,version=bpy.app.version_string,colours='Linear Rec.709')
    (dest/'swatches.json').write_text(json.dumps(values,indent=2)+'\n',encoding='utf8')
    print(w,h,len(levels)*len(bases))


if __name__=='__main__':
    main(Path(sys.argv[1]))
