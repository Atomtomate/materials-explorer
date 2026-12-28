"""Print the identical linear pixels through AgX without OIDN. No new exposure."""
from pathlib import Path
import json
import sys
import bpy
import cycles_device
import numpy as np


def main(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    device = cycles_device.configure(s)
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    fmt = s.render.image_settings
    fmt.file_format,fmt.color_mode,fmt.color_depth = 'PNG','RGB','16'
    for f in sorted((folder/'linear').glob('*.rgba')):
        rec = json.loads((folder/(f.stem+'.json')).read_text(encoding='utf-8'))
        assert device == rec['device']
        x,y,r,b = rec['rect']
        s.view_settings.exposure = rec['exposure']
        im = bpy.data.images.new('T1 · Linear',r-x,b-y,alpha=True,float_buffer=True)
        im.pixels.foreach_set(np.fromfile(f,dtype='<f4'))
        im.update()
        im.save_render(str(f.with_suffix('.png')),scene=s)
        print(f.stem,im.colorspace_settings.name)
        bpy.data.images.remove(im)


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
