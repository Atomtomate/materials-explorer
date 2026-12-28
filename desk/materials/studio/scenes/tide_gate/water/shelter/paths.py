"""Camera-to-water and first reflected leg, independent of the Cycles transport.

Coordinates in metres. Arrays use world XYZ, with the three components last.
Reads the exact model-9 mesh exported by harbour.py and the frozen harmonics.
"""
from pathlib import Path
import json
import math
import numpy as np

HERE=Path(__file__).resolve().parent
SCRATCH=Path("D:/Constellate-render-cache/TideGate/water/shelter")
SENSOR=36.
HALF=(512.,288.)
F=1024.*32/SENSOR
EYE=np.array((0.,-3.4,1.64))
DEPTH=np.array((.14,.35,.61,.93))
Q=np.array((8.38,7.23,6.26,5.35))
DROP=np.array((.35,.61,.93,1.30))
SKEW=-1.02


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path,data):
    def plain(v):
        return v.tolist() if isinstance(v,np.ndarray) else v.item()
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,default=plain,allow_nan=False)+'\n',
                    encoding="utf-8")


def dot(a,b):
    return np.einsum("...i,...i->...",a,b)


def unit(a):
    return a/np.sqrt(dot(a,a))[...,None]


def vec(*args):
    return np.stack(np.broadcast_arrays(*args),axis=-1)


FORWARD=unit(np.array((0.,1.,.012)))
RIGHT=np.array((1.,0.,0.))
UP=np.cross(RIGHT,FORWARD)


def pixel_ray(u,v):
    return unit(F*FORWARD+(u-512.)[...,None]*RIGHT+(288.-v)[...,None]*UP)


def project(p):
    d=p-EYE
    k=F/dot(d,FORWARD)
    return 512.+k*d[...,0],288.-k*dot(d,UP)


def normal_basis(n):
    a=unit(np.cross(np.ones(3),n))
    return a,np.cross(n,a)


def fresnel(c,n=1.333):
    c=np.clip(c,0.,1.)
    t=np.sqrt(1.-(1.-c*c)/n**2)
    return .5*(((c-n*t)/(c+n*t))**2+((t-n*c)/(t+n*c))**2)


def flat_project(x,j,v,d):
    y=Q[j]+SKEW*(x-.9)+v
    dx=x-EYE[0]
    dy=y-EYE[1]
    R=np.hypot(dx,dy)
    t=R.copy()
    f=1.333**2*EYE[2]**2
    g=1.333**2-1.
    for _ in range(6):
        b=np.sqrt(f+g*t*t)
        t-=(t+d*t/b-R)/(1.+d*f/b**3)
    return project(vec(EYE[0]+dx*t/R,EYE[1]+dy*t/R,0.))


def points():
    """Exact flat-water pixel centres corresponding to smalt_meter.cjs."""
    x=np.arange(758,938)
    rows=[]
    for j,d in enumerate(DEPTH):
        parts=[]
        for v,h in ((.52,d),(.123,d-.008),(.003,.5*(d+DROP[j]))):
            lo=np.full(len(x),.90)
            hi=np.full(len(x),5.)
            for _ in range(38):
                m=.5*(lo+hi)
                left=flat_project(m,j,v,h)[0]<x+.5
                lo,hi=np.where(left,m,lo),np.where(left,hi,m)
            u,y=flat_project(lo,j,v,h)
            assert np.max(np.abs(u-x-.5))<1.e-6
            parts.append(np.floor(y).astype(int))
        rows.append(parts)
    z=np.asarray(rows)
    return np.broadcast_to(x,z.shape),z


def strip_mask():
    """Encode the 2160 centre tracks with one row either side, retaining overlaps."""
    u,v=points()
    return np.broadcast_to(u[...,None],(*u.shape,3)),v[...,None]+np.arange(-1,2)


def filter_nodes(n):
    """Equal-probability quadrature for the held width-1.5 Blackman-Harris filter."""
    t=np.linspace(-1.5,1.5,16385)
    x=t*math.tau/3.
    a=.35875+.48829*np.cos(x)+.14128*np.cos(2*x)+.01168*np.cos(3*x)
    w=np.cumsum(a)-.5*a
    return np.interp((np.arange(n)+.5)/n,w/a.sum(),t)


class Surface:
    def __init__(self,src=SCRATCH):
        self.stamp=info=read(src/'boundary.json')
        assert info['camera']==[[0,-3.4,1.64],[0,15,1.8608],32]
        assert info['shape']==[1024,576] and info['water']['seconds']==0.
        assert info['focus']['spectrum']=='quiet'
        assert info['spec']['sampling']=='BLACKMAN_HARRIS' and info['spec']['width']==1.5
        bank=info['focus']['harmonics']
        assert len(bank)==26
        # The first five harmonics are already in the mesh.
        self.short=[(a,math.tau*math.sin(az)/l,math.tau*math.cos(az)/l,ph)
                    for a,l,az,ph in bank[5:]]
        self.filter_width=info['spec']['bump']['Filter Width']
        self.rough=info['spec']['roughness']
        m=np.load(src/'boundary.npz')
        xyz=m['xyz'].astype(float)
        ns=m['normals'].astype(float)
        top=xyz[:,2]>-.1
        self.xs=np.unique(xyz[top,0])
        self.ys=np.unique(xyz[top,1])
        nx=len(self.xs)
        ny=len(self.ys)
        assert np.all(top[:nx*ny])
        self.z=xyz[top,2].reshape(ny,nx)
        self.n=ns[top].reshape(ny,nx,3)
        tris=m['triangles'][:2*(ny-1)*(nx-1)]
        assert (np.diff(tris[::2],axis=1)==(1,nx)).all()
        assert (np.diff(tris[1::2],axis=1)==(nx+1,-1)).all()

    def mesh(self,x,y,normals=False):
        """Barycentric reconstruction of the actual triangles, including tilted quads."""
        i=np.searchsorted(self.xs,x)-1
        j=np.searchsorted(self.ys,y)-1
        dx=self.xs[i+1]-self.xs[i]
        dy=self.ys[j+1]-self.ys[j]
        a=(x-self.xs[i])/dx
        b=(y-self.ys[j])/dy
        lower=a>=b
        z00,z11=self.z[j,i],self.z[j+1,i+1]
        z10,z01=self.z[j,i+1],self.z[j+1,i]
        gx=np.where(lower,z10-z00,z11-z01)/dx
        gy=np.where(lower,z11-z10,z01-z00)/dy
        level=z00+gx*dx*a+gy*dy*b
        if not normals:
            return level,gx,gy
        n=self.n[j,i]*(1-np.maximum(a,b))[...,None]+self.n[j+1,i+1]*np.minimum(a,b)[...,None]
        n+=self.n[j+~lower,i+lower]*np.abs(a-b)[...,None]
        return level,unit(n),unit(vec(-gx,-gy,1.))

    def cross(self,direction):
        ratio=direction[...,:2]/-direction[...,2:3]
        a,b=ratio[...,0],ratio[...,1]
        distance=np.full_like(a,EYE[2])
        for _ in range(6):
            z,gx,gy=self.mesh(EYE[0]+a*distance,EYE[1]+b*distance)
            residual=EYE[2]-distance-z
            distance+=residual/np.maximum(.17,1.+gx*a+gy*b)
            distance=np.clip(distance,1.599,1.681)
        x=EYE[0]+a*distance
        y=EYE[1]+b*distance
        z,n,ng=self.mesh(x,y,True)
        assert np.max(np.abs(EYE[2]-distance-z))<2.e-6
        return vec(x,y,z),n,ng

    def perturb(self,p,n,ng,mode):
        if mode=='mesh':
            return n
        a,b=normal_basis(ng)
        # Camera cone transfer and the held material's Filter Width. Use a
        # gradient limit as a second check on finite-difference filtering.
        eps=np.linalg.norm(p-EYE,axis=-1)*self.filter_width/F
        da=np.zeros_like(eps)
        db=np.zeros_like(eps)
        for amp,kx,ky,w in self.short:
            angle=kx*p[...,0]+ky*p[...,1]+w
            ka=kx*a[...,0]+ky*a[...,1]
            kb=kx*b[...,0]+ky*b[...,1]
            if mode=='gradient':
                z=amp*np.cos(angle)
                da+=z*ka
                db+=z*kb
            else:
                value=np.sin(angle)
                da+=amp*(np.sin(angle+ka*eps)-value)/eps
                db+=amp*(np.sin(angle+kb*eps)-value)/eps
        grad=np.cross(b,n)*da[...,None]+np.cross(n,a)*db[...,None]
        tilt=unit(n-grad/dot(ng,n)[...,None])
        def soften(x):
            q=np.clip(x,0.,1.)
            return q*q*(3.-2.*q)
        # Same full-strength rectangle and rolloff as focusing.fine.
        x,y=p[...,0],p[...,1]
        zone=soften((x+1.28)/.83)*soften((7.35-x)/.83)*soften((y+1.)/1.3)*soften((10.55-y)/1.3)
        return unit(n+zone[...,None]*(tilt-n))

    def sample(self,u,v,mode='quiet',rng=None):
        d=pixel_ray(u,v)
        p,smooth,ng=self.cross(d)
        n=self.perturb(p,smooth,ng,mode)
        if rng is not None:
            # A roughness sensitivity check, not a reconstruction of path RNG.
            a,b=normal_basis(n)
            t=rng.random(u.shape)
            m=self.rough**2*np.sqrt(t/(1.-t))
            ang=rng.random(u.shape)*math.tau
            n=unit(n+(m*np.cos(ang))[...,None]*a+(m*np.sin(ang))[...,None]*b)
        c=-dot(d,n)
        r=d+2.*c[...,None]*n
        reflectance=fresnel(c)
        return p,n,r,reflectance,d,ng


def escape(p,r,margin=0.):
    """First global Y where the reflected ray can be outside each camera edge."""
    def first(normal):
        dist=dot(EYE-p,normal)
        rate=dot(r,normal)
        assert np.min(dist)>-1.e-5
        t=np.divide(dist,rate,out=np.full_like(rate,np.inf),where=rate>0.)
        return p[...,1]+t*r[...,1]
    side=(HALF[0]+margin)/F
    up=(HALF[1]+margin)/F
    return first(RIGHT-side*FORWARD),first(UP-up*FORWARD)


def strips(surface,sub=4,mode='quiet',rough=False):
    """Return one row per ray, with columns for level, feature and image coordinates."""
    u,v=strip_mask()
    u,v=u.ravel(),v.ravel()
    j,k=np.indices((4,3))
    j=np.repeat(j.ravel(),540)
    k=np.repeat(k.ravel(),540)
    rng=np.random.default_rng(479) if rough else None
    samples=[]
    for dy in filter_nodes(sub):
        for dx in filter_nodes(sub):
            p,n,r,w,d,g=surface.sample(u+.5+dx,v+.5+dy,mode,rng)
            samples.append(np.column_stack((u,v,j,k,p,n,r,w,dot(r,g))))
    return np.vstack(samples)


def test(src=SCRATCH):
    surface=Surface(src)
    for mode in ('mesh','quiet','gradient'):
        rows=strips(surface,4,mode)
        p,r,w=rows[:,4:7],rows[:,10:13],rows[:,13]
        a,b=escape(p,r)
        print(mode,len(w),'F',np.mean(w),'r.y min',np.min(r[:,1]),
              'tilt',np.percentile(np.degrees(np.arccos(rows[:,9])),[50,90,99]))
        for y in (10,20,40,65,100,150,300,np.inf):
            print(y,*[round(x,4) for x in (np.mean(a<y),np.mean(b<y),
                  np.sum(w[a<y])/w.sum(),np.sum(w[b<y])/w.sum())])


if __name__=="__main__":
    test()
