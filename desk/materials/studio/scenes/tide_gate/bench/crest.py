"""Direct line-of-sight through a travelling surface of sinusoidal waves.

The ray starts at the exact analytic surface, so launching it a fixed
distance above the crest could lose a grazing blocker. Bound the second
derivative of its clearance along the entire ray instead. This lets us skip
intervals which cannot contain a crossing. Uses NumPy and no render device.
"""
import numpy as np


def surface(x,y,harmonics):
    x,y=np.broadcast_arrays(np.asarray(x,dtype='d'),np.asarray(y,dtype='d'))
    z=np.zeros_like(x)
    fx=np.zeros_like(x)
    fy=np.zeros_like(x)
    for amplitude,kx,ky,w in harmonics:
        q=kx*x+ky*y+w
        f=amplitude*np.cos(q)
        z+=amplitude*np.sin(q)
        fx+=kx*f
        fy+=ky*f
    return z,fx,fy


def clear(x,y,shape,direction,harmonics,reverse=False):
    """Trace out from the interface into air or, after reflection of z, water.

    direction is always in the half-space with positive vertical component.
    The water case negates the surface and uses the real downward ray's XY.
    Treat tangency as a hit. Return a mask and audit counts.
    """
    s=-1. if reverse else 1.
    z,hx,hy=shape
    a,b,c=direction
    arrays=np.broadcast_arrays(x,y,z,hx,hy,a,b,c)
    original=arrays[0].shape
    x,y,z,hx,hy,a,b,c=[np.asarray(q,dtype='d').ravel() for q in arrays]
    assert np.all(c>0.) and np.all(np.isfinite(a+b+c+x+y+z+hx+hy))
    g=c-s*(hx*a+hy*b)
    exposed=g>0.
    info=dict(rays=x.size,back=int(np.count_nonzero(~exposed)),iterations=0,
              ambiguous=0,steps=0,hidden=0)
    amplitude=sum(abs(A) for A,*rest in harmonics)
    if not amplitude:
        return exposed.reshape(original),info
    limit=(amplitude-s*z)/c
    # h'' = -sum A (kx a + ky b)^2 sin(phase).
    M=np.zeros_like(x)
    slope=np.zeros_like(x)
    for A,kx,ky,_ in harmonics:
        k=np.abs(kx*a+ky*b)
        M+=abs(A)*k*k
        slope+=abs(A)*k
    M*=1.00000000001
    need=np.flatnonzero(exposed & (c<slope) & (2.*g<M*limit))
    t=np.zeros_like(x)
    t[need]=2.*g[need]/M[need]
    # At t with positive clearance f we may advance to the positive root
    # of f + g dt - M dt²/2. If the upper quadratic also crosses zero,
    # an obstruction is certain. Stop far above the highest possible crest.
    # A nearly tangent path occasionally needs more than 128 advances.
    # Preserve the same clearance bounds and flag anything still unresolved.
    for iteration in range(2048):
        if not need.size:
            break
        info['iterations']=iteration+1
        info['steps']+=need.size
        tt=t[need]
        aa,bb,cc,mm=a[need],b[need],c[need],M[need]
        depth,px,py=surface(x[need]+tt*aa,y[need]+tt*bb,harmonics)
        f=cc*tt+s*(z[need]-depth)
        d=cc-s*(px*aa+py*bb)
        hit=(f<0.)|((d<0.)&(d*d>2.*mm*f))
        exposed[need[hit]]=False
        info['hidden']+=int(hit.sum())
        ok=~hit
        need=need[ok]
        if not need.size:
            break
        m,q,r=mm[ok],d[ok],f[ok]
        root=np.sqrt(q*q+2.*m*r)
        step=(q+root)/m
        reverse_slope=q<0.
        step[reverse_slope]=2.*r[reverse_slope]/(root[reverse_slope]-q[reverse_slope])
        t[need]+=step
        need=need[t[need]<limit[need]]
    if need.size:
        info['ambiguous']=need.size
        exposed[need]=False
    assert np.count_nonzero(~exposed)==info['back']+info['hidden']+info['ambiguous']
    return exposed.reshape(original),info


def dense(positions,d,harmonics,reverse,count):
    """Reference check by explicit samples along each ray, in small batches."""
    x,y=positions
    sx,sy,sz=d
    lo=-1. if reverse else 1.
    z,hx,hy=surface(x,y,harmonics)
    length=(sum(abs(A) for A,*_ in harmonics)-lo*z)/sz
    samples=np.linspace(0.,1.,count+1)[None,1:]
    passed=sz>lo*(sx*hx+sy*hy)
    for start in range(0,len(x),64):
        sl=slice(start,start+64)
        xx,yy=x[sl,None],y[sl,None]
        rise=samples*length[sl,None]
        xx=xx+sx[sl,None]*rise
        yy=yy+sy[sl,None]*rise
        ray_z=lo*z[sl,None]+sz[sl,None]*rise
        for A,kx,ky,w in harmonics:
            ray_z-=lo*A*np.sin(kx*xx+ky*yy+w)
        passed[sl]&=(ray_z>=0.).all(axis=1)
    return passed


def check():
    from . import photons as P
    from ..water import module as water
    rng=np.random.default_rng(814)
    count=2048
    x,y=rng.uniform(-1.,7.,count),rng.uniform(1.,9.,count)
    for mode in ('quiet','inlet'):
        waves=list(P.waves(water.SWELL+P.PROFILES[mode]))
        s=surface(x,y,waves)
        for flipped in (False,True):
            d=P.sun(22.5,8.2,.65,x.shape,rng)
            quick,info=clear(x,y,s,d,waves,flipped)
            control=dense((x,y),d,waves,flipped,1024)
            assert not info['ambiguous'] and info['hidden']
            assert np.array_equal(quick,control),(np.count_nonzero(quick!=control),info)
            high=P.sun(38.,55.,.5,x.shape,rng)
            assert clear(x,y,s,high,waves,flipped)[0].all()
            print(mode,'inverted' if flipped else 'air',info)
    # A single sine. The trough sees a higher crest. The exposed peak
    # has a clear horizontal horizon in either direction.
    bank=[(.01,10.,0.,0.)]
    x=np.array([-.05*np.pi,.05*np.pi])
    d=(1.,0.,.04)
    assert clear(x,0.,surface(x,0.,bank),d,bank)[0].tolist()==[False,True]
    assert clear(x,0.,surface(x,0.,[]),d,[])[0].all()


if __name__=='__main__':
    check()
