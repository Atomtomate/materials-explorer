"""Cross-check the directional search with Cycles position, normal and glossy passes."""
import numpy as np
from pathlib import Path
import argparse
from paths import (EYE,F,Surface,SCRATCH,HERE,strip_mask,filter_nodes,unit,dot,vec,
                   read,dump,escape,strips,project)
from screen import split,blocked,hull
from measure import plate,masked,luminance,exr,digest

DEPTH=(.14,.35,.61,.93)
LOW=(.35,.61,.93,1.30)


def angle(n,m):
    return np.degrees(np.arccos(np.clip(dot(unit(n),unit(m)),-1.,1.)))


def calibration(surface,record,data,src):
    target=masked(data['normal'],record['clip']).reshape(-1,3)
    position=masked(data['position'],record['clip']).reshape(-1,3)
    u,v=strip_mask()
    p=surface.sample(u.ravel()+.5,v.ravel()+.5)[0]
    assert np.abs(position[:,2]).max()<.056
    norms={}
    for mode in ('mesh','quiet','gradient'):
        rows=strips(surface,6,mode).reshape(36,-1,15)
        approx=rows[:,:,7:10].mean(0)
        err=angle(approx,target)
        norms[mode]=dict(degrees=np.percentile(err,[50,90,95,99]),correlation=[
             np.corrcoef(approx[:,i],target[:,i])[0,1] for i in range(3)])
    # The first camera sample gives position. Averages over the pixel give
    # normals. The resulting ray is a coarse independent estimate only.
    d=unit(position-EYE)
    N=unit(target)
    R=d-2.*dot(d,N)[:,None]*N
    W=luminance(masked(data['gloss'],record['clip'])).reshape(-1)
    right,up=escape(position,R)
    shape=hull(150.,48.,.405)
    y,X=record['clip'][1],record['clip'][2]
    control=exr(src/'model-9'/'day.exr')[y:record['clip'][3],record['clip'][0]:X]
    linear=np.abs(control-data['raw'])
    return dict(anglePercentiles=[50,90,95,99],normal=norms,
        positionError_m=np.percentile(np.linalg.norm(p-position,axis=1),[50,90,95,99]),
        inputFiles=record['files'],model9Day=read(src/'model-9'/'day.json')['files']['day.exr'],
        openVsOriginal=dict(maxAbsoluteRGB=linear.max(),meanAbsoluteRGB=linear.mean(),
                            meanStrips=masked(linear,record['clip']).mean()),
        measuredNormalProxy=dict(nearSideWeight=W[right<=40.].sum()/W.sum(),
               infiniteSideWeight=W[np.isfinite(right)].sum()/W.sum(),
               highWeight=W[up<=150.].sum()/W.sum(),bodyWeight=W[blocked(position,R,shape)].sum()/W.sum()))


def ledges(surface,p,d,n):
    """First tread or front face. A membership test only, without vegetation and bevels."""
    c=-dot(n,d)
    eta=1./1.333
    ct=np.sqrt(1.-eta*eta*(1.-c*c))
    t=eta*d+(eta*c-ct)[...,None]*n
    a,b=t[...,0]/-t[...,2],t[...,1]/-t[...,2]
    x,y,z=p[...,0],p[...,1],p[...,2]
    result=np.zeros_like(z,dtype=np.int16)
    geo=surface.stamp['water']
    skew=geo['skew']
    rate=b-skew*a
    for j,(q,depth) in enumerate(geo['stairs']):
        l,r=geo['ends'][j]
        xx=x+a*(depth+z)
        v=y+b*(depth+z)-skew*(xx-.9)-q
        visible=(result==0)&(c>0)
        inside=(v>=.003)&(v<geo['back'][j]-q)&(xx>=l)&(xx<r)
        result[inside&visible]=j+1
        dz=(.003-v)/np.maximum(rate,.0001)
        X=xx+dz*a
        face=(dz>.0)&(depth+dz<LOW[j])&(X>=l)&(X<r)
        result[visible&~inside&face]=j+5
    return result


def footprint(surface,r,a):
    # Every pixel of the last 424 by 155 part of the border whose sample-zero
    # position is on the physical wave boundary, excluding the rod and oak.
    x0,y0,x1,y1=r['clip']
    y,x=np.mgrid[421:y1,600:x1]
    sel=(y-y0,x-x0)
    pos=a['position'][sel]
    z=surface.mesh(pos[...,0],pos[...,1])[0]
    valid=np.abs(pos[...,2]-z)<.00025
    # Clip mixed pixels touching objects (position-zero and normal consistency).
    valid&=a['normal'][sel][...,2]>.93
    x,y=x[valid],y[valid]
    stats=[]
    wsum=np.zeros(len(y))
    cov=np.zeros(len(y))
    ary=np.zeros((len(y),5))
    nominal=hull(150.,48.,.405)
    for dy in filter_nodes(4):
        for dx in filter_nodes(4):
            p,n,rays,w,d,g=surface.sample(x+.5+dx,y+.5+dy)
            hit=ledges(surface,p,d,n)
            right,up=escape(p,rays)
            hullhit=blocked(p,rays,nominal)
            isflight=hit>0
            central=isflight&(x>=758)&(x<938)
            masks=[isflight,central,*[hit==i for i in range(5,9)]]
            targets=[right<20,right<40,np.isfinite(right),up<150,hullhit]
            stats.append([[k.sum(),w[k].sum(),*[w[k&v].sum() for v in targets]] for k in masks])
            # Fractions through the actual water directions, before scene occlusion.
            wsum+=w*isflight
            cov+=isflight
            for i,t in enumerate(targets):
                ary[:,i]+=w*isflight*t
    stats=np.sum(stats,axis=0)
    result={}
    for label,row in zip(('flight','central','face1','face2','face3','face4'),stats):
        result[label]=dict(count=row[0],F=row[1]/row[0],weighted=row[2:]/row[1])
    # Heuristic only. Actual radiance varies across directions inside a pixel.
    Y=luminance(a['gloss'])[y-y0,x-x0]
    use=cov>=12
    rawWeight=(Y[use,None]*ary[use]/wsum[use,None]).sum(0)/Y[use].sum()
    return dict(columns=['right20','right40','rightInfinity','above150','ellipsoid'],
                sampledPixels=len(y),flightPixels=int(use.sum()),sub=4,results=result,
                pixelGlossProxy=rawWeight)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    args=parser.parse_args()
    s=Surface(args.root)
    r,a=plate(args.root,'open')
    c=calibration(s,r,a,args.root)
    p=footprint(s,r,a)
    print(c['normal']['quiet'],c['measuredNormalProxy'])
    print(p['flightPixels'],p['results']['flight'],p['results']['central'],p['pixelGlossProxy'])
    dump(args.root/'support.json',dict(calibration=c,footprint=p))


if __name__=="__main__":
    main()
