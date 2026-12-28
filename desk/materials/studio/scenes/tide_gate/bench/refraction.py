"""Camera-side registration of a submerged pattern as the short-wave spectrum changes.

Geometric stand-in for the Cycles path through the posed surface. Compare
incidence and stripe retention before rendering. Does not model extinction,
multiple interfaces, occlusion by decorations or the colour of the sky.
"""
import json
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from PIL import Image

from .. import expose
from ..water import module as water
from ..water import shoal
from . import photons as P


def norm(v):
    return v/np.linalg.norm(v,axis=0)


def camera(view,w):
    h=w*9//16
    low,top,right,bottom = (.53,.663,1.,1.) if view=='inlet' else (0.,0.,1.,1.)
    x=(np.arange(round(w*low),round(w*right))+.5)/w
    y=(np.arange(round(h*top),round(h*bottom))+.5)/h
    a,b,lens=expose.VIEWS[view]
    eye=np.array(a)
    front=norm(np.array(b)-eye)
    u=norm(np.cross(front,[0.,0.,1.]))
    v=np.cross(u,front)
    d=norm(front[:,None,None]+36./lens*((x[None,None,:]-.5)*u[:,None,None]+
            (.5-y[None,:,None])*(h/w)*v[:,None,None]))
    assert d[2].max()<-.04
    return eye,d


def height(x,y,bank):
    z,gx,gy=(np.zeros_like(x) for _ in range(3))
    for a,b,c,d in P.waves(bank):
        t=b*x+c*y+d
        z+=a*np.sin(t)
        slope=a*np.cos(t)
        gx+=b*slope
        gy+=c*slope
    return z,gx,gy


def surface(view,w):
    eye,d=camera(view,w)
    x0,y0,z0=eye
    a,b,c=d
    # Bracket the first crossing of the long waves. Simple Newton steps
    # become unreliable at grazing angles. The smallest broad wavelength
    # is 0.63 m. Bound every initial march by 0.041 m on the ray.
    bound=sum(amp for amp,*_ in water.SWELL)+.001
    near=(bound-z0)/c
    far=(-bound-z0)/c
    count=int(np.ceil(np.max(far-near)/.041))
    def residual(t):
        x,y=x0+a*t,y0+b*t
        return z0+c*t-sum(amp*np.sin(u*x+v*y+phase) for amp,u,v,phase in P.waves(water.SWELL))
    start=near.copy()
    end=far.copy()
    search=np.ones_like(a,dtype=bool)
    for k in range(1,count+1):
        next_t=near+(far-near)*(k/count)
        found=search&(residual(next_t)<=0.)
        end[found]=next_t[found]
        search[found]=False
        start[search]=next_t[search]
    assert not search.any()
    for _ in range(21):
        mid=.5*(start+end)
        below=residual(mid)<=0.
        end[below]=mid[below]
        start[~below]=mid[~below]
    t=.5*(start+end)
    x,y,z=x0+a*t,y0+b*t,z0+c*t
    hit,gx,gy=height(x,y,water.SWELL)
    assert np.abs(z-hit).max()<2.e-8
    return dict(pos=(x,y,z),slope=(gx,gy),incoming=-d,residue=z-hit)


def classify(path,profile,steps=shoal):
    x,y,z=path['pos']
    sx,sy=path['slope']
    a,b,c=path['incoming']
    _,wx,wy=height(x,y,profile)
    gx,gy=sx+wx,sy+wy
    incidence=c-a*gx-b*gy
    # Straight normal incidence is handled by the same Fresnel equations
    # as the irradiance explorer. Recover the unprojected transmission.
    (dx,dy),weight=P.refract((a,b,c),(gx,gy),water.IOR)
    fraction=weight*c/np.maximum(incidence,1.e-7)
    assert fraction.min()>=-.00001 and fraction.max()<=1.00001
    label=np.zeros(x.shape,np.int16)
    elevation=np.zeros_like(x)
    colour=np.zeros_like(x)
    riser=np.zeros_like(label)
    frontward=hasattr(steps,'ENDS')
    for i,(edge,d) in enumerate(steps.STAIRS,start=1):
        tx,ty=x-dx*(d+z),y-dy*(d+z)
        q=ty-steps.SKEW*(tx-.9)
        open_ray=(label==0)&(riser==0)&(incidence>.001)&(np.abs(path['residue'])<.002)
        if frontward:
            left,right=steps.ENDS[i-1]
            inside=open_ray&(tx>left)&(tx<right)&(q>=edge)&(q<steps.BACK[i-1])
            v=q-edge
            # A ray which passes in front of this tread can hit its riser
            # before it reaches the next one. Intersect the actual sloping
            # plan edge, excluding the side flanks and the 14 mm bevel.
            progress=steps.SKEW*dx-dy
            beyond=-v/np.maximum(progress,1.e-10)
            xx=tx-dx*beyond
            face=open_ray&~inside&(progress>0)&(beyond>.014)&(xx>left)&(xx<right)
            face&=d+beyond<steps.DEPTH_BELOW[i-1]
            riser[face]=i
        else:
            inside=open_ray&(tx>.9)&(tx<5.)&(ty>1.)&(q<edge)
            if i>1:
                inside&=q>=steps.STAIRS[i-2][0]
            v=edge-q
        label[inside]=i
        elevation[inside]=q[inside]
        stroke=(v>.032)&(v<.215)
        if steps is shoal or frontward:
            stroke|=(v>.337)&(v<.408)
        colour[stroke&inside]=i
    band=colour>0
    assert np.all((x[band]>-.45)&(x[band]<6.52)&(y[band]>.3)&(y[band]<9.25))
    return dict(band=colour,q=elevation,level=label,power=fraction,back=incidence<0,riser=riser)


def measure(reference,candidate,steps=shoal):
    rows=[]
    for j in range(1,len(steps.STAIRS)+1):
        main=reference['band']==j
        both=(candidate['band']==j)&main
        hit=(reference['level']==j)&(candidate['level']==j)
        sel=(reference['level']==j)
        common=candidate['power'][sel]
        n=main.sum()
        assert n and hit.any()
        face=(reference['riser']==j)
        first=int(face.sum())
        repeats=int((face&(candidate['riser']==j)).sum())
        rows.append(dict(n=int(n),stay=float(both.sum()/n),riser=first,returnToFace=repeats,
                         power=float(candidate['power'][both].sum()/n),
                         fractionBelowHalf=float((common<.5).mean()),
                         invalid=float(candidate['back'][sel].mean()),
                         intoSameStep=float(hit.sum()/sel.sum()),projected=float(reference['power'][main].mean()),
                         offset95=float(np.percentile(np.abs(candidate['q'][hit]-reference['q'][hit]),95))))
    return rows


def plate(dest,ref,test):
    base=np.array([.094,.156,.243])
    tile=np.array([.061,.473,.79])
    stone=np.array([.975,.91,.704])
    a=np.where((test['band']>0)[:,:,None],tile,stone)
    strength=np.where(test['level']>0,test['power'],0.)[:,:,None]
    rgb=(strength*a+(1-strength)*base)
    upright=test['riser']>0
    rgb[upright]=(.089,.223,.326)+test['power'][upright,None]*np.array([.093,.138,.182])
    lost=(ref['band']>0)&(test['band']!=ref['band'])
    rgb[lost]=.5*rgb[lost]+np.array([.5,.1,0.])
    Image.fromarray((rgb*255).astype('uint8')).save(dest)


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--width',type=int,default=1280)
    p.add_argument('--turned',action='store_true')
    p.add_argument('--views',choices=['inlet','shelf'],nargs='+',default=['inlet','shelf'])
    p.add_argument('--profiles',choices=P.PROFILES,nargs='+',default=['inlet','still','lee','curl','quiet'])
    a=p.parse_args()
    a.dest.mkdir(exist_ok=True,parents=True)
    shelf=shoal
    if a.turned:
        from ..water import turned as shelf
    for view in a.views:
        w=a.width
        q=surface(view,w)
        ref=classify(q,(),shelf)
        variants={}
        info=dict(views=expose.VIEWS[view],width=w,waves=water.SWELL,stairs=shelf.STAIRS,
                  skew=shelf.SKEW,layout=P.footprint(shelf),pitch_m=P.PITCH,versions=variants,
                  residual=float(np.max(np.abs(q['residue']))))
        print(view,'max residual',np.max(np.abs(q['residue'])),flush=True)
        for name in ['broad',*a.profiles]:
            bank=() if name=='broad' else P.PROFILES[name]
            b=classify(q,bank,shelf)
            stats=measure(ref,b,shelf)
            plate(a.dest/(view+'-'+name+'.png'),ref,b)
            variants[name]=dict(levels=stats,spectrum=bank)
            print(name,'remaining',*[round(x['stay'],3) for x in stats],
                  'under 50%',*[round(x['fractionBelowHalf'],3) for x in stats],flush=True)
        (a.dest/(view+'.json')).write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
