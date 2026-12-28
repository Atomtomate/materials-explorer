"""Does increasing the angular sampling change the apparent lower lobe?

The 18x still is a registered subset of the 6x gate at three times the
linear sample density. Average 3x3 displayed values, then compare the same
field. This does not pretend to be an increase in samples per Cycles pixel.
No render, write or image manipulation outside the arithmetic below.
"""
from argparse import ArgumentParser

import numpy as np

from . import archive, diagnostics, measure, returns, rays


def pair(name,raw):
    if raw:
        lo,q=measure.registered(archive.path_for(name,'0615-off','pair'))
        hi,r=measure.registered(archive.path_for(name,'0615-off','fan'))
        diagnostics.same(q,r,(*measure.FIXED,'fixed','parts','rig'))
        assert r['pairSHA256']==q['rgbSHA256']
    else:
        q=archive.read_saved()['frames'][name+'-0615-off-pair']
        r=diagnostics.read()[name+'-0615-off-fan']
        lo=measure.image_data(archive.HERE/q['file'])
        hi=measure.image_data(archive.HERE/r['file'])
        assert q['mesh']==r['mesh'] and r['reference']==q['rgbSHA256']
    diagnostics.same(q,r,('frame','matrix','angle','samples','rig','defaults','interior'))
    assert q['factor']==6 and r['factor']==18 and q['samples']==28
    assert q['rect']==[288,147,226,205] and r['rect']==[322,233,60,52]
    assert lo.size==(1356,1230) and hi.size==(1080,936)
    x0,y0=(np.array(r['rect'][:2])-q['rect'][:2])*6
    w,h=np.array(hi.size)//3
    a=np.asarray(lo,dtype=float)[y0:y0+h,x0:x0+w]@measure.LUMA
    b=(np.asarray(hi,dtype=float)@measure.LUMA).reshape(h,3,w,3)
    y,x=np.mgrid[y0:y0+h,x0:x0+w]
    _,_,distance=returns.beam(0,q,x,y)
    assert a.shape==(312,360)
    # Every central pixel in the 3x3 gate should represent exactly the
    # original pixel's central direction in the geometric model.
    _,_,d=returns.beam(0,r,(x-x0)*3+1,(y-y0)*3+1)
    np.testing.assert_allclose(d,distance,atol=1.e-9,rtol=0.)
    cy=rays.pixel('ice',q['angle'],q['rect'],q['factor'])[1]
    return a,b.mean(axis=(1,3)),b[:,1,:,1],distance,y+.5<cy


def counts(one,other,mask,threshold):
    a=mask&(one>threshold)
    b=mask&(other>threshold)
    assert (a|b).any()
    return int(a.sum()),int(b.sum()),round(float((a&b).sum()/(a|b).sum()),4)


def compare(name,raw,zone):
    a,b,c,d,top=pair(name,raw)
    bead=d<5.95
    assert bead.sum()==9088
    print(name,'native' if raw else 'saved','pixels in bead',bead.sum())
    for method,high in (('3x3 mean',b),('centre',c)):
        e=np.abs(a-high)[bead]
        print(method,'absolute change, mean, median and p95',
              *np.round([e.mean(),np.median(e),np.percentile(e,95)],3))
        score=counts(a,high,bead,188)
        print('Threshold 188 areas and intersection / union',score)
        # Regression bands for these existing registered plates, chosen
        # after inspection. They are not a generic visual quality metric.
        assert score[-1]>.93 and e.mean()<6.0
    for k in (128,164,188,216):
        print('Threshold',k,'upper',counts(a,b,bead&top,k),'lower',counts(a,b,bead&~top,k))
    if zone:
        with np.load(measure.SCRATCH/'vault-pair.npz') as v:
            assert v['mesh']==archive.read_saved()['frames']['almanac-0615-off-pair']['mesh']
            p=v['y']-516,v['x']-204
            assert np.all(bead[p])
            for side,s in (('upper',v['above']),('lower',~v['above']),
                           ('panel away from core',v['vault']&~v['hot'])):
                print('Reference annulus',side,s.sum(),counts(a[p],b[p],s,188),
                      'mean values',*np.round([im[p][s].mean() for im in (a,b)],2))


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('--raw',action='store_true',help='Use native scratch exposures')
    args.add_argument('--regions',action='store_true',help='Read scratch geometric masks made by panel --trace')
    cfg=args.parse_args()
    for trial in ('held','almanac'):
        compare(trial,cfg.raw,cfg.regions and trial=='almanac')
