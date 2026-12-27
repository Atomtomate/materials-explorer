"""Report image-side consequences at the registered camera. No Blender required."""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
SCRATCH = HERE.parents[2]/'.work/study-star_glass'
SIZE = (896,640)
NATIVE = (1584,1152)
PHONE = 390


def region(image,x,y,w,h,scale=1):
    return image[round(y*scale):round((y+h)*scale),round(x*scale):round((x+w)*scale)]


def luma(plate, width=None):
    if width:
        plate = plate.resize((width,round(plate.height*width/plate.width)),Image.Resampling.LANCZOS)
    return np.asarray(plate,dtype=float)@[.2126,.7152,.0722]


def field(luma,offset=(0,0),scale=1):
    """Three small open areas, all away from the adjacent numbers and indices."""
    # The 896×640 crop starts at (362,18) in the registered 1584×1152 image.
    # Sample the glaze at 42.5°, between the numeral and the diamond.
    # Each box is 34 by 13 native pixels, parallel to the dial using columns.
    def pad(x,y):
        a,b = offset
        half = round(17*scale)
        depth = round(6*scale)
        tx,ty = (a+x)*scale,(b+y)*scale
        return np.array([luma[round(ty-.36*j)+k, round(tx)+j]
                         for j in range(-half,half+1) for k in range(-depth,depth+1)])
    return np.array([np.median(pad(x,y)) for x,y in [(569,171),(612,284),(653,392)]])


def report():
    print('Display luma 0–255. Shoulder, field, tick land. Std dev in unmarked blue.')
    for stage in ['fired','rough','fired-strip','fired-raw','rolled','glaze','pins','final']:
        name = 'finish-'+stage
        path = HERE/'plates'/(name+'.webp')
        with Image.open(path) as plate:
            assert plate.size==SIZE
            values = luma(plate)
        bare = region(values,516,269,133,64)
        a,b,c = field(values)
        print(stage,np.round([a,b,c],1),round(bare.std(),2))
        if stage in ('fired','rough','fired-raw'):
            assert abs(a-b)<3
        if stage in ('rolled','glaze','final'):
            assert a-b>12
        source = SCRATCH/(name+'.png')
        if source.exists():
            with Image.open(source) as raw:
                assert raw.size==(SIZE[0]+64,SIZE[1]+64)
                original = luma(raw)[32:-32,32:-32]
            roi = region(original,516,269,133,64)
            print('  before compression',np.round(field(original),1),round(roi.std(),2),
                  'patch mean absolute encoding error',round(abs(roi-bare).mean(),2))
    print('Full 18× gates at native width and phone width.')
    for path in [HERE.parents[1]/'inventory/proofs/glass-scale-early.webp',
                 HERE/'plates/fired-register18.webp', HERE/'plates/glaze-register18.webp',
                 HERE/'plates/register18.webp']:
        if not path.exists() and path.name=='glass-scale-early.webp':
            continue
        with Image.open(path) as plate:
            assert plate.size==NATIVE
            for width in (1584, PHONE):
                values = luma(plate,width)
                p = field(values,(362,18),width/NATIVE[0])
                print(path.stem,width,np.round(p,1))
                if path.stem=='register18':
                    assert p[0]-p[1]>15
                elif path.stem=='fired-register18':
                    assert abs(p[0]-p[1])<3
            # At 18× the lower highlight passes between the fifth and tenth
            # divisions, well away from every tick and every inked figure.
            a,b = [np.median(region(values,x,y,18,4,PHONE/1584)) for x,y in [(1000,733),(1012,766)]]
            print('  lower rule at phone width, upper and lower patches',round(a,2),round(b,2))


if __name__=='__main__':
    report()
