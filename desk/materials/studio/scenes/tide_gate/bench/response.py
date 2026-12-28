"""Sample the actual Blender view transform for the offline lighting desk.

Each row holds green, with red varying fastest and blue indexing tiles. Blender
images start at the lower left. Reverse green before export to get the natural
top-down array order. The cube covers either 16 stops (127.998) or 24 stops
(32767.998) in a log2(1 + 512 * radiance) domain.
"""
from pathlib import Path
from argparse import ArgumentParser
import hashlib
import json
import bpy
import numpy as np


def main(dest,stops=16):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look,s.view_settings.exposure = 'AgX - Medium High Contrast',0
    s.render.dither_intensity = 0.
    fmt = s.render.image_settings
    fmt.file_format,fmt.color_mode,fmt.color_depth = 'PNG','RGB','8'
    assert stops in (16,24)
    side = 4*stops+1
    v = np.expm1(np.linspace(0,np.log(2)*stops,side))/512
    a = np.ones((side,side,side,4),dtype='float32')
    a[:,:,:,0] = v[None,None,:]
    a[:,:,:,1] = v[::-1,None,None]
    a[:,:,:,2] = v[None,:,None]
    im = bpy.data.images.new('AgX response samples',side*side,side,float_buffer=True,alpha=False)
    im.colorspace_settings.name = 'Linear Rec.709'
    im.pixels.foreach_set(a.ravel())
    im.update()
    dest.mkdir(exist_ok=True,parents=True)
    file = dest/'AgX.png'
    im.save_render(str(file),scene=s)
    values = dict(size=side,curve=s.view_settings.view_transform,look=s.view_settings.look,
                  stops=stops,base=512,version=bpy.app.version_string,
                  sha256=hashlib.sha256(file.read_bytes()).hexdigest())
    (dest/'AgX.json').write_text(json.dumps(values,indent=2)+'\n',encoding='utf-8')
    print(values)


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--stops',default=16,choices=(16,24),type=int)
    args = p.parse_args()
    main(args.dest,args.stops)
