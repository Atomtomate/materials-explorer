"""Identify the lower fan using only geometry first, then sample the images.

Witnesses are chosen before reading any image. Each witness is the centre
of a largest axis-aligned square inside a class, with ties broken by distance
to that class's mean x and y. This avoids choosing a convenient bright or
dark pixel. All luminance readings are display values, independent of WebP.
"""
from pathlib import Path
import numpy as np
from . import archive, measure


def sets(v):
    return {'core':v['above']&v['hot']&~v['nominal'],
            'panel':~v['above']&~v['hot']&v['vault'],
            'both':v['hot']&v['vault'],
            'between':v['above']&~v['hot']&~v['nominal']&~v['sky']}


def witness(x,y,valid):
    a=x[valid]
    b=y[valid]
    # Area erosion by one pixel retains the centres of unbroken 3 × 3 squares.
    pad=1
    i,j=a.min()-pad,b.min()-pad
    region=np.zeros((b.max()-j+2,a.max()-i+2),dtype=bool)
    region[b-j,a-i]=True
    radius=0
    while True:
        inner=np.ones_like(region)
        for v in (-1,0,1):
            for u in (-1,0,1):
                inner&=np.roll(region,(v,u),axis=(0,1))
        if not inner.any():
            break
        radius+=1
        region=inner
    ii,jj=np.where(region)
    u=jj+i
    v=ii+j
    k=np.argmin((u-a.mean())**2+(v-b.mean())**2)
    assert radius>=2
    return [int(u[k]),int(v[k]),radius]


def locations():
    with np.load(measure.SCRATCH/'vault-fan.npz') as v:
        assert v['mesh']==archive.read_saved()['frames']['almanac-0615-off-pair']['mesh']
        return {key:witness(v['x'],v['y'],mask) for key,mask in sets(v).items()}


def sample(im,xy):
    x,y,r=xy
    assert im.size==(1080,936)
    # A common five-pixel patch stays inside the selected footprint.
    points=np.array(im)[y-2:y+3,x-2:x+3].astype(float)
    return dict(rgb=np.median(points,axis=(0,1)).round(1).tolist(),
                luma=round(float(np.median(points@measure.LUMA)),2))


def report(im,spots):
    with np.load(measure.SCRATCH/'vault-fan.npz') as v:
        values=np.asarray(im,dtype=float)[v['y'],v['x']]@measure.LUMA
        result={}
        for key,p in sets(v).items():
            result[key]=dict(samples=int(p.sum()),mean=round(float(values[p].mean()),2),
                             above188=int(np.sum(values[p]>188)),
                             location=spots[key],**sample(im,spots[key]))
        return result


if __name__=='__main__':
    spots=locations()
    print('Witness centre x, y and half-width, zero-based pixels',spots)
    for name in ('almanac','no-vault','held'):
        path=archive.path_for(name,'0615-off','fan')
        if path.with_suffix('.json').exists():
            frame,q=measure.registered(path)
            print(name,report(frame,spots))
