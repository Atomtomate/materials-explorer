"""Would a silvered sawtooth surface behind the lower seal see the exposed heel?

This is a discarded geometry study. No scene changes or lighting prediction.
"""
import argparse
import json
from pathlib import Path
import numpy as np
if __package__:
    from . import heel_trace as heel
else:
    import heel_trace as heel
pk=heel.pk

PROFILE=np.array([[30.4,0],[31.65,.72],[32.6,1.55],[33.23,2.7],[33.32,3.65],[33.08,4.6],[32.59,5.25],[32.13,6.1],[32,7.8],[32,9],[32,207.8]],float)



def arrivals(rec):
    """Reuse the direct and once-guided rays before the floor treatment."""
    f=pk.fields(rec,8)
    dark=(f['b']>=pk.D)&(f['b']<.9)
    cast,_=pk.camera(rec)
    p,d=pk.through_wall(*cast(f['X'][dark],f['Y'][dark]))
    a,n,_=pk.cross(p,d,pk.RADIUS,-1,pk.CENTER,False)
    r=d-2*pk.dot(d,n)*n
    direct,side,w,n=heel.step(a,r,True)
    g=pk.bend(r,-n,pk.OIL/pk.GLASS)
    outer,n,_=pk.cross(w,g,32,1)
    straight=(outer[:,2]>=1287)&(outer[:,2]<=1485.8)
    trapped=~np.isfinite(pk.bend(g,-n,pk.GLASS)[:,0])
    bounced=g-2*pk.dot(g,n)*n
    q,n,_=pk.cross(outer,bounced,28,-1)
    inward=pk.bend(bounced,n,pk.GLASS/pk.OIL)
    returned=heel.step(q,inward,False)[0]&side&straight&trapped
    ok=direct|returned
    u,v=np.where(direct[:,None],a,q)[ok],np.where(direct[:,None],r,inward)[ok]
    dist=(heel.BOTTOM-u[:,2:])/v[:,2:]
    return (u+dist*v-pk.AXIS),v


def glass(p,d):
    """Intersect the revolved foot and interpolate adjacent meridian tangents."""
    q=p.copy()
    q[:,2]-=1278
    alpha=np.arctan2(*np.diff(PROFILE,axis=0).T)
    best=np.ones(len(q))*np.inf
    beta=np.full(len(q),np.nan)
    for k,((r,z),(r2,z2)) in enumerate(zip(PROFILE[:-1],PROFILE[1:])):
        slope=(r2-r)/(z2-z)
        R=r+slope*(q[:,2]-z)
        A=np.sum(d[:,:2]**2,axis=1)-(slope*d[:,2])**2
        B=np.sum(q[:,:2]*d[:,:2],axis=1)-R*slope*d[:,2]
        C=np.sum(q[:,:2]**2,axis=1)-R**2
        root=B**2-A*C
        with np.errstate(divide='ignore',invalid='ignore'):
            t=(-B+np.sqrt(np.where(root>=0,root,np.nan)))/A
        h=q[:,2]+d[:,2]*t
        inside=(t>0)&(t<best)&(h>=z)&(h<=z2)
        best[inside]=t[inside]
        low=alpha[k] if k==0 or abs(alpha[k-1]-alpha[k])>.64 else .5*(alpha[k]+alpha[k-1])
        hi=alpha[k] if k+1==len(alpha) or abs(alpha[k+1]-alpha[k])>.64 else .5*(alpha[k]+alpha[k+1])
        beta[inside]=low+(hi-low)*(h[inside]-z)/(z2-z)
    out=p+np.where(np.isfinite(best),best,np.nan)[:,None]*d
    l=pk.unit(out*[1,1,0])
    N=l*np.cos(beta[:,None])
    N[:,2]=-np.sin(beta)
    return out,pk.bend(d,-N,pk.GLASS)


def capture(p,d,phi):
    theta=np.radians(phi)
    N=np.array([0.,np.sin(theta),np.cos(theta)])
    out=d-2*pk.dot(d,N)*N
    p2,n,t=pk.cross(p,out,28,1,np.zeros(3))
    valid=(out[:,2]>0)&(p2[:,2]<1421)
    e=pk.bend(out,-n,pk.OIL/pk.GLASS)
    q,v=glass(p2,e)
    lamp,_,_=pk.cross(q,v,35.5,1,np.zeros(3))
    angle=np.degrees(np.arctan2(lamp[:,0],lamp[:,1]))
    z=lamp[:,2]-1278
    cover,_,_=pk.cross(q,v,34.55,1,np.zeros(3))
    a=np.degrees(np.arctan2(cover[:,0],cover[:,1]))
    h=cover[:,2]-1278
    unlit=(abs(a)<50)&(h>=9+2.55*np.cos(np.pi*a/50))&(h<=212)
    ok=valid&(np.abs(angle)<51)&(z>=2)&(z<=211)
    bare=ok&~unlit
    # Estimate the fraction of a groove open to the returning ray. For a
    # position u pitched down from the leading edge and outgoing slope m,
    # its rise to the next ridge is m*(1-u). It must clear u*tan(theta).
    slope=np.divide(out[:,2],out[:,1],where=out[:,1]>0,out=np.zeros(len(out)))
    open_share=np.where(slope>0,slope/(slope+np.tan(theta)),1.)
    return dict(tilt_deg=phi,toArc_px=ok.sum()/64,toHeel_px=bare.sum()/64,
                afterPitch_px=open_share[bare].sum()/64,
                occludedShare=1-float(open_share[bare].mean()))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arc',type=Path)
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    result={}
    for view in ('front','left'):
        rec=json.loads((args.arc/('night-'+view+'-arc.json')).read_text(encoding="utf-8"))
        p,d=arrivals(rec)
        result[view]=dict(sealArea_px=len(p)/64,
                          sweep=[capture(p,d,phi) for phi in (24,28,32,36,40)])
    text=json.dumps(result,indent=2,default=float,allow_nan=False)
    print(text)
    if args.save:
        args.save.mkdir(exist_ok=True,parents=True)
        (args.save/'groove.json').write_text(text+'\n',encoding="utf-8")


if __name__=='__main__':
    main()
