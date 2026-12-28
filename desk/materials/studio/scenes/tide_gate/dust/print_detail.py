"""Print matched crops from the linear plates. No new rays, no painted points."""
from pathlib import Path

import bpy
import cycles_device
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .measure import CACHE, ROOT, digest, dump, load


DST = CACHE/'resolution'
EXPOSURE = 2.0
PHONE = (468,165,648,255)
COMPARISON = (514,172,634,244)
INK = '#10181f'
TYPE = '#ece4d6'
GOLD = '#ecc38a'


def print_plate(scene,name,pixels):
    h,w,_ = pixels.shape
    image = bpy.data.images.new('Print '+name,width=w,height=h,alpha=True,float_buffer=True)
    data = np.ones((h,w,4),dtype=np.float32)
    data[:,:,:3] = pixels[::-1,:,:]
    image.pixels.foreach_set(data.ravel())
    image.update()
    dest = DST/(name+'-display.png')
    image.save_render(str(dest),scene=scene)
    bpy.data.images.remove(image)
    with Image.open(dest) as im:
        return im.convert('RGB')


def caption(page,xy,text,gold=False,size=14):
    font = ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if gold else 'segoeui.ttf'),size)
    ImageDraw.Draw(page).text(xy,text,fill=GOLD if gold else TYPE,font=font,anchor='lm')


def publish():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s)
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = EXPOSURE
    s.render.dither_intensity = 0
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode,s.render.image_settings.color_depth = 'RGB','8'
    source = load(ROOT/'meter.json')['frames']
    extra = load(ROOT/'transition.json')
    left,top,right,bottom = extra['box']
    def base(name):
        p = CACHE/'plates'/(name+'.npy')
        assert digest(p)==source[name]['linear']
        return np.load(p)[top:bottom,left:right]
    original = base('field')
    def detail(key,array,window,k=1):
        a,b,c,d = window
        y,x = (b-top)*k,(a-left)*k
        p = array[y:y+(d-b)*k,x:x+(c-a)*k]
        assert p.shape[:2]==((d-b)*k,(c-a)*k)
        if k==1:
            p = p.repeat(2,axis=0).repeat(2,axis=1)
        return print_plate(s,key,p)
    page = Image.new('RGB',(360,4*210+32),INK)
    for i,(tag,label) in enumerate([('field','Open     ·     seed 173'),('repeat','Open     ·     seed 881'),
                                    ('air','Open     ·     fine dust only'),('closed','Shut     ·     same lint')]):
        caption(page,(9,i*210+14),label,True)
        page.paste(detail(tag,base(tag),PHONE),(0,i*210+30))
    caption(page,(9,856),'Above the brake     /     2× detail     /     all +2 EV',False,13)
    page.save(ROOT/'phone.png')
    sheet = Image.new('RGB',(720,405),INK)
    caption(sheet,(10,18),'Fibre detail     /     seed 173     /     same 120 × 72 px footprint     /     all +2 EV',True,15)
    for i,(tag,label,k) in enumerate([('native','Original',1),('double-173','Twice the resolution',2),
                                     ('reduced','Linear 2 × 2 average',1),('native-oidn','Denoised original',1),
                                     ('tuft-173','Narrower size range',1),('fibre-173','Loose fibres',1)]):
        a = original if tag=='native' else np.load(DST/(tag+'.npy'))
        if tag in extra['frames']:
            assert digest(DST/(tag+'.npy'))==extra['frames'][tag]['linear']
        x,y = 240*(i%3),38+182*(i//3)
        sheet.paste(detail(tag,a,COMPARISON,k),(x,y))
        caption(sheet,(x+8,y+160),label)
    sheet.save(ROOT/'plates'/'detail.webp',lossless=True,method=5)
    dump(ROOT/'details.json',dict(phone=PHONE,comparison=COMPARISON,ev=EXPOSURE,
                                  script=digest(Path(__file__)),phoneImage=digest(ROOT/'phone.png'),
                                  comparisonImage=digest(ROOT/'plates'/'detail.webp')))


if __name__ == '__main__':
    publish()
