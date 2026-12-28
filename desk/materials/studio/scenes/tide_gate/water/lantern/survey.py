"""Pre-render survey of a physical baffled aperture on the frozen model-10 stair.
No scene edits, fitted optical coefficients, or camera shaping. Run with Python -B.
"""
import argparse
import math
from pathlib import Path
import sys
import hashlib
import numpy as np

HERE=Path(__file__).resolve().parent
SCRATCH=Path('D:/Constellate-render-cache/TideGate/water/lantern')
sys.path.insert(0,str(HERE.parent/'shelter'))
from paths import (EYE,F,Q,SKEW,DEPTH,DROP,flat_project,unit,vec,dot,fresnel,read,dump,project)
from measure import luminance,exr,digest

TINT=np.array((.84,.93,1.))
SCATTER=np.array((.025,.064,.10))
EXT=SCATTER+(.76,.145,.081)
G=.52
IOR=1.333
XSPAN=((2.68,5.),(1.82,5.),(1.38,4.62),(.96,3.72))
BACK=(9.28,8.38,7.23,6.26)
LENS=(.047,.012)
LENGTH=.13
DARK=np.array((.003,.009,.054))
STONE=np.array((.24,.335,.28))
CROSS=np.array((4.2,4.614))
OBJECTIVE=np.array((.020,.045,.033,.021))


def assert_frozen(src,mood='night'):
    home=src/'model-10'
    rec=read(home/(mood+'.json'))
    w=rec['parts']['water']
    assert w['smalt'] and w['skew']==SKEW and w['ior']==IOR and w['g']==G
    assert np.array_equal(w['treads_m'],DEPTH) and np.array_equal(w['back'],BACK)
    assert np.array_equal(w['ends'],XSPAN) and np.array_equal(w['staff'],CROSS)
    assert np.allclose(SCATTER,w['scattering_m_inv']) and np.allclose(EXT-SCATTER,w['absorption_m_inv'])
    for k,h in rec['source'].items():
        assert digest(home/'code'/'scenes'/'tide_gate'/k)==h,k
    return rec


def sites():
    # Physical sources. Staff west clamp, three seaward faces on the wooden
    # landing, and east or west ends of the submerged landing's fourth stair.
    A=np.array((1.,-.765))/np.hypot(1.,.765)
    B=np.array((-A[1],A[0]))
    out={'staff':(4.11,4.65,-.095),'staffWest':(4.015,4.668,-.112)}
    for j in (-1,0,1,2):
        xy=np.array((0.,.252))+1.3*j*A+.023*B
        out['pile'+str(j)]=(*xy,-.116)
    out.update(east=(3.66,1.78,-.108),eastIn=(3.44,1.94,-.108),eastOut=(4.02,1.57,-.108),
               eastShort=(3.84,2.1,-.108),west=(.81,4.73,-.112),westIn=(.59,4.97,-.112))
    return out


def roles(samples=32,extended=False):
    """Planar Snell projection on the registered centre and neighbouring tread locations."""
    positions=[]
    labels=[]
    normals=[]
    rows=[]
    for j in range(4):
        for k in (0,1):
            values=(.40,.51,.63) if k==0 else (.16,.44,.68)
            for value in values:
                h=DEPTH[j] if k==0 else DEPTH[j]+value*(DROP[j]-DEPTH[j])
                v=value if k==0 else .003
                a,b=XSPAN[j]
                rim=.06 if extended else .004
                u0,u1=[flat_project(np.array(q),j,v,h)[0] for q in (a+rim,b-rim)]
                if extended:
                    want=np.linspace(max(u0,605),min(u1,1020),samples)
                else:
                    want=np.linspace(758.5,937.5,samples)
                    assert u0<want[0] and u1>want[-1],(j,v,h,u0,u1)
                lo,hi=np.full(samples,a),np.full(samples,b)
                for _ in range(36):
                    x=(lo+hi)*.5
                    hit=flat_project(x,j,v,h)[0]<want
                    lo,hi=np.where(hit,x,lo),np.where(hit,hi,x)
                x=lo
                uv=flat_project(x,j,v,h)
                y=Q[j]+SKEW*(x-.9)+v
                positions.append(vec(x,y,-h))
                rows.append(np.column_stack(uv))
                labels.extend([j+4*k]*samples)
                n=unit(np.array((SKEW,-1.,0.))) if k else np.array((0.,0.,1.))
                normals.append(np.broadcast_to(n,(samples,3)))
    p=np.vstack(positions)
    keys=np.asarray(labels)
    n=np.vstack(normals)
    from paths import pixel_ray
    uv=np.vstack(rows)
    eye_ray=pixel_ray(uv[:,0],uv[:,1])
    surface=EYE-EYE[2]*eye_ray/eye_ray[:,2,None]
    distance=np.linalg.norm(surface-p,axis=1)
    exit_weight=(1.-fresnel(-eye_ray[:,2]))/IOR**2
    return dict(p=p,n=n,label=keys,uv=uv,interface=surface,eyeLength=distance,exit=exit_weight,
            albedo=np.where((keys<4)[:,None],STONE,DARK))


def unobstructed(origin,p,staff=True):
    """Segment versus four solid step cores in the sheared plan. End is open."""
    def sheared(a):
        return vec(a[...,0],a[...,1]-SKEW*(a[...,0]-.9),a[...,2])
    s=sheared(np.asarray(origin))
    d=sheared(p)-s
    inv=1./np.where(np.abs(d)>1.e-10,d,1.e-10)
    visible=np.ones(len(p),bool)
    for j,(a,b) in enumerate(XSPAN):
        lo=(np.array((a,Q[j]+.003,-11.9))-s)*inv
        hi=(np.array((b,BACK[j]-.003,-DEPTH[j]))-s)*inv
        start=np.maximum(.00001,np.minimum(lo,hi).max(1))
        stop=np.minimum(.99999,np.maximum(lo,hi).min(1))
        visible&=stop<=start
    if staff:
        d0=p-np.asarray(origin)
        base=CROSS-np.asarray(origin)[:2]
        t=np.clip(dot(d0[:,:2],base)/np.maximum(1.e-8,dot(d0[:,:2],d0[:,:2])),0,1)
        radius=np.linalg.norm(d0[:,:2]*t[:,None]-base,axis=1)
        z=origin[2]+t*d0[:,2]
        visible&=(radius>np.where(z<-.26,.14,.058))|(z<-.35)
    return visible


def beam(angles,params):
    """Rectangular forward tunnel, integrating over a finite Lambertian opal.
    Direction is relative to the centre of the emitter. Gates have real size.
    """
    yaw,left,right,top,bottom=params
    a=math.radians(yaw)
    f=np.array([math.sin(a),math.cos(a),0.])
    u=np.array([math.cos(a),-math.sin(a),0.])
    cos=dot(angles,f)
    scale=LENGTH/np.maximum(cos,.00001)
    x=scale*dot(angles,u)
    z=scale*angles[...,2]
    tan=lambda a:math.tan(math.radians(a))*LENGTH
    def allow(q,width,lo,hi):
        l=np.maximum(q-.5*width,lo)
        r=np.minimum(q+.5*width,hi)
        return np.maximum(r-l,0.)/width
    return np.maximum(cos,0.)*allow(x,LENS[0],tan(left),tan(right))*allow(z,LENS[1],tan(bottom),tan(top))


def transfer(origin,samples,nsteps=8,colour=TINT):
    """Ballistic Lambertian term and an explicit single-scatter glare diagnostic."""
    p=samples['p']
    to_surface=unit(samples['interface']-p)
    dist=samples['eyeLength']
    volume=[]
    rays=[]
    eye=samples['exit'][:,None]
    def flux(x):
        d=x-origin
        length=np.linalg.norm(d,axis=1)
        direc=unit(d)
        trans=np.exp(-EXT*length[:,None])
        clear=unobstructed(origin,x)
        falloff=clear/np.maximum(length**2,.001)
        return direc,trans*colour*falloff[:,None],length,clear
    d,incoming,r,clear=flux(p)
    cosine=np.maximum(0.,-dot(d,samples['n']))
    diffuse=incoming*(cosine/math.pi)[:,None]*samples['albedo']*eye*np.exp(-EXT*dist[:,None])
    for k in range(nsteps):
        t=(k+.5)/nsteps
        x=p+(samples['interface']-p)*t
        direction,I,_,_=flux(x)
        mu=dot(direction,to_surface)
        phase=(1.-G*G)/(4.*math.pi*np.power(1.+G*G-2.*G*mu,1.5))
        n=dist*(1.-t)
        factor=SCATTER*np.exp(-EXT*n[:,None])*eye*(phase*dist/nsteps)[:,None]
        volume.append(I*factor)
        rays.append(direction)
    return dict(diffuse=diffuse,directRays=d,clear=clear,cos=cosine,distance=r,
                volume=np.array(volume),volumeRays=np.array(rays))


def channel(samples,a,func=np.mean):
    return np.array([func(a[samples['label']==j]) for j in range(8)])


def evaluation(samples,t,params,budget=None):
    gain=beam(t['directRays'],params)
    du=t['diffuse']*gain[:,None]
    sc=(t['volume']*beam(t['volumeRays'],params)[...,None]).sum(0)
    y=luminance(du)
    v=luminance(sc)
    levels=channel(samples,y)
    haze=channel(samples,v)
    distance=channel(samples,t['distance'])
    clear=channel(samples,(t['clear']&(t['cos']>0.)))
    p25=channel(samples,y,lambda v:np.percentile(v,25))[:4]
    # The target is a small lift above the unlit night treads, in linear luma.
    ratios=levels[:4]/OBJECTIVE
    if budget is None:
        budget=np.minimum(120.,min(1.25/np.maximum(np.mean(ratios),1.e-9),.145/max(np.percentile(y,98),1.e-9)))
    target=ratios*budget
    score=np.mean(np.minimum(1.,target))+.38*min(1.,target.min())+.45*np.mean(np.minimum(1.,budget*p25/OBJECTIVE))
    score-=np.maximum(0.,target-1.6).sum()*.16
    score-=.44*min(3.,np.percentile(v,95)*budget/.035)+.20*min(2.,np.max(y)*budget/.18)
    return dict(beam=params,budget=budget,score=score,levels=levels*budget,haze=haze*budget,
                diffuseP25=p25*budget,attached=clear,distance=distance,
                maxDiffuse=y.max()*budget,p95Scatter=np.percentile(v,95)*budget,
                scatterOverStone=np.sum(v)/max(np.sum(y),1.e-12))


def shortlist():
    # Cutoffs are measured from a horizontal normal in degrees. Finite emitter softens them.
    for width in (21,34,48):
        for top in (0.,1.7):
            for bottom in (-5.,-10.,-18.,-30.):
                yield -width,width,top,bottom


def solve(src):
    r=assert_frozen(src)
    central=roles(20)
    broad=roles(42,True)
    options=[]
    other=[]
    for key,origin in sites().items():
        t=transfer(origin,central,6)
        mixed=transfer(origin,broad,16)
        centre=central['p'].mean(0)-origin
        bearing=math.degrees(math.atan2(centre[0],centre[1]))
        test=[]
        for shift in (-18,-9,0,9,18):
            for b in shortlist():
                params=(round(bearing+shift,1),*b)
                test.append(evaluation(central,t,params))
        test.sort(key=lambda q:q['score'],reverse=True)
        for group in ('best','broad'):
            pick=test[0] if group=='best' else next(c for c in test if c['beam'][1]==-48 and c['beam'][4]==-30)
            body=dict(site=key,origin=origin,central=pick,
                      wide=evaluation(broad,mixed,pick['beam'],pick['budget']))
            (options if group=='best' else other).append(body)
    options.sort(key=lambda d:d['central']['score'],reverse=True)
    for opt in options:
        c=opt['central']
        print(opt['site'],round(c['score'],3),c['beam'],round(c['budget'],1),'treads',np.round(c['levels'][:4],4),
              'mist',round(c['p95Scatter'],4),'wide max',round(opt['wide']['maxDiffuse'],3),
              'attainable',np.round(c['attached'],2))
    info=dict(notes='Lamp-only estimates for a flat interface and a uniform medium. Linear model without texture, multiple scattering or shadow caustics.',
        origin=EYE,roles=['tread1','tread2','tread3','tread4','front1','front2','front3','front4'],
        bounds=[758.5,937.5],centralCount=len(central['p']),wideCount=len(broad['p']),
        colour=TINT,extinction=EXT,scatter=SCATTER,phaseG=G,lens=LENS,hoodLength=LENGTH,
        model10=r['source']['expose.py'],trialsPerSite=len(test),target=OBJECTIVE,
        selected=options,broadBeams=other)
    dump(src/'survey.json',info)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    solve(parser.parse_args().root)
