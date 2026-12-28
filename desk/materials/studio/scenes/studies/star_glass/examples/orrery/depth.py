"""What depth would the observed points alone imply, through the real glass?

The ray solver uses the two reported subpixel light centres, the registered
eyes and the two smooth refracting surfaces. Geometry locates the search
windows, but no target or assumed depth is used in the intersection itself.
The model is not valid on the cut shoulder.
"""
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from . import measure, rays, returns

NAMES=('ice','amber','high','marker','lifted','crossing')
VIEWS=('left','right')
RECT=(258,124,286,263)


def direction(px,gate):
    """Trace one ray from the eye, in through the two optical interfaces."""
    x,y=px
    # beam() returns its position relative to A, at integer pixel centres.
    # Convert the subpixel location and put the world origin back.
    position,d,_=returns.beam(0,gate,np.asarray(x-.5),np.asarray(y-.5))
    p=position+rays.A
    if np.dot(p-rays.O,rays.Z)<102*np.cos(np.deg2rad(42)):
        raise ValueError('This route touches the cut shoulder')
    return p,d


def solve(pixels,gates):
    ((a,d),(b,f))=(direction(p,g) for p,g in zip(pixels,gates))
    params,_,rank,_=np.linalg.lstsq(np.stack([d,-f],axis=1),b-a,rcond=None)
    if rank<2 or min(params)<=0:
        raise ValueError('The two rays do not meet inside the instrument')
    lo=a+params[0]*d
    hi=b+params[1]*f
    q=.5*(lo+hi)
    if np.linalg.norm(q-rays.O)>=102.:
        raise ValueError('Estimate is outside the cavity')
    depth=rays.sight(q,0)[1]['airMm']
    return q,depth,np.linalg.norm(hi-lo)


def sensitivity(pixels,gates):
    """Largest depth change for any one centroid moved one pixel axially."""
    _,depth,_=solve(pixels,gates)
    shifts=np.eye(4).reshape(4,2,2)
    return max(abs(solve(pixels+s*shift,gates)[1]-depth)
               for s in (-1,1) for shift in shifts)


def estimate(row,gates):
    pixels=np.array([row[k]['px'] for k in VIEWS])
    _,depth,skew=solve(pixels,gates)
    return dict(fittedMm=round(float(depth),3),skewMm=round(float(skew),3),
                sensitivityMm=round(float(sensitivity(pixels,gates)),3))


def validate():
    gates=[dict(angle=a,factor=3,rect=RECT) for a in (-8,8)]
    worst=0.
    for name in NAMES:
        px=np.array([rays.pixel(name,a,RECT,3) for a in (-8,8)])
        p,depth,skew=solve(px,gates)
        error=np.linalg.norm(p-rays.TARGETS[name])
        diff=abs(depth-rays.predicted(name)['airMm'])
        worst=max(worst,error,diff,skew)
        assert np.isfinite(worst) and worst<1.e-6
        print(name,'model depth',round(float(depth),3),
              'mm, one-pixel sensitivity',round(float(sensitivity(px,gates)),3),'mm')
    print('Maximum synthetic error',format(worst,'.4g'),'mm')


def describe(motions,gates):
    for name in NAMES:
        if name not in motions:
            continue
        row=motions[name]
        result=estimate(row,gates)
        print(name,'model',row['wallMm'],'from light',result['fittedMm'],
              'ray separation',result['skewMm'],'response to 1 px',result['sensitivityMm'],'mm')


def main():
    parser=ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group()
    source.add_argument('--saved',action='store_true',help='Use saved native centroids in proofs.js')
    source.add_argument('--raw',nargs=2,type=Path,metavar=('LEFT','RIGHT'))
    args=parser.parse_args()
    validate()
    if args.raw:
        describe(measure.motion(*args.raw),[measure.registered(p)[1] for p in args.raw])
    elif args.saved:
        from .archive import read_saved
        data=read_saved()
        for series,rows in data['tracking'].items():
            print(series)
            describe(rows,[data['frames'][series+'-'+s] for s in VIEWS])


if __name__=='__main__':
    main()
