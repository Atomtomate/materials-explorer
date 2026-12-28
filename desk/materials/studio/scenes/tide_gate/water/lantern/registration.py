"""Second, wave-aware reading of the held inlet. Uses geometry to choose samples."""
import argparse
from pathlib import Path
import numpy as np
from survey import HERE,SCRATCH,read,dump,luminance
from meter import load,original,BORDER,same,views
from sight import same_mesh,WAVES
from paths import Surface,filter_nodes,unit
from support import angle,ledges


def solve(src,waves,sub=4):
    identity=same_mesh(src,waves)
    surface=Surface(waves)
    ref,a=load(src,'night-dark')
    # Every sample-zero hit on the actual wave mesh inside this rectangle.
    # Require consistent averaged normal to reject mixed deck and staff pixels.
    x0,y0,x1,y1=BORDER
    y,x=np.mgrid[420:y1,600:x1]
    sel=(y-y0,x-x0)
    p=a['Position'][sel]
    z=surface.mesh(p[...,0],p[...,1])[0]
    good=(np.abs(p[...,2]-z)<.00025)&(a['Normal'][sel][...,2]>.93)
    x,y=x[good],y[good]
    nTarget=a['Normal'][y-y0,x-x0]
    hist=np.zeros((len(y),9),dtype=np.int16)
    nSum=np.zeros_like(nTarget)
    for dx in filter_nodes(sub):
        for dy in filter_nodes(sub):
            p,n,r,w,d,g=surface.sample(x+.5+dx,y+.5+dy)
            who=ledges(surface,p,d,n)
            hist[np.arange(len(y)),who]+=1
            nSum+=n
    err=angle(nTarget,nSum)
    assert np.isfinite(err).all()
    # Retain deeply interior pixels where 3/4 of the modelled sub-rays agree.
    pure=np.max(hist,axis=1)>=.75*sub**2
    labels=hist.argmax(1)
    labels[~pure]=0
    assert np.all(np.bincount(labels,minlength=9)[1:]>100)
    output=src/'registration.npz'
    np.savez_compressed(output,x=x,y=y,hist=hist,labels=labels,sub=sub)
    return dict(boundary=identity,box=[600,420,1024,576],samplePixels=len(y),sub=sub,
          normalErrorDeg=dict(zip(('median','p90','p95','p99'),np.percentile(err,[50,90,95,99]))),
          pureRolePixels=np.bincount(labels,minlength=9)[1:],uncertain=int((~pure).sum()),
          order=['tread'+str(k) for k in range(1,5)]+['front'+str(k) for k in range(1,5)],
          weights=(hist[:,1:]/sub**2).sum(0))


def sections(Y,x,labels):
    # Non-overlapping 18-column bins, aligned with the previous fixed strips.
    # Count only bins that cover all eight roles with at least six pixels each.
    # Use medians so that an intermittent glint cannot dominate a whole course.
    ranges=[]
    rows=[]
    populations=[]
    for left in range(614,1011,18):
        w=(x>=left)&(x<left+18)&(labels>0)
        pop=np.bincount(labels[w],minlength=9)[1:]
        if pop.min()<6:
            continue
        row=np.array([np.median(Y[w&(labels==j)]) for j in range(1,9)])
        ranges.append(left)
        rows.append(row)
        populations.append(pop)
    levels=np.asarray(rows).T
    t,f=levels[:4],levels[4:]
    selfGap=t-f
    bothGaps=np.vstack((selfGap,t[1:]-f[:-1]))
    floor=t.min(0)
    worst=bothGaps.min(0)
    accepted=(worst>12.)&(floor>55.)
    return dict(left=ranges,count=len(rows),medianY=levels,area=populations,
            levelsWithOwnGap12=(selfGap>12).sum(1),worst=worst,floor=floor,
            sevenAbove12=(worst>12.).sum(),passed=accepted.sum(),
            above55=(floor>55.).sum(),passedLeft=np.asarray(ranges)[accepted],
            medianFloor=np.median(floor),medianWorst=np.median(worst))


def evaluate(src,mood,dark=None,lit=None,variant=None):
    reg=np.load(src/'registration.npz')
    labels=reg['labels']
    x,y=reg['x'],reg['y']
    sel=(y-BORDER[1],x-BORDER[0])
    A,a=load(src,dark or mood+'-dark')
    B,b=load(variant or src,lit or mood+'-lit')
    same(A,B,variant is not None)
    r,o=original(src,mood)
    # A mismatch at the waterline in a different mood invalidates the reuse.
    ref,k=load(src,'night-dark')
    assert ref['held']['boundary']==A['held']['boundary']
    shift=np.linalg.norm(a['Position'][sel]-k['Position'][sel],axis=1)
    missing=(shift>.0005)&(labels>0)
    reject=missing.sum()
    labels[missing]=0
    V=(labels>0)
    assert np.percentile(shift[V],95)<.0005
    def capture(data):
        rgb=data['display'][sel]
        values=luminance(rgb)
        out=dict(sections=sections(values,x,labels),flightRGB=rgb[V].mean(0),
                 flightMedianY=np.median(values[V]),flightCodesP95=np.percentile(values[V],95))
        for key in ('display','raw','Buoys'):
            if key not in data:
                continue
            d=data[key][sel]
            Y=luminance(d)
            out[key]=dict(meanY=[Y[labels==j].mean() for j in range(1,9)],
                   medianY=[np.median(Y[labels==j]) for j in range(1,9)],
                   meanRGB=[d[labels==j].mean(0) for j in range(1,9)])
        return out
    out=dict(droppedPixels=reject,count=V.sum(),original=capture(o),dark=capture(a),lit=capture(b))
    for k in ('dark','lit'):
        q=out[k]['sections']
        print(mood,k,'off-centre and central',q['passed'],'/',q['count'],
              '7 gaps',q['sevenAbove12'],'min. code',round(q['medianFloor'],2),
              'separation',round(q['medianWorst'],2),'medians',np.round(out[k]['display']['medianY'],1))
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=SCRATCH,type=Path)
    p.add_argument('--waves',default=WAVES,type=Path)
    p.add_argument('--sub',type=int,default=4)
    p.add_argument('--solve',action='store_true')
    p.add_argument('--mood',choices=['night','dawn'])
    p.add_argument('--dark')
    p.add_argument('--lit')
    args=p.parse_args()
    if args.solve:
        r=solve(args.root,args.waves,args.sub)
        dump(args.root/'registration.json',r)
        print(r)
    if args.mood:
        name=args.lit or args.mood+'-lit'
        r=evaluate(args.root,args.mood,args.dark,args.lit)
        dump(args.root/(name+'-sections.json'),r)
