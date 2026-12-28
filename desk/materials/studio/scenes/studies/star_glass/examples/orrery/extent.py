"""Check apparent lamp size at several thresholds without changing exposure.

The bright diameter is the diameter of a disc with the same area as the
selected pixels. These are display-referred sizes, not diameters of the
11.90 mm glass parts. A subpixel sample at the desk or phone is not a
photometer reading or evidence of recognition on its own.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from . import archive,measure,rays

LEVELS=(128,164,188,216)


def diameters(im,q,width=None):
    if width:
        im=im.resize((width,round(width*im.height/im.width)),Image.Resampling.LANCZOS)
    y=np.asarray(im,dtype=float)@measure.LUMA
    scale=np.array(im.size)/[q['width'],q['height']]
    result={}
    for name in ('ice','amber'):
        original=rays.pixel(name,q['angle'],q['rect'],q['factor'])
        px=original*scale
        density=q['factor']*1664./1672.*1750./np.linalg.norm(rays.TARGETS[name]-rays.camera(q['angle'])[0])
        xx,yy=px
        sy,sx=np.ogrid[:im.height,:im.width]
        d=np.hypot((sx+.5-xx)/scale[0],(sy+.5-yy)/scale[1])
        daylight=y[d<=6.*density]
        areas=[sum(daylight>=k) for k in LEVELS]
        diam=np.round(2.*np.sqrt(np.asarray(areas)/np.pi),2)
        result[name]=diam
    if not width:
        basic=measure.spots(im,q)
        assert all(abs(result[k][1]-basic[k]['diameterPx'])<.001 for k in result)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--raw',nargs='+',type=Path)
    source.add_argument('--saved',choices=('desk','pair','room'))
    parser.add_argument('--frame',choices=('0615-off','0000-on'),default='0615-off')
    args=parser.parse_args()
    pairs=[]
    if args.saved:
        records=archive.read_saved()['frames']
        for k in ('held','vault','rete','orbit','spark','flute','eclipse','chart','almanac'):
            row=records.get('-'.join([k,args.frame,args.saved]))
            if row:
                pairs.append((measure.image_data(archive.HERE/row['file']),row))
    else:
        pairs=[measure.registered(p) for p in args.raw]
        for _,info in pairs[1:]:
            measure.compare(pairs[0][1],info)
    print('Diameters in px at',*LEVELS)
    for image,q in pairs:
        for w in ([None] if q['view']=='pair' else [None,390]):
            values=diameters(image,q,w)
            a,b=values['ice'],values['amber']
            print(q['interior'],q['view'],w or 'native','ice',a,'warm',b,
                  'warm larger at',int((b>a).sum()),'of',len(LEVELS))


if __name__=='__main__':
    main()
