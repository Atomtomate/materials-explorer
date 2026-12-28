"""Second physical screen after the broad beam exposed the upper returns."""
import argparse
import math
import numpy as np
from survey import HERE,SCRATCH,roles,read,dump,dot,unit,LENS,LENGTH,vec,TINT
from meter import load,same,masked,luminance,BORDER,separation
from pathlib import Path

TONE=np.array([.56,.60,1.])
GAUGE=.002
TOPANGLE=1.3
BOTTOM=-26.
LEFT,RIGHT=-34.,41.
DIMS=1000*LENGTH*np.tan(np.deg2rad([LEFT,RIGHT,BOTTOM,TOPANGLE]))
A=np.deg2rad(79.)
U=np.array([np.cos(A),-np.sin(A),0.])
F=np.array([np.sin(A),np.cos(A),0.])
Z=np.array([0,0,1.])
O=np.array([.49,4.86,-.10])


def cast(r,n=6):
    i,j=np.mgrid[.5:n,.5:n]
    start=O+LENS[0]*(i.ravel()/n-.5)[:,None]*U+LENS[1]*(j.ravel()/n-.5)[:,None]*Z
    v=r['p'][:,None,:]-start
    d=v/dot(v,F)[...,None]
    def hit(plane):
        h=(start-O+plane*d)*1000
        return dot(h,U),h[...,2]
    x,z=hit(LENGTH)
    X,Y=hit(LENGTH+GAUGE)
    l,r,b,t=DIMS
    valid=(x>=l)&(x<=r)&(z>=b)&(z<=t)
    return x,z,X,Y,valid


def available(x,z,X,Y,valid,profile):
    # Rays must clear both front and back edges. Blade coordinates are
    # measured in mm from the optical axis at the foremost ring.
    top,slope,centre,barSlope,width=profile
    below=valid&(z<=top+slope*x)&(Y<=top+slope*X)
    if not width:
        return below
    h=z-centre-barSlope*x
    H=Y-centre-barSlope*X
    return below&(((h>width*.5)&(H>width*.5))|((h<-.5*width)&(H<-.5*width)))


def spans(r,p):
    # Include the 36 origins. Every nominal target gets the same weight.
    return np.bincount(r['label'],weights=p.mean(1),minlength=8)/np.bincount(r['label'],minlength=8)


def family():
    for top in (-24,-26,-28,-30):
        for tilt in (.06,.10,.14,.18):
            for m,k,w in [(0,0,0)]+[(m,k,w) for m in (-41,-43,-45,-47)
                         for k in (.06,.10,.14,.18) for w in (8,11,14,17)]:
                # The upper and lower open channels must be at least
                # 3 mm high along the two sides. One shadow cap is allowed.
                x=DIMS[:2]
                if w and (min((top+tilt*x)-(m+k*x+w*.5))<3 or min(m+k*x-w*.5-DIMS[2])<3):
                    continue
                yield (top,tilt,m,k,w)


def account(src):
    r,a=load(src,'night-dark')
    R,b=load(src,'night-lit')
    same(r,R)
    delta=b['Buoys']-a['Buoys']
    values=[]
    for scale in (0.,.20,.35,.50,.70,1.):
        # A linear change of the difference from an existing light group.
        # Treat these as sensitivity estimates only. No display image is made.
        Y=luminance(a['raw']+scale*delta)
        t=masked(Y,BORDER).mean((2,3))
        sep=separation(Y,BORDER)
        values.append(dict(fraction=scale,treads=t[:,0],faces=t[:,2],worstMedian=sep['median'],
                           relativeCount=sep['above05']))
    color=luminance(masked(delta,BORDER)*TONE/TINT).mean((2,3))
    return dict(scaling=values,projectedColor=TONE,zoneResponse=np.r_[color[:,0],color[:,2]])


def slot(x,z,X,Y,valid,profile):
    a,b,s=profile
    return valid&(z>=a+s*x)&(Y>=a+s*X)&(z<=b+s*x)&(Y<=b+s*X)


def slot_screen(scans,openSpans,pick):
    # Allow a little light back to step 2. Scaled rise on return 2
    # should stay below the rise on tread 2 even with the tinted opal.
    reference=[]
    for (r,grid),power in zip(scans,openSpans):
        x,z,X,Y,v=grid
        estimate=available(x,z,X,Y,v,(-5,0,-20,.10,8))
        estimate=available(x,z,X,Y,estimate,(0,0,-55,.28,12))
        reference.append(spans(r,estimate)/power)
    options=[]
    for a in range(-16,-11):
        for b in (-11,-10,-9,-8,-7):
            for s in (.035,.05,.065,.08,.095,.11):
                if b-a<3 or b+s*DIMS[1]>DIMS[3]-2.5:
                    continue
                u=list(DIMS[:2])
                if min(a+s*x-pick['profile'][0]-pick['profile'][1]*x for x in u)<3:
                    continue
                profile=(a,b,s)
                core,wide=[spans(r,slot(*grid,profile)|available(*grid,pick['profile']))/power
                    for (r,grid),power in zip(scans,openSpans)]
                def gain(A):
                    return min(A[1],.53)-.67*A[4]-1.12*A[5]
                options.append(dict(profile=profile,central=core,wide=wide,score=.6*gain(core)+.4*gain(wide)))
    options.sort(key=lambda t:-t['score'])
    selected=next(k for k in options if k['wide'][4]<.22 and k['wide'][5]<.24)
    return dict(count=len(options),selected=selected,peerEstimate=reference)


def throughput(prof,vent,n=10):
    # View factor between the rectangular opal and its parallel mouth.
    # Integrate cos(theta)^2 / r^2 dA across the actual finite aperture.
    l,r,b,t=DIMS
    z,x=np.mgrid[.5:n*10,.5:n*20]
    x=l+x*(r-l)/(n*20)
    z=b+z*(t-b)/(n*10)
    normalizer=(r-l)*(t-b)*1.e-6/(n*n*x.size)
    total=np.zeros((3,2))
    for i in range(n):
        for j in range(n):
            ax=((i+.5)/n-.5)*1000*LENS[0]
            az=((j+.5)/n-.5)*1000*LENS[1]
            distance2=LENGTH**2+1.e-6*((x-ax)**2+(z-az)**2)
            weight=normalizer*LENGTH**2/distance2**2
            rising=z>az
            X=x+GAUGE/LENGTH*(x-ax)
            Y=z+GAUGE/LENGTH*(z-az)
            valid=np.ones_like(x,dtype=bool)
            direct=available(x,z,X,Y,valid,prof)
            upper=slot(x,z,X,Y,valid,vent)
            for k,admit in enumerate((valid,direct,direct|upper)):
                total[k,0]+=weight[admit].sum()
                total[k,1]+=weight[admit&rising].sum()
    return dict(order=['broad','capAndBlade','final'],grid=[n,n,20*n,10*n],
          integral=total[:,0],ofBroad=total[:,0]/total[0,0],upward=total[:,1]/total[:,0],
          fractionOfForward=total[:,0]/np.pi,
          finalRGBRelative=total[-1,0]/total[0,0]*TONE/TINT)


def evaluate(src):
    survey=account(src)
    weights=survey['zoneResponse']
    core=roles(32)
    allR=roles(38,True)
    scans=[(r,cast(r)) for r in (core,allR)]
    openSpans=[spans(r,c[-1]) for r,c in scans]
    # Require apertures that favour the two lower treads. First and second
    # vertical returns receive far more light than their neighbours in the
    # broad render. They must be shadowed to keep the upper flight readable.
    def objective(k):
        return .44*k[2]+.32*k[3]-.30*k[4]-.94*k[5]-.70*k[6]
    records=[]
    for profile in family():
        a,b=[spans(r,available(*c,profile))/q for (r,c),q in zip(scans,openSpans)]
        score=.6*objective(a)+.4*objective(b)
        records.append(dict(profile=profile,score=score,central=a,wide=b,
                         approximateIncrement=weights*a))
    records.sort(key=lambda t:-t['score'])
    # Suppress the bright faces even when this costs some throughput.
    pick=next(k for k in records if k['central'][2]>.64 and k['central'][3]>.90
                       and k['wide'][2]>.58 and k['wide'][3]>.87 and k['wide'][5]<.1)
    single=next(k for k in records if not k['profile'][-1])
    extra=slot_screen(scans,openSpans,pick)
    extra['selected']['approximateIncrement']=weights*extra['selected']['central']
    flux=[throughput(pick['profile'],extra['selected']['profile'],n) for n in (6,12)]
    robustness=[]
    for n in (6,10,14):
        grid=cast(core,n)
        ratio=spans(core,available(*grid,pick['profile']))/spans(core,grid[-1])
        both=spans(core,available(*grid,pick['profile'])|
                   slot(*grid,extra['selected']['profile']))/spans(core,grid[-1])
        robustness.append(dict(n=n,transmitted=ratio,withSlot=both))
    return dict(lensGrid=6,sides=DIMS,thickness=GAUGE,tests=len(records),control=survey,
          accepted=pick,oneCap=single,maximum=records[0],robustness=robustness,initial=openSpans,slot=extra,flux=flux)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=SCRATCH,type=Path)
    src=p.parse_args().root
    outcome=evaluate(src)
    dump(src/'louvres.json',outcome)
    for k in ('oneCap','maximum','accepted'):
        item=outcome[k]
        print(k,item['profile'],np.round(item['central'],3),np.round(item['wide'],3))
    print(outcome['tests'],'profiles')
    print('Upper slot',outcome['slot']['count'],outcome['slot']['selected'])
    print('check',outcome['robustness'])
    for k in outcome['control']['scaling']:
        print('predicted linear',k['fraction'],round(k['worstMedian'],3),k['relativeCount'])
