"""Print anonymous, motionless previews from linear Combined. Read the key separately."""
from pathlib import Path
import secrets

import bpy
import cycles_device
from PIL import Image

from .fit_compare import arms
from .fit_meter import OUT, ROOT, blocks, digest, dump, load
from .print_detail import print_plate

KEY = ROOT/'fit_key.json'
DEST = ROOT/'blind'


def print_views():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s)
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look,s.view_settings.exposure = 'AgX - Medium High Contrast',1.75
    s.render.dither_intensity = 0
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode,s.render.image_settings.color_depth = 'RGB','8'
    source = arms(load(ROOT/'fit_open.json')['baseline']=='crop')
    if not KEY.exists():
        mapping = {}
        for pair in ('AB','CD'):
            order = ('original','graded')
            if secrets.randbelow(2):
                order = order[::-1]
            mapping.update(dict(zip(pair,order)))
        dump(KEY,mapping)
    mapping = load(KEY)
    manifest = dict(camera='hatch',crop=[520,232,1320,640],gate=[1440,810],
                    look=s.view_settings.look,ev=1.75,dither=0,display='Raw Combined, linear RGB area average before AgX',
                    recipe=digest(Path(__file__)),files={})
    # Fixed output order, no embedded arm names, no composited highlights or labels over images.
    for i,ident in enumerate('ABCD'):
        pixels = source[mapping[ident]][i//2][168:576,24:824]
        for gate,w,h in ((1440,800,408),(720,400,204),(360,200,102)):
            assert pixels.shape==(h,w,3)
            name = ident+'-'+str(gate)
            printed = print_plate(s,'blind-'+name,pixels)
            f = DEST/(name+'.webp')
            printed.save(f,lossless=True,method=5)
            with Image.open(f) as check:
                assert check.convert('RGB').tobytes()==printed.tobytes()
            manifest['files'][f.name] = digest(f)
            pixels = blocks(pixels)
    dump(DEST/'prints.json',manifest)


if __name__=='__main__':
    print_views()
