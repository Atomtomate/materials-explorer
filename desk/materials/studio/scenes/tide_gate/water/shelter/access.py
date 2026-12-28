"""Directional access, ray registration and measured response. No rendering operations."""
from pathlib import Path
import argparse
import numpy as np
from paths import (EYE,F,Surface,SCRATCH,HERE,strip_mask,filter_nodes,unit,dot,read,dump,
                   escape,strips,points,pixel_ray,project)
from screen import split,blocked,hull,top_slope
from measure import plate,masked,luminance,exr,digest,contrast
from support import ledges


def tracks(a):
    return a.reshape(-1,4,3,180,3)


def sections(a):
    return a.reshape(4,3,10,18,3).mean((-1,-2))


def projected_claim(surface,record,base,ship=None):
    """Treat the fixed strip directions as a diagnostic, then check their actual role."""
    rows=strips(surface,8)
    p,r,w=split(rows)
    right,up=escape(p,r)
    real=ledges(surface,p,unit(p-EYE),rows[:,7:10])
    labels=(rows[:,2]+1+4*(rows[:,3]==2)).astype(int)
    matched=tracks(labels==real).mean(0)
    weights=tracks(w).sum(0)
    clip=record['clip']
    gloss=masked(luminance(base['gloss']),clip)
    raw=masked(luminance(base['raw']),clip)
    tests={'side40':right<40.,'sideOrTop20':np.minimum(right,up)<20.,
           'sideOrTop40':np.minimum(right,up)<40.,'upper150':up<150.,
           'eitherInfinity':np.isfinite(np.minimum(right,up)),
           'envelope':blocked(p,r,hull(150.,48.,.405))}
    paths={}
    for label,reachable in tests.items():
        fraction=tracks(w*reachable).sum(0)/weights
        proxy=fraction*gloss
        paths[label]=dict(weighted=(fraction*weights).sum()/weights.sum(),
                    pixelGlossProxy=proxy.sum()/gloss.sum(),pixelRawProxy=proxy.sum()/raw.sum(),
                    byReturnGloss=proxy[:,2].sum((1,2))/gloss[:,2].sum((1,2)),
                    byReturnRaw=proxy[:,2].sum((1,2))/raw[:,2].sum((1,2)))
    info=dict(paths=paths,stripMatches=matched.mean((2,3)),
              majorityMatches=(matched>.5).mean((2,3)),
              note='Mosaic grouped with underlying tread. No small bevel, vegetation or side walls.')
    if ship is None:
        return info
    rawB=masked(luminance(ship['raw']),clip)
    glossB=masked(luminance(ship['gloss']),clip)
    trans=masked(luminance(base['trans']),clip)
    transB=masked(luminance(ship['trans']),clip)
    mean=lambda q:q.mean((2,3))
    # Report component differences in the original linear units, even if they do not close exactly.
    info.update(measured=dict(glossChange=(glossB.sum()/gloss.sum()-1.),
              rawChange=(rawB.sum()/raw.sum()-1.),lobeDelta=mean(glossB-gloss),
              transmissionDelta=mean(transB-trans),rawDelta=mean(rawB-raw),
              remainingDelta=mean(rawB-raw-glossB+gloss-transB+trans),
              byReturnGloss=(mean(glossB)/mean(gloss)-1.)[:,2],
              byReturnRaw=(mean(rawB)/mean(raw)-1.)[:,2]))
    change=sections(gloss-glossB)
    proxy=sections(gloss*tracks(w*tests['envelope']).sum(0)/weights)
    # This measurement is binned over the same envelope rays. No RGB has been altered.
    info['binCorrelation']=np.corrcoef(change.ravel(),proxy.ravel())[0,1]
    direct=masked(luminance(base['direct']-ship['direct']),clip)
    indirect=masked(luminance(base['indirect']-ship['indirect']),clip)
    info['directLoss']=mean(direct)
    info['indirectLoss']=mean(indirect)
    info['byStripDirect']=mean(masked(luminance(base['direct']),clip))
    info['byStripIndirect']=mean(masked(luminance(base['indirect']),clip))
    nominal=sections(tracks(w*tests['envelope']).mean(0))
    info['correlations']={k:float(np.corrcoef(section.ravel(),nominal.ravel())[0,1])
        for k,section in [('direct',sections(direct)),('indirect',sections(indirect)),
                         ('net',change)]}
    info['bins']=dict(columns=[758,938],width=18,count=change.size,
                   brighter=int((change<0).sum()),darker=int((change>0).sum()),
                   predicted=proxy,measured=change)
    return info


def per_pixel(surface,r,base,ship):
    """An independent mask of the paths entering the stair and all exit directions."""
    x0,y0,x1,y1=r['clip']
    Y,X=np.mgrid[y0:y1,x0:x1]
    pos=base['position']
    ok=(np.abs(pos[...,2])<.05)&(base['normal'][...,2]>.93)&(X>=600)&(Y>=421)
    i,j=np.where(ok)
    valid=np.abs(surface.mesh(pos[i,j,0],pos[i,j,1])[0]-pos[i,j,2])<.00025
    i,j=i[valid],j[valid]
    x,y=X[i,j],Y[i,j]
    weights=np.zeros(len(i))
    prop=np.zeros_like(weights)
    side=np.zeros_like(weights)
    high=np.zeros_like(weights)
    hist=np.zeros((9,len(i)))
    n=4
    for dy in filter_nodes(n):
        for dx in filter_nodes(n):
            p,N,rays,w,d,g=surface.sample(x+.5+dx,y+.5+dy)
            hit=ledges(surface,p,d,N)
            hist[hit,np.arange(len(i))]+=1./n**2
            right,up=escape(p,rays)
            weights+=w
            prop+=w*blocked(p,rays,hull(150.,48.,.405))
            side+=w*(right<40.)
            high+=w*(up<150.)
    # Do not gate on the visible colour, general luminance or measured difference.
    dominant=np.argmax(hist,axis=0)
    confident=hist.max(0)>=.75
    use=(hist[0]<=.25)
    gl0=luminance(base['gloss'])[i,j]
    gl1=luminance(ship['gloss'])[i,j]
    raw=luminance(base['raw'])[i,j]
    rawB=luminance(ship['raw'])[i,j]
    screen=luminance(base['display'])[i,j]
    screenB=luminance(ship['display'])[i,j]
    release=prop/weights
    gd0=luminance(base['direct'])[i,j]
    gd1=luminance(ship['direct'])[i,j]
    gi0=luminance(base['indirect'])[i,j]
    gi1=luminance(ship['indirect'])[i,j]
    direct=gd0-gd1
    indirect=gi0-gi1
    assert np.abs((direct+indirect)-(gl0-gl1)).max()<1.e-5
    def stats(sel):
        def relative(a,b):
            return b[sel].sum()/a[sel].sum()-1.
        return dict(pixels=int(sel.sum()),glossShare=gl0[sel].sum()/raw[sel].sum(),
                    directBefore=gd0[sel].mean(),indirectBefore=gi0[sel].mean(),
                    directLoss=direct[sel].mean(),indirectLoss=indirect[sel].mean(),
                    directRelative=relative(gd0,gd1),indirectRelative=relative(gi0,gi1),
                    medianNetLoss=np.median((gl0-gl1)[sel]),
                    nominalReach=prop[sel].sum()/weights[sel].sum(),
                    proxy=(gl0[sel]*release[sel]).sum()/gl0[sel].sum(),
                    glossRelative=relative(gl0,gl1),rawRelative=relative(raw,rawB),
                    displayRelative=relative(screen,screenB),displayCodes=(screenB-screen)[sel].mean(),
                    rawDelta=(rawB-raw)[sel].mean(),glossDelta=(gl1-gl0)[sel].mean(),
                    rmsDisplay=np.sqrt(np.mean((screenB-screen)[sel]**2)))
    results={'flight':stats(use),'none':stats(use&(prop==0.)),
             'touched':stats(use&(prop>0.)),'majority':stats(use&(release>=.50))}
    for k in range(1,9):
        results[('tread'+str(k)) if k<5 else ('face'+str(k-4))]=stats(confident&(dominant==k))
    data=dict(shape=ok.shape,iy=i,ix=j,flight=use,dominant=dominant,clear=confident,
       coverage=1.-hist[0],high=high/weights,side=side/weights,prop=release,
       reduction=gl0-gl1,displayDifference=screen-screenB,rawDifference=raw-rawB,
       direct=direct,indirect=indirect)
    rho={k:float(np.corrcoef(release[use],data[k][use])[0,1])
         for k in ('direct','indirect','reduction','displayDifference')}
    return dict(sub=n,flightPixels=int(use.sum()),regions=results,correlations=rho),data


def vertical_sails(surface):
    """Generous 12 by 6 m screens, normal to Y. Ignore rigging, shadows and occlusion."""
    data=strips(surface,8)
    p,r,w=split(data)
    results={}
    for y in (10.,20.,40.):
        x,z=(p+r*((y-p[:,1])/r[:,1])[:,None])[:,[0,2]].T
        assert np.min(y-p[:,1])>0. and np.min(r[:,1])>0.
        margin=6.
        start=(512.+margin)/F*(y+3.4+.012*(6.3-1.64))/np.sqrt(1.+.012**2)
        side=(x>start)&(x<start+12.)&(z>.3)&(z<6.3)
        low=EYE[2]+top_slope(margin)*(y-EYE[1])
        options=(z>low)&(z<low+6.)
        order=x[options].argsort()
        xs=x[options][order]
        weights=np.r_[0.,np.cumsum(w[options][order])]
        # A maximum width interval starts at one of the eligible hits.
        starts=np.unique(xs)
        if not len(starts):
            x0=0.
        else:
            ids=np.searchsorted(xs,starts+12.,side='right')
            x0=starts[(weights[ids]-weights[np.searchsorted(xs,starts)]).argmax()]
        over=(x>=x0)&(x<=x0+12.)&options
        results[str(int(y))]=dict(rightStartX=start,overheadStartX=x0,overheadBaseZ=low,
                sideWeight=w[side].sum()/w.sum(),overheadWeight=w[over].sum()/w.sum())
    return results


def obstructions():
    """Example of why a low screen on the same bearing would replace part of the harbour."""
    d=pixel_ray(np.array(850.),np.array(516.))
    p=EYE-EYE[2]/d[2]*d
    r=d*[1.,1.,-1.]
    y=10.
    q=p+(y-p[1])/r[1]*r
    u,v=project(q)
    return dict(cameraPixel=[850,516],flatWaterCrossing=p,panel=q,directPixel=[u,v],
                minXOffRight=(512./F)*(y+3.4+.012*(q[2]-1.64))/np.sqrt(1+.012**2),
                minZOffTop=1.64+top_slope()*(y+3.4))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    parser.add_argument('--early',action='store_true')
    a=parser.parse_args()
    src=a.root
    s=Surface(src)
    record,base=plate(src,'open')
    ship=None if a.early else plate(src,'ship')[1]
    info=projected_claim(s,record,base,ship)
    print('Registration',info['stripMatches'].round(3))
    print('Flat',obstructions())
    sails=vertical_sails(s)
    print('Sails',sails)
    for name,q in info['paths'].items():
        print(name,round(q['pixelGlossProxy'],5),q['byReturnGloss'].round(3))
    if a.early:
        return
    print('Physical',info['measured'],'Grouped r',info['binCorrelation'])
    wide,arrays=per_pixel(s,record,base,ship)
    for name,q in wide['regions'].items():
        print(name,q['pixels'],'gloss',round(q['glossRelative'],3),'code',round(q['displayCodes'],2))
    np.savez(src/'masks.npz',**arrays)
    dump(src/'access.json',dict(registered=info,wide=wide,flat=obstructions(),sails=sails))


if __name__=='__main__':
    main()
