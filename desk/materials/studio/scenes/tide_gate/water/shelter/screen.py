"""An analytic size and placement screen for opaque architecture, with no gallery edits."""
import argparse
import math
from pathlib import Path
import numpy as np
from paths import (EYE,F,FORWARD,UP,RIGHT,SCRATCH,HERE,Surface,dot,unit,vec,escape,filter_nodes,
                   strips,dump,read,points)

SUNS=((38.,37.,.59),(22.5,8.2,.65),(21.,6.8,.65))
# Bounding prisms contain the complete props. The tide/glint area is expanded.
ZONES={
    'steps':((.3,.8,-1.34),(6.,9.,.1)),
    'glint':((-.3,0.,-.06),(50.,110.,.06)),
    'staff':((4.,4.4,-.36),(4.4,4.82,1.72)),
    'near boat':((-5.,8.,0.),(8.,22.,5.)),
    'near harbour':((-21.,-4.,-1.),(49.,67.,20.)),
    'gate and piers':((9.,60.,-.5),(35.,68.,19.5)),
    'pilot tower':((26.,118.,-3.),(43.,128.,14.)),
    'outer tower':((60.,188.,-3.),(77.,199.,15.)),
}


def top_slope(guard_px=0):
    t=(288.+guard_px)/F
    return (t+.012)/(1.-t*.012)


def hull(y,length,centre=.375,*,guard_px=6.):
    """Beam-on ellipsoid. Reserve clearance below for the attached belly gondola."""
    radius=length/8.
    depth=radius*.94
    k=top_slope(guard_px)
    z=EYE[2]+k*(y+3.4)+radius+2.10+k*1.42+.04
    return dict(centre=[centre*(y+3.4),y,z],radii=[length/2.,depth,radius],
                reserve_m=2.1,guard_px=guard_px)


def interval(body):
    c=np.array(body['centre'])
    a,b,d=body['radii']
    # Includes empennage, enclosed car and all fins.
    return vec(c[0]-a-1.,c[1]-b-.5,c[2]-d-2.11),vec(c[0]+a+1.,c[1]+b+.5,c[2]+d+1.)


def blocked(p,r,body):
    """Forward intersections only. Rays either airborne or deliberately overcounted."""
    c,b=np.array(body['centre']),np.array(body['radii'])
    q=(p-c)/b
    u=r/b
    a=dot(u,u)
    x=dot(q,u)
    d=x*x-a*(dot(q,q)-1.)
    return (x<0.)&(d>=0.)


def slope_range(yaw,elev,diam):
    """Conservative bounds over a disk contained in an angular rectangle."""
    theta=math.radians(yaw)
    alt=math.radians(elev)
    half=math.radians(diam*.5)
    delta=math.asin(math.sin(half)/math.cos(alt))
    return (math.tan(theta-delta),math.tan(theta+delta)),(
        math.tan(alt-half)/math.cos(theta-delta),math.tan(alt+half)/math.cos(theta+delta))


def test_solar(body,zones=ZONES):
    """Prove disjointness by separating receiver/sun and complete object prisms.
    A negative margin is an unresolved overlap of conservative boxes.
    """
    lo,hi=interval(body)
    stats={}
    for yaw,elev,size in SUNS:
        (ax,bx),(az,bz)=slope_range(yaw,elev,size)
        t={}
        for name,(u,v) in zones.items():
            near=max(0.,lo[1]-v[1])
            far=hi[1]-u[1]
            if far<0.:
                t[name]=dict(side="behind",margin=-far)
                continue
            gaps={'west':lo[0]-v[0]-bx*far,'east':u[0]+ax*near-hi[0],
                  'below':lo[2]-v[2]-bz*far,'above':u[2]+az*near-hi[2]}
            key=max(gaps,key=gaps.get)
            t[name]=dict(side=key,margin=gaps[key])
        stats[str(yaw)]=t
    return stats


def safe(body):
    # Daylight over the empty outer sea is allowed to cast a real shadow.
    return all(v['margin']>0 for h,tab in test_solar(body).items() for k,v in tab.items()
               if k!='glint' or h!='38.0')


def split(data):
    return data[:,4:7],data[:,10:13],data[:,13]


def weighted(mask,w):
    return np.sum(w[mask])/w.sum()


def assess(data,body):
    p,r,w=split(data)
    m=blocked(p,r,body)
    q=data[:,2].astype(int)
    k=data[:,3].astype(int)
    j=3*q+k
    num=np.bincount(j,weights=w*m,minlength=12)
    den=np.bincount(j,weights=w,minlength=12)
    return dict(count=int(m.sum()),fraction=np.mean(m),weight=weighted(m,w),
                profile=(num/den).reshape(4,3),per_level=num.reshape(4,3).sum(1)/den.reshape(4,3).sum(1))


def screen(data):
    """Rank by the weakest per-course weighted reach, then total physical reach."""
    candidates=[]
    for y in range(90,191,5):
        for length in (24.,36.,48.,60.):
            for centre in np.arange(.27,.48,.015):
                body=hull(y,length,centre)
                if not safe(body):
                    continue
                q=assess(data,body)
                candidates.append(dict(y=y,length=length,ratio=float(centre),hull=body,
                    minWeight=min(q['per_level']),**q))
    candidates.sort(key=lambda c:(c['minWeight'],c['weight']),reverse=True)
    by_length=[next(c for c in candidates if c['length']==length)
               for length in sorted(set(c['length'] for c in candidates))]
    return candidates,by_length


def reach(data):
    p,r,w=split(data)
    right,up=escape(p,r)
    behind=r[:,1]<0
    above=dot(r,UP)>0
    below=~above
    def stats(mask):
        return dict(count=mask.sum(),share=np.mean(mask),F=weighted(mask,w))
    columns={}
    for y in (10,15,20,30,40,65,100,150,240,400,np.inf):
        side=(right<y)&~behind
        high=(up<y)&~behind
        columns[str(y)]=dict(right=stats(side),top=stats(high),either=stats(side|high|behind))
    angle=np.degrees(np.arctan2(r[:,0],r[:,1]))
    elevation=np.degrees(np.arcsin(r[:,2]))
    pct=[5,25,50,75,95]
    return dict(samples=len(w),averageF=np.mean(w),belowGeometric=stats(data[:,14]<0),
                azimuth_deg=np.percentile(angle,pct),altitude_deg=np.percentile(elevation,pct),
                tilt_deg=np.percentile(np.degrees(np.arccos(data[:,9])),pct),
                behind=stats(behind),rightOrTop=columns)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=SCRATCH)
    parser.add_argument('--fast',action='store_true')
    a=parser.parse_args()
    surface=Surface(a.root)
    coarse=strips(surface,1 if a.fast else 2,'quiet')
    options,best=screen(coarse)
    print('Eligible',len(options))
    data=strips(surface,4 if a.fast else 8,'quiet')
    for c in best:
        q=assess(data,c['hull'])
        print(c['length'],c['y'],round(c['ratio'],3),np.round(c['hull']['centre'],2),
              np.round([q['fraction'],q['weight'],*q['per_level']],4))
    if a.fast:
        return
    results=dict(mesh=reach(strips(surface,4,'mesh')),quiet=reach(data),
            gradient=reach(strips(surface,4,'gradient')),rough=reach(strips(surface,8,'quiet',rough=True)),
            sample_order=['tread','mosaic','return'],eligible=len(options),best=[])
    for c in best:
        b=c['hull']
        results['best'].append(dict(hull=b,geometry=assess(data,b),sun=test_solar(b)))
    dump(a.root/'screen.json',results)
    print('Saved',a.root/'screen.json')


if __name__=='__main__':
    main()
