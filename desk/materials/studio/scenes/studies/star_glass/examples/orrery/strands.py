"""Front view grouped lights. Sample straight chords, without searching for metal.

Measure only the middle third of a connection between the projected lights.
A formed strip can deviate from this line with depth. A bright reflection
can cross it without the metal being present. This is a grouping check.
It is independent of the actual ridges that hands.py follows.
"""
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from PIL import Image
from . import almanac, archive, hands, measure, rays


def series(record):
    if record['interior']=='almanac':
        stations={k:rays.lifted(x,y,h) for k,(x,y,h,r) in almanac.POSITIONS.items()}
        for edge in almanac.EDGES:
            yield 'gap' if edge in almanac.BREAKS else 'bridge',edge,[stations[q] for q in edge]
    else:
        stations=hands.positions()
        for edge in hands.EDGES:
            yield record['interior'],edge,[stations[q][0] for q in edge]


def chords(image,record,width=None,detail=False):
    assert record['angle']==0 and record['view'] in ('desk','pair','room')
    assert record['interior'] in ('eclipse','chart','almanac')
    size=(width,round(width*image.height/image.width)) if width else image.size
    ratio=np.array(size)/np.array(image.size)
    y=np.asarray(image.resize(size,Image.Resampling.LANCZOS),dtype=float)@measure.LUMA
    summaries={}
    for group,edge,(p,q) in series(record):
        a,b=[hands.project(v,record) for v in (p,q)]
        d=b-a
        across=np.array([-d[1],d[0]])/np.linalg.norm(d)
        # 2.4 original room pixels on both sides, about 1.65 mm at the plate.
        mid=np.linspace(a,b,49)[16:33]
        probes=[hands.samples(y,(mid+o*across*record['factor'])*ratio) for o in (0,-2.4,2.4)]
        centre,lo,hi=probes
        contrast=centre-.5*(lo+hi)
        row=(np.median(contrast),sum(contrast>15),sum(centre>140))
        summaries.setdefault(group,[]).append(row)
        if detail:
            print(group,edge,np.round(row,1).tolist())
    for name,rows in summaries.items():
        stats=np.asarray(rows)
        print(record['view'],width or 'native',name,len(stats),'paths',np.round(np.median(stats[:,0]),2),
              'levels. Over 15 contrast',int(stats[:,1].sum()),'of',len(stats)*17,
              'over 140 absolute',int(stats[:,2].sum()))
    assert sum(map(len,summaries.values()))==12
    return summaries


def main():
    parser=ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--raw',nargs='+',type=Path)
    source.add_argument('--saved',choices=('desk','pair','room'))
    parser.add_argument('--detail',action='store_true')
    args=parser.parse_args()
    pairs=[]
    if args.saved:
        records=archive.read_saved()['frames']
        for k in ('eclipse','chart','almanac'):
            row=records.get(k+'-0615-off-'+args.saved)
            if row:
                pairs.append((measure.image_data(archive.HERE/row['file']),row))
    else:
        pairs=[measure.registered(p) for p in args.raw]
        for _,info in pairs[1:]:
            measure.compare(pairs[0][1],info)
    for image,record in pairs:
        chords(image,record,None,args.detail)
        if record['view']!='pair':
            chords(image,record,390,args.detail)


if __name__=='__main__':
    main()
