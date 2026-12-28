"""Direct irradiance just above the immersed treads, independent of the camera.

First refraction of a finite distant disc. No other light, no redistribution
to compensate for blocked rays and no assigned gain on any tread. Measure the
light in RGB at four horizontal reference planes above the mosaic. The three
loss coefficients are the ones in this scene. This is a geometric optics
experiment, not a replacement for the renderer's entire radiance calculation.
"""
from argparse import ArgumentParser,Namespace
from collections import Counter
import json
from math import hypot,radians,sin,cos,sqrt,ceil
from pathlib import Path
import time

import numpy as np
from .. import expose
from ..water import module as water,turned as T
from . import crest,photons as P,solids

BANDS=('unobstructed','crests','sky','stone','red','green','blue')
CHANNELS=7


def envelope(key,harmonics,ior):
    """Bound the XY offset between an incident ray and its underwater hit."""
    e=radians(key['elevation'])
    radius=.5*radians(key['angle'])
    zmin,zmax=sin(e-radius),sin(e+radius)
    amplitude=sum(abs(A) for A,*_ in harmonics)
    slope=sum(abs(A)*hypot(kx,ky) for A,kx,ky,_ in harmonics)
    # z_t = eta z_i + n_z (cos_t - eta cos_i). The latter bracket is
    # positive and decreases on [0,1] with increasing cos_i.
    eta=1./ior
    ci=min(1.,zmax+slope*sqrt(1.-zmin*zmin))
    h=eta*zmin+(sqrt(1.-eta*eta*(1.-ci*ci))-eta*ci)/hypot(1.,slope)
    assert h>0. and amplitude<.09 and zmin>0.
    metres=(amplitude+max(d for _,d in T.STAIRS))*sqrt(1.-h*h)/h
    common=ceil((metres+.04)/P.PITCH)*P.PITCH
    box=P.X0-common,P.X0+P.WIDTH+common,P.Y0-common,P.Y0+P.HEIGHT+common
    return dict(bound=metres,slope=slope,amplitude=amplitude,minimumZ=h,box=box)


def sunlight(key,shape,rng):
    # The finite disc is small. Use doubles for its angular radius so the
    # central portion of the cap is sampled without a float32 point mass.
    a,e=radians(key['azimuth']),radians(key['elevation'])
    edge=cos(.5*radians(key['angle']))
    w=1.-(1.-edge)*rng.random(shape)
    r=np.sqrt((1.-w)*(1.+w))
    phi=2.*np.pi*rng.random(shape)
    u,v=r*np.cos(phi),r*np.sin(phi)
    q=cos(e)*w-sin(e)*v
    return (q*sin(a)+u*cos(a),q*cos(a)-u*sin(a),w*sin(e)+v*cos(e))


def reference(key,ior,coefficients,offset):
    mu=sin(radians(key['elevation']))
    ct=sqrt(1.-(1.-mu*mu)/(ior*ior))
    rs=(mu-ior*ct)/(mu+ior*ct)
    rp=(ior*mu-ct)/(ior*mu+ct)
    t=1.-.5*(rs*rs+rp*rp)
    result=[]
    for _,depth in T.STAIRS:
        distance=(depth-offset)/ct
        trans=t*np.exp(-coefficients*distance)
        result.append(dict(fresnel=t,distance=distance,rgb=trans.tolist()))
    return result


def toe(x,y,j,edge=0.):
    front,depth=T.STAIRS[j]
    a,b=T.ENDS[j]
    q=y-T.SKEW*(x-.9)
    return (x>a+edge)&(x<b-edge)&(q>front+edge)&(q<T.BACK[j]-edge)


def integrate(key,effect,harmonics,info,solid,config):
    pitch=P.PITCH
    sub=config.sub
    seed=config.seed
    step=pitch/sub
    width,height=P.grid()
    maps=np.zeros((4,CHANNELS,height,width),'d')
    rng=np.random.default_rng(seed)
    x0,x1,y0,y1=info['box']
    nx,ny=round((x1-x0)/step),round((y1-y0)/step)
    axis_x=np.arange(nx)[None,:]
    am=Counter()
    wm=Counter()
    stops=Counter()
    intercepts=[Counter() for _ in range(4)]
    counts=Counter()
    offset=config.offset
    coefficients=np.asarray(effect['absorption_m_inv'])+effect['scattering_m_inv']
    center=sin(radians(key['elevation']))
    normalisation=center*(1.+cos(radians(.5*key['angle'])))*.5
    ior=effect['ior']
    total=np.zeros((4,CHANNELS))
    start=time.monotonic()
    for lo in range(0,ny,96):
        y_axis=np.arange(lo,min(lo+96,ny))[:,None]
        shape=(y_axis.size,nx)
        x=x0+(axis_x+rng.random(shape))*step
        y=y0+(y_axis+rng.random(shape))*step
        z,hx,hy=crest.surface(x,y,harmonics)
        a,b,c=sunlight(key,shape,rng)
        (dx,dy),weight=P.refract((a,b,c),(hx,hy),ior)
        # Bundle power relative to the unobstructed horizontal flux above
        # the bay. Include incidence, the Fresnel loss and the finite cap.
        weight*=c/normalisation
        counts['launched']+=x.size
        pos=weight>0.
        assert np.isfinite(weight).all() and np.isfinite(dx+dy).all()
        counts['forward']+=int(pos.sum())
        dz=1./np.sqrt(1.+dx*dx+dy*dy)
        assert np.all(dz[pos]>=info['minimumZ']-1.e-9)
        keep=np.zeros_like(pos)
        for j,(_,depth) in enumerate(T.STAIRS):
            d=z+depth-offset
            keep|=toe(x-d*dx,y-d*dy,j)
        take=pos&keep
        counts['onFlight']+=int(take.sum())
        if not np.any(take):
            continue
        x,y,z,hx,hy,a,b,c,dx,dy,dz,weight=[v[take] for v in (x,y,z,hx,hy,a,b,c,dx,dy,dz,weight)]
        # In air a neighbouring crest can be nearer than the solar disc.
        # Check the downward leg as well, even at gentle incidence.
        air,hit=crest.clear(x,y,(z,hx,hy),(a,b,c),harmonics)
        down=(-dx*dz,-dy*dz,-dz)
        wet,back=crest.clear(x,y,(z,hx,hy),(down[0],down[1],dz),harmonics,True)
        am.update(hit)
        wm.update(back)
        ok=air&wet
        seen=ok.copy()
        if solid and np.any(ok):
            seen[ok],why=solid.trace((x[ok],y[ok],z[ok]),(a[ok],b[ok],c[ok]),
                                      np.full(int(ok.sum()),700.),True)
            stops.update(why)
        for j,(_,depth) in enumerate(T.STAIRS):
            d=z+depth-offset
            fx,fy=x-d*dx,y-d*dy
            image=maps[j]
            contact=toe(fx,fy,j)
            if not np.any(contact):
                continue
            h=contact&seen
            path=d/dz
            survives=h.copy()
            if solid and np.any(h):
                survives[h],why=solid.trace((x[h],y[h],z[h]),[u[h] for u in down],path[h],True)
                intercepts[j].update(why)
            def deposit(k,valid,energy):
                if not energy.size:
                    return
                P.splat(image[k],fx[valid],fy[valid],energy,pitch)
                total[j,k]+=energy.sum()
            deposit(0,contact,weight[contact])
            used=contact&ok
            deposit(1,used,weight[used])
            deposit(2,h,weight[h])
            deposit(3,survives,weight[survives])
            for i,extinction in enumerate(coefficients):
                deposit(i+4,survives,weight[survives]*np.exp(-extinction*path[survives]))
        if lo//96%16==0:
            print(round(lo/ny,3),counts['onFlight'],'sites',round(time.monotonic()-start,1),'s',flush=True)
    err=np.max(abs(maps.sum(axis=(2,3))-total))
    assert err<2.e-8*sub*sub,err
    assert am['back']==0 and wm['back']==0 and not wm['hidden'],wm
    assert am['ambiguous']<max(2,am['rays']*.00001),am
    assert wm['ambiguous']==0
    maps/=sub*sub
    # Tent footprint. The outer map is padded well beyond every receiver.
    # No per-step rescaling. Audit even power at the outside of an edge.
    for block in maps:
        for image in block:
            image[:]=P.smooth(image)
    final_error=float(np.max(abs(maps.sum(axis=(2,3))-total/(sub*sub))))
    assert final_error<2.e-8
    return maps,dict(counts=counts,air=am,water=wm,airHits=stops,wetHits=intercepts,
                     maxPowerDifference=final_error,coefficients=coefficients.tolist(),
                     analytic=reference(key,ior,coefficients,offset),
                     seconds=time.monotonic()-start)

def describe(maps,key,config,records):
    w,h=P.grid()
    x=P.X0+(np.arange(w)[None,:]+.5)*P.PITCH
    y=P.Y0+(np.arange(h)[:,None]+.5)*P.PITCH
    white=np.array(key['colour'])
    response=white*np.array((.2126,.7152,.0722))
    sky_y=key['energy']*sin(radians(key['elevation']))*response.sum()
    result=[]
    for j,block in enumerate(maps):
        mask=toe(x,y,j,.052)
        channels=block[:,mask]
        assert (channels>=0.).all()
        assert np.all(channels[1:4]<=channels[:3]+1.e-10)
        assert np.all(channels[4:]<=channels[3]+1.e-10)
        measured=channels.mean(axis=1)
        yy=(response@channels[4:])/response.sum()
        values=np.percentile(yy,[5,50,90,95,99,99.9])
        area=mask.sum()*P.PITCH**2
        span=(T.ENDS[j][1]-T.ENDS[j][0])*(T.BACK[j]-T.STAIRS[j][0])
        entry=dict(depth=T.STAIRS[j][1],cells=int(mask.sum()),metres2=float(area),
                   nominalArea=span,means=dict(zip(BANDS,measured.tolist())),
                   energyByArea=(block.sum(axis=(1,2))*P.PITCH**2/span).tolist(),
                   irradianceY=float(yy.mean()*sky_y),ratioY=float(yy.mean()),pY=values.tolist(),
                   peakY=float(yy.max()),pAboveSky=float(np.mean(yy>1.)),
                   pBelowThousandth=float(np.mean(yy<.001)))
        print(j+1,' / '.join(f'{a:.4f}' for a in measured),'Y / Y0',round(entry['ratioY'],5),flush=True)
        if config.empty and config.profile=='flat':
            theory=records['analytic'][j]
            expected=np.array([theory['fresnel']]*4+theory['rgb'])
            entry['maxMeanDifference']=float(np.abs(expected-measured).max())
            assert entry['maxMeanDifference']<.006
        result.append(entry)
    return dict(verticalIrradianceY=sky_y,levels=result)


def run(config):
    if config.empty:
        a,e,power,d,tint=expose.vault.KEY[config.hour]
        if config.dawn_key and config.hour=='dawn':
            a,e=config.dawn_key
        key=dict(azimuth=a,elevation=e,energy=power,angle=d,colour=tint)
        effect=dict(ior=water.IOR,absorption_m_inv=[.76,.145,.081],scattering_m_inv=[.025,.064,.1])
        meta=dict(natural=key,medium=effect)
    else:
        args=Namespace(view='inlet',width=1024,seed=1827,samples=1,bounces=5,lamps=['all'],groups=True,
                       without=[],control=[],fit=config.fit,fittings=config.fittings,craft=config.craft,
                       dawn_key=config.dawn_key)
        scene,record=expose.assemble(args,config.hour)
        effect=record['parts']['water']
        key=record['natural']
        assert tuple(effect['stairs'])==T.STAIRS
        assert effect['ior']==water.IOR and effect['skew']==T.SKEW
        meta={k:record[k] for k in ('natural','source','fit','fittings','craft','version')}
        meta['medium']=effect
    bank=() if config.profile=='flat' else water.SWELL+(() if config.profile=='broad' else P.PROFILES[config.profile])
    harmonics=list(P.waves(bank))
    info=envelope(key,harmonics,water.IOR)
    print(config.hour,config.profile,'bound',info,flush=True)
    solid=None
    if not config.empty:
        solid=solids.Solid(scene,record,info['box'])
        meta['checks']=solid.test(key,info['box'])
        meta['omitted']=solid.hidden
        meta['triangles']=solid.kept
    meta.update(envelope=info,profile=config.profile,hour=config.hour,empty=config.empty,
                offset=config.offset,seed=config.seed,sub=config.sub,pitch=P.PITCH,
                harmonics=harmonics,bands=BANDS)
    maps,report=integrate(key,effect,harmonics,info,solid,config)
    meta.update(report)
    meta.update(describe(maps,key,config,report))
    config.dest.mkdir(exist_ok=True,parents=True)
    label=f'{config.hour}-{config.profile}-{config.sub}-{config.seed}-{round(config.offset*1000)}'
    if config.dawn_key:
        assert config.hour=='dawn'
        label+='-'+('-'.join(str(round(x*100)) for x in config.dawn_key))
    dest=config.dest/(label+('-clear' if config.empty else ''))
    np.save(dest.with_suffix('.npy'),maps.astype('f'),allow_pickle=False)
    meta['map']=expose.digest(dest.with_suffix('.npy'))
    meta['evidence']={Path(k).name:expose.digest(Path(k)) for k in
                      (__file__,crest.__file__,P.__file__,solids.__file__)}
    dest.with_suffix('.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(dest,report['air'],'seconds',round(report['seconds'],3),flush=True)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('hour',choices=expose.vault.KEY)
    parser.add_argument('--seed',type=int,default=609)
    parser.add_argument('--sub',type=int,default=2,choices=range(1,13))
    parser.add_argument('--profile',choices=('flat','broad','quiet','inlet','lee'),default='quiet')
    parser.add_argument('--offset',type=float,default=.013)
    parser.add_argument('--empty',action='store_true')
    parser.add_argument('--dawn-key',nargs=2,type=float,metavar=('AZIMUTH','ELEVATION'))
    expose.fitting.arguments(parser)
    config=parser.parse_args()
    assert config.empty or any(k in config.fit for k in ('turned','smalt'))
    assert .0105<=config.offset<.036
    run(config)


if __name__=='__main__':
    main()
