"""Camera-side ray checks on the frozen model-13 mesh. No Blender imports."""
from pathlib import Path
import math
import sys
import hashlib
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = Path('D:/Constellate-render-cache/TideGate/water/lee')
MODEL = ROOT/'model-13'
BORDER = [548,380,1024,576]
sys.path.insert(0,str(HERE.parent/'shelter'))
from paths import (EYE,F,Q,SKEW,DEPTH,DROP,Surface as Reference,read,dump,
        strip_mask,points,unit,vec,dot,pixel_ray,normal_basis,fresnel,filter_nodes)
from measure import digest,exr,luminance,masked,separation,sliding
import bound
import directional as lee

PARTS = ('top','face','rim','line')
LABELS = [k+str(j) for k in PARTS for j in range(1,5)]


def smooth(x,a,b):
    f=np.clip((x-a)/(b-a),0.,1.)
    return f*f*(3.-2.*f)


def band(x,ramps):
    a,b,c,d=ramps
    return smooth(x,a,b)*smooth(x,d,c)


def upper(x,y):
    return band(x,bound.X)*band(y+lee.SKEW*(x-.9),bound.Q)


def shadow(x,y,kx,ky):
    params=lee.setting(kx,ky)
    if params is None:
        return 0.
    rate,sine,length=params
    into=lee.FRONT-y-lee.SKEW*(x-.9)
    dist=into/rate
    a=rate*(x-lee.WEST)+sine*into
    b=(lee.EAST-lee.WEST)*rate-a
    w=np.sqrt(.5*length*np.maximum(length,dist))
    reach=smooth(dist,0.,lee.NEAR)*smooth(dist,*lee.FAR[::-1])
    return reach*smooth(a,-w,w)*smooth(b,-w,w)


def gain(mode,x,y,kx,ky):
    if mode=='directional':
        return 1.-(1.-lee.RESIDUAL)*shadow(x,y,kx,ky)
    if mode=='bound':
        return 1.-upper(x,y)
    if mode=='quiet':
        return 1.
    if mode=='mesh':
        return 0.
    if isinstance(mode,(int,float)):
        return 1.-(1.-mode)*upper(x,y)
    from pocket import gain_numpy
    return gain_numpy(mode,x,y,kx,ky)


class Profile(Reference):
    """Fixed broad triangles and smooth normals. Vary only the short clock."""
    def __init__(self,src=ROOT):
        super().__init__(src)
        r=self.stamp
        m=np.load(src/'boundary.npz')
        assert hashlib.sha256(b''.join(m[k].tobytes() for k in
            ('xyz','normals','triangles'))).hexdigest()==r['spec']['tide']
        assert r['water']['mode']=='turned' and r['water']['smalt']
        assert r['focus']['mode']=='ripple' and r['water']['ior']==1.333
        self.energy=np.array([.5*a*a*(kx*kx+ky*ky) for a,kx,ky,_ in self.short])
        assert abs(self.energy.sum()-.064**2)<1.e-10
        assert np.allclose(r['water']['treads_m'],DEPTH)
        assert np.allclose(r['water']['back'],[9.28,8.38,7.23,6.26])

    def sample(self,u,v):
        d=pixel_ray(u,v)
        p,n,g=self.cross(d)
        return Hits(self,p,n,g,d)


class Hits:
    def __init__(self,water,p,n,g,d):
        self.water=water
        self.p,self.n,self.g,self.d=p,n,g,d
        self.x,self.y=p[...,0],p[...,1]
        self.q=self.y+lee.SKEW*(self.x-.9)
        self.a,self.b=normal_basis(g)
        self.eps=np.linalg.norm(p-EYE,axis=-1)*water.filter_width/F
        self.island=(self.x>=-.45)&(self.x<=6.52)&(self.y>=.3)&(self.y<=8.25)
        self.grazing=(self.d[...,2]>-.1)

    def tangents(self,mode='quiet',dt=0.):
        x,y,a,b,eps=self.x,self.y,self.a,self.b,self.eps
        da=np.zeros_like(x)
        db=np.zeros_like(y)
        spatial=mode not in ('bound','quiet','mesh','pocket') and isinstance(mode,str)
        if spatial:
            xa,ya=x+eps*a[...,0],y+eps*a[...,1]
            xb,yb=x+eps*b[...,0],y+eps*b[...,1]
        for amp,kx,ky,phase in self.water.short:
            angle=kx*x+ky*y+phase+dt*math.sqrt(9.81*math.hypot(kx,ky))
            ka=kx*a[...,0]+ky*a[...,1]
            kb=kx*b[...,0]+ky*b[...,1]
            base=np.sin(angle)
            ah=np.sin(angle+ka*eps)
            bh=np.sin(angle+kb*eps)
            if spatial:
                base=base*gain(mode,x,y,kx,ky)
                ah=ah*gain(mode,xa,ya,kx,ky)
                bh=bh*gain(mode,xb,yb,kx,ky)
            da+=amp*(ah-base)/eps
            db+=amp*(bh-base)/eps
        return da,db

    def normal(self,mode='quiet',dt=0.,reuse=None):
        if mode=='mesh':
            return self.n
        a,b=self.tangents(mode,dt) if reuse is None else reuse
        grad=np.cross(self.b,self.n)*a[...,None]+np.cross(self.n,self.a)*b[...,None]
        tilt=unit(self.n-grad/dot(self.g,self.n)[...,None])
        if mode in ('bound','pocket') or isinstance(mode,(int,float)):
            f=gain(mode,self.x,self.y,0.,1.)
            tilt=unit(self.n+f[...,None]*(tilt-self.n))
        return tilt

    def slope(self,mode):
        total=0.
        for (_,kx,ky,_),weight in zip(self.water.short,self.water.energy):
            total=total+weight*np.square(gain(mode,self.x,self.y,kx,ky))
        return np.sqrt(np.broadcast_to(total,self.x.shape))

    def refract(self,n):
        c=-dot(self.d,n)
        eta=1./self.water.stamp['water']['ior']
        ct=np.sqrt(1.-eta*eta*(1.-c*c))
        t=eta*self.d+(eta*c-ct)[...,None]*n
        tx=t[...,0]/-t[...,2]
        ty=t[...,1]/-t[...,2]
        return tx,ty,1.-fresnel(c),c

    def classify(self,n):
        """First intersection with ideal stone, face, cobalt lip or secondary blue strip.

        The cap stones have 4 mm side joints. Ignore their small bevels, weed,
        inlay, narrow tessera joints and the side returns of each course.
        """
        tx,ty,through,c=self.refract(n)
        speed=ty-SKEW*tx
        result=np.zeros_like(c,dtype=np.int8)
        depth=np.full_like(c,np.inf)
        geo=self.water.stamp['water']
        for j,(edge,d) in enumerate(geo['stairs']):
            left,right=geo['ends'][j]
            def box(v0,v1,top,bottom,tag,side):
                h=top+self.p[...,2]
                face=(edge+v0-self.q)/np.maximum(.00001,speed)
                first=np.maximum(face,h)
                end=self.q+first*speed
                X=self.x+first*tx
                use=(speed>0.)&(c>0.)&(first<depth)&(first<bottom+self.p[...,2])&(
                    X>left+.004)&(X<right-.004)&(end<edge+v1)
                result[use]=np.where((face>h)[use],side+j,tag+j)
                depth[use]=first[use]
            box(.003,geo['back'][j]-edge-.003,d,DROP[j],1,5)
            box(.032,.215,d-.008,d+.012,9,9)
            box(.337,.408,d-.005,d+.017,13,13)
        result[~self.island]=0
        return result,through,tx,ty

    def compare(self,truth,variant,where=None):
        old,A,tx,ty=truth
        new,B,ux,uy=variant
        valid=(old>0) if where is None else (where&(old>0))
        w=old[valid]
        n=new[valid]
        hist=np.bincount(w,minlength=17)[1:]
        hit=np.bincount(w[n==w],minlength=17)[1:]
        same=(w-1)%4==(n-1)%4
        tread=np.bincount((w[(n>0)&same]-1)%4,minlength=4)
        counts=np.bincount((w-1)%4,minlength=4)
        drift=(uy-ty)-SKEW*(ux-tx)
        displ=[]
        for i,k in enumerate(DEPTH):
            use=valid&(((old-1)%4)==i)
            distance=(k+self.p[...,2])*drift
            displ.append(np.percentile(np.abs(distance[use]),[50,95]))
        return dict(total=len(w),original=hist,hits=hit,
          share=hit/np.maximum(hist,1),sameLevel=tread/np.maximum(counts,1),
          offsetQ_m=displ,meanThrough=B[valid].mean(),meanAbsThroughChange=np.abs(B[valid]-A[valid]).mean(),
          transition=np.bincount((w.astype(int)-1)*17+n,minlength=16*17).reshape(16,17))


def trace_extent(w,x,y):
    """Direct k-ray intercept with the front, upper course and curved return."""
    q=y+lee.SKEW*(x-.9)
    # The frozen source uses an 8-segment curve after the square landing.
    sections=[]
    for a,b0,b1,span,h in ((0.,0.,1.9,2.94,.122),(.17,1.9,3.54,2.94,.278)):
        sections.append((b0,b1,4.33+.291*b0,.291,a,span,h))
    for j in range(8):
        start=j*.945
        left=4.33+.291*3.54+.328*start+.013*start**2
        sections.append((3.54+start,3.54+start+.945,left,.328+.013*(2*start+.945),.81,2.94,.278))
    def segment(v0,dv,lo,hi):
        if abs(dv)<1.e-10:
            valid=(v0>=lo)&(v0<=hi)
            return np.where(valid,-np.inf,np.inf),np.where(valid,np.inf,-np.inf)
        a,b=(lo-v0)/dv,(hi-v0)/dv
        return np.minimum(a,b),np.maximum(a,b)
    cuts=[10,15,20,50,1.e6]
    totals=np.zeros((len(cuts),)+q.shape)
    front=np.zeros_like(q)
    slopes=np.zeros_like(q)
    for (_,kx,ky,_),power in zip(w.short,w.energy):
        k=math.hypot(kx,ky)
        dx=kx/k
        dq=(ky+lee.SKEW*kx)/k
        r0=q-lee.FRONT
        distances=np.full_like(x,np.inf)
        for start,end,tip,dxdr,a,b,h in sections:
            lo,hi=segment(r0,dq,start,end)
            l,r=segment(x-tip-(r0-start)*dxdr,dx-dq*dxdr,a,b)
            first=np.maximum(0.,np.maximum(lo,l))
            occluded=np.minimum(hi,r)>=first
            distances=np.minimum(distances,np.where(occluded,first/h,np.inf))
        if dq>0.:
            hit=x-r0*dx/dq
            front+=power*((hit>=lee.WEST)&(hit<=lee.EAST)&(r0<=0.))
        for i,factor in enumerate(cuts):
            totals[i]+=power*(distances<factor)
        slopes+=power*np.square(gain('directional',x,y,kx,ky))
    return dict(heightLimits=cuts,footprintFraction=totals/w.energy.sum(),
                frontFraction=front/w.energy.sum(),directionalRMS=np.sqrt(slopes))
