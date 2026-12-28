"""Audit interpolation of a compact press-tool mesh without loading Blender."""
from pathlib import Path
import argparse
import json
import numpy as np


def stations():
    """Concentrate samples around the paired milled recesses and grips."""
    a=(0.,2.5,5.,7.5,9.)+tuple(10.5+.9375*i for i in range(17))+(28.,31.,35.,40.,45.,47.,49.,50.)
    q=(0.,.09,.135,.18,.225,.26,.28)+tuple(1/3+.047*(i/8-1) for i in range(17))
    q+=(.39,.415,.445,.475,.505,.53)+tuple(.55+.025*i for i in range(18))+(1.,)
    return tuple(-v for v in reversed(a[1:]))+a,q


def profile(a,q,shift):
    t=np.clip((q-.55)/.45,0.,1.)
    shoulder=1.46*t*t*(3-2*t)
    bulge=.40*np.maximum(0.,1-((a-shift)/23.)**2-((q-.41)/.54)**2)**2
    seat=np.maximum(0.,1-((abs(a)-18.)/7.5)**2-((q-1/3)/.047)**2)**2
    return (.315+shoulder+bulge)*(1-.78*seat)


def weights(d):
    core=np.minimum(d,.6)
    T=1/(1+8*core)
    survival=np.exp(-1.55*(d-core))
    return np.array([survival*T,survival*(1-T)])


def assess(span,shift,compact,n=120000):
    rng=np.random.default_rng(1827)
    if compact:
        A,V=map(np.asarray,stations())
    else:
        A,V=np.linspace(-50,50,81),np.linspace(0,1,97)
    bottom=(9+2.55*np.cos(np.pi*A/50.))/span
    top=1-1/span
    Z=np.broadcast_to(V[None,:],(len(A),len(V))).copy()
    if compact:
        Z[:,0],Z[:,-1]=bottom,top
    else:
        Z=bottom[:,None]+(top-bottom[:,None])*Z
    val=profile(A[:,None],Z,shift)
    # Use the same positions on either grid and omit only the scalloped lower
    # edge. This checks interpolated thickness, independently of camera paths.
    a=rng.uniform(-50,50,n)
    q=rng.uniform(12/span,top,n)
    truth=profile(a,q,shift)
    i=np.searchsorted(A,a)-1
    t=(a-A[i])/(A[i+1]-A[i])
    z0=Z[i,0]*(1-t)+Z[i+1,0]*t
    if compact:
        j=np.searchsorted(V,q)-1
        H=np.where(j>0,V[j],z0)
        K=np.minimum(top,V[j+1])
    else:
        j=np.searchsorted(V,(q-z0)/(top-z0))-1
        H=z0+(top-z0)*V[j]
        K=z0+(top-z0)*V[j+1]
    # At the two end rows a quad can be trapezoidal in (angle,height).
    # Barycentric weights use each endpoint height independently.
    assert (j>=0).all() and (j<len(V)-1).all()
    assert (H<=q).all() and (q<=K).all()
    left0,right0=Z[i,j],Z[i+1,j]
    left1,right1=Z[i,j+1],Z[i+1,j+1]
    def interpolate(flip):
        if flip:
            return solve(1-t,right0,left0,right1,left1,
                         val[i+1,j],val[i,j],val[i+1,j+1],val[i,j+1])
        return solve(t,left0,right0,left1,right1,
                     val[i,j],val[i+1,j],val[i,j+1],val[i+1,j+1])
    def solve(x,l0,r0,l1,r1,f00,f10,f01,f11):
        diagonal=(1-x)*l0+x*r1
        upper=(q-diagonal)/(l1-l0)
        lower=(diagonal-q)/(r1-r0)
        return np.where(q>=diagonal,(1-x-upper)*f00+upper*f01+x*f11,
                        (1-x)*f00+lower*f10+(x-lower)*f11)
    def summary(err):
        return dict(p95=np.percentile(err,95),p99=np.percentile(err,99),peak=err.max())
    faces=2*(len(A)-1)*(len(V)-1)+2*(len(A)+len(V)-2)
    item=dict(shape=[len(A),len(V)],faces=faces,positions=n)
    estimates=[interpolate(flip) for flip in (False,True)]
    delta=np.maximum.reduce([abs(approx-truth) for approx in estimates])
    w=np.maximum.reduce([abs(weights(approx)-weights(truth)) for approx in estimates])
    item.update(error_mm=summary(delta),weightError=summary(w.max(axis=0)))
    return item


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    out={name:dict(dense=assess(span,angle,False),compact=assess(span,angle,True))
         for name,span,angle in (('Oil',213,-9),('Aqua',181,0))}
    text=json.dumps(out,indent=2,default=float,allow_nan=False)
    print(text)
    if args.save:
        (args.save/'press.json').write_text(text+'\n',encoding="utf-8")


if __name__=='__main__':
    main()
