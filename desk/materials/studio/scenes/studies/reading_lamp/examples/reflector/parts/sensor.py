"""Read the actual EXR passes saved by a tagged native exposure.

Use the stock AgX evaluation with no second bloom. The Glow socket
already contains the room glow. This command makes no camera render.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from PIL import Image
import numpy as np
from scenes.edition.qa.passes import preview
from scenes.studies.reading_lamp import render

BASE=render.SCRATCH/'reflector'
LUMA=np.array([.2126,.7152,.0722])
# An unbroken portion of the metal above the cobalt. Coordinates start
# in the 6x gate. Read the corresponding fixed field on the 18x gate.
READINGS={'left':(610,638,85,58),'middle':(695,656,92,60),
          'right':(794,682,114,64),'window':(695,700,160,40)}


def hpf(picture):
    a=picture[1:-1,1:-1]
    b=(picture[:-2,1:-1]+picture[2:,1:-1]+picture[1:-1,:-2]+picture[1:-1,2:])*.25
    return float(np.mean(abs(a-b)))


def samples(value):
    return [round(float(x),4) for x in value]


def read(name,detail=False):
    if not re.fullmatch('[a-z0-9-]+-(part|flare)-[a-z]+',name):
        raise ValueError(name)
    info=json.loads((BASE/'plates'/(name+'.json')).read_text())
    assert info['engine']=='CYCLES' and info['denoise'] and info['ev']==1
    assert (info['view'],info['look'])==('AgX','AgX - Medium High Contrast')
    frame=BASE/'plates'/(name+'.png')
    assert sha256(frame.read_bytes()).hexdigest()==info['pngSHA256']
    output=BASE/'signal'/name
    output.mkdir(exist_ok=True,parents=True)
    l,t,r,b=info['registration']['paddingLTRB']
    factor=info['factor']
    w,h=info['width'],info['height']
    fine=info['rect']==[1433,351,80,60] and factor==18
    assert fine or info['rect']==[1336,266,268,190] and factor==6
    origin=np.array([582,510]) if fine else np.zeros(2,dtype=int)
    frames={}
    for label in ('Noisy','Clean','Glow'):
        src=BASE/'linear'/name/(label+'.exr')
        assert sha256(src.read_bytes()).hexdigest()==info['floatSHA256'][label]
        file=output/(label+'.buffer.png')
        assert preview(src,file,glow=False)==(w+l+r,h+t+b)
        with Image.open(file) as opened:
            crop=opened.convert('RGB').crop((l,t,w+l,h+t))
            pixels=np.asarray(crop,dtype=np.float32)
            if detail:
                crop.save(output/(label+'.png'))
        file.unlink()
        frames[label]=pixels@LUMA
    with Image.open(frame) as final:
        delivered=np.asarray(final.convert('RGB'),dtype=np.float32)@LUMA
    delta=np.abs(delivered-frames['Glow'])
    print(name,w,h,'glow to delivered MAE / maximum',samples([delta.mean(),delta.max()]))
    assert delta.mean()<1
    print('Region, noisy / filtered / glow local difference, absolute filter & glow change, Y prime')
    for key,(x,y,dx,dy) in READINGS.items():
        a,b=(np.array([x,y])-origin)*(factor//6)
        dx*=factor//6
        dy*=factor//6
        assert a>=0 and b>=0 and a+dx<=w and b+dy<=h
        noisy,clean,glow=(p[b:b+dy,a:a+dx] for p in frames.values())
        print(key,samples([hpf(noisy),hpf(clean),hpf(glow),np.mean(abs(noisy-clean)),np.mean(abs(clean-glow))]))


if __name__=='__main__':
    arg=ArgumentParser(description=__doc__)
    arg.add_argument('--images',action='store_true',help='Keep view-transformed PNGs in scratch')
    arg.add_argument('plates',nargs='+')
    options=arg.parse_args()
    for item in options.plates:
        read(item,options.images)
