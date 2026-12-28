"""Camera-conditioned Snell diagnostic. Offline only. No scene edits or shading."""
import argparse
import ast
import json
from math import asin,atan2,cos,degrees,sin,sqrt
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
# Ground the optical test in the actual T6 dimensions without importing bpy.
for node in ast.parse((HERE/'module.py').read_text(encoding="utf8")).body:
    if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id=='POCKETS':
        POCKETS=ast.literal_eval(node.value)
    if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Tuple) and node.targets[0].elts[0].id=='GLASS':
        GLASS,OIL,AQUA=ast.literal_eval(node.value)
P=max(POCKETS,key=lambda p:p[-1])
AXIS=np.array([247.,-290.,0.])
CENTER=AXIS+P[:3]
RADIUS=P[-1]
assert tuple(CENTER)==(256.,-293.,1341.) and RADIUS==6.
D=1/OIL


def dot(a,b):
    return (a*b).sum(axis=-1,keepdims=True)


def unit(x):
    return x/np.sqrt(dot(x,x))


def rot(i,t):
    m=np.eye(3)
    j,k=(i+1)%3,(i+2)%3
    m[j,j]=m[k,k]=cos(t)
    m[k,j],m[j,k]=sin(t),-sin(t)
    return m


def camera(info):
    tx,ty,tz=info['rotation']
    frame=rot(2,-atan2(.98,3.15))
    eye=frame@(np.array(info['eye'])*1000+[980,250,0])
    to_local=frame@rot(2,tz)@rot(1,ty)@rot(0,tx)
    W,H=info['gate']
    l,b=info['origin']
    cx,cy=W/2-l,info['size'][1]+b-H/2
    fl=info['lens']*W/36
    image=to_local.T@(np.array([247.,-290.,1421.])-eye)
    control=np.array([cx-fl*image[0]/image[2],cy+fl*image[1]/image[2]])
    err=np.linalg.norm(control-info['roi']['Oil']['centre'])
    assert err<.005,err
    def rays(x,y):
        d=np.stack((x-cx,cy-y,-fl*np.ones_like(x)),axis=-1)@to_local.T
        return np.broadcast_to(eye,d.shape),unit(d)
    return rays,err


def cross(p,d,r,sign,axis=AXIS,cylinder=True):
    # sign -1 for entry, +1 for exit. Return the outward-pointing normal.
    mask=np.array([1.,1.,0. if cylinder else 1.])
    q=(p-axis)*mask
    k=d*mask
    a=dot(k,k)
    b=dot(q,k)
    c=dot(q,q)-r*r
    det=b*b-a*c
    t=(-b+sign*np.sqrt(np.where(det>=0,det,np.nan)))/a
    at=p+d*t
    return at,unit((at-axis)*mask),t


def bend(d,n,eta):
    # n points toward the incident medium. A missing transmitted branch is NaN.
    c=-dot(d,n)
    k=1-eta*eta*(1-c*c)
    ctr=np.sqrt(np.where(k>=0,k,np.nan))
    return eta*d+(eta*c-ctr)*n


def through_wall(eye,d):
    a,n,_=cross(eye,d,32,-1)
    glass=bend(d,n,1/GLASS)
    b,n,_=cross(a,glass,28,-1)
    return b,bend(glass,n,GLASS/OIL)


def leave(p,d):
    """First exit only. Ignore multiply reflected paths and resolve other cavities."""
    a,n,t=cross(p,d,28,1)
    unblocked=(a[...,2]>=1278)&(a[...,2]<=1421)
    for dx,dy,z,r in POCKETS:
        if (dx,dy,z,r)==P:
            continue
        _,_,toward=cross(p,d,r,-1,AXIS+[dx,dy,z],False)
        unblocked&=~((toward[...,0]>0)&(toward[...,0]<t[...,0]))
    glass=bend(d,-n,OIL/GLASS)
    p2,n,_=cross(a,glass,32,1)
    air=bend(glass,-n,GLASS)
    lamp,_,_=cross(p2,air,35.5,1)
    cover,_,_=cross(p2,air,34.55,1)
    def angle(q):
        return np.degrees(np.arctan2(q[...,0]-247,q[...,1]+290))
    hit=unblocked&(np.abs(angle(lamp))<=51)&(lamp[...,2]>=1280)&(lamp[...,2]<=1489)
    return dict(theta=angle(cover),z=cover[...,2],point=p2,direction=air,lamp=hit,unblocked=unblocked,
                exits=unblocked&np.isfinite(air[...,0]))


def fields(info,factor=8):
    cast,err=camera(info)
    cx,cy={'front':(372,372),'left':(361,368),'right':(355,369)}[info['view']]
    # Wide enough for the entire image of the principal sphere and its rim.
    yy,xx=np.mgrid[-14*factor:14*factor,-19*factor:19*factor]
    X,Y=(xx+.5)/factor+cx,(yy+.5)/factor+cy
    eye,d=cast(X,Y)
    p,d=through_wall(eye,d)
    q=CENTER-p
    b=np.sqrt(np.maximum(0,dot(q,q)-dot(q,d)**2))[...,0]/RADIUS
    a,n,_=cross(p,d,RADIUS,-1,CENTER,False)
    r=d-2*dot(d,n)*n
    reflected=leave(a,r)
    g=bend(d,n,OIL)
    p2,n2,_=cross(a,g,RADIUS,1,CENTER,False)
    direct=leave(p2,bend(g,-n2,D))
    assert np.isfinite(g[...,0]).sum()==(b<D).sum()
    assert not direct['lamp'][b>=D].any()
    assert b[0].min()>1 and b[-1].min()>1 and b[:,0].min()>1 and b[:,-1].min()>1
    return dict(X=X,Y=Y,b=b,direct=direct,reflected=reflected,projectionError_px=err)


def calc(info,factor=8):
    field=fields(info,factor)
    X,Y,b=field['X'],field['Y'],field['b']
    hit=b<1
    direct=field['direct']
    reflected=field['reflected']
    out=dict(centre_px=[X.flat[b.argmin()],Y.flat[b.argmin()]],
             diameter_px=[np.ptp(X[hit])+1/factor,np.ptp(Y[hit])+1/factor],
             area_px=hit.sum()/factor**2,projectionError_px=field['projectionError_px'],
             tirFraction=(b[hit]>=D).mean(),
             directFraction=direct['lamp'][hit].mean(),
             tirToPanel=reflected['lamp'][hit&(b>=D)].mean(),bands={})
    for name,i,j in [('centre',0,.35),('shoulder',.35,D),('dark',D,.90),('outside',.90,1)]:
        area=(b>=i)&(b<j)
        out['bands'][name]=dict(pixels=area.sum()/factor**2,directToPanel=direct['lamp'][area].mean(),
                               reflectionExits=reflected['exits'][area].mean(),
                               reflectionToPanel=reflected['lamp'][area].mean())
    return out,field


def sphere(n):
    return dict(criticalDeg=degrees(asin(1/n)),tirImpact=1/n,parallelTIRFraction=1-1/n**2,
                centralReflectance=((n-1)/(n+1))**2,
                singleInternalForwardRing=(1+sqrt(1+8*n*n))/(4*n*n))


def pocket_sizes(info):
    """Image support of each separate ideal cavity at the inlet camera."""
    cast,_=camera(info)
    cx,cy=info['roi']['Oil']['centre']
    # One coarse location pass followed by a separate 8x grid per void.
    Y,X=np.mgrid[-2:210,-50:51]
    points,d=through_wall(*cast(cx+X,cy+Y))
    out=[]
    for dx,dy,z,r in POCKETS:
        centre=AXIS+[dx,dy,z]
        def distance2(p,d):
            q=centre-p
            return (dot(q,q)-dot(q,d)**2)[...,0]
        k=np.nanargmin(distance2(points,d))
        yy,xx=np.mgrid[-120:120,-160:160]
        x,y=round(cx+X.flat[k])+(xx+.5)/8,round(cy+Y.flat[k])+(yy+.5)/8
        inside=distance2(*through_wall(*cast(x,y)))<r*r
        assert not (inside[:,0].any() or inside[:,-1].any() or inside[0].any() or inside[-1].any())
        extent=np.array([np.ptp(x[inside]),np.ptp(y[inside])])+.125
        out.append(dict(z_mm=z,radius_mm=r,gate5120_px=extent.tolist(),
                        gate1600_px=(extent*1600/5120).tolist(),
                        gate1024_px=(extent/5).tolist()))
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arc',type=Path)
    parser.add_argument('--save',type=Path,help='write diagnostic and band masks under a private scratch directory')
    args=parser.parse_args()
    if args.save:
        args.save.mkdir(exist_ok=True,parents=True)
    out=dict(oil=sphere(OIL),aqueous=sphere(AQUA),pocket_mm=[*CENTER,RADIUS],sampling=8)
    for view in ('front','left'):
        ref=args.arc/f'night-{view}-arc.json'
        info=json.loads(ref.read_text(encoding='utf8'))
        assert info['gate']==[5120,2880] and info['lens']==32
        item,f=calc(info)
        check,_=calc(info,16)
        item['deltaTIRat16x']=abs(item['tirFraction']-check['tirFraction'])
        item['deltaDirectAt16x']=abs(item['directFraction']-check['directFraction'])
        item['isolated']=pocket_sizes(info)
        out[view]=item
        if args.save:
            b=f['b']
            np.ascontiguousarray(b,dtype='<f4').tofile(args.save/(view+'-impact.f32'))
            f['direct']['lamp'].astype('uint8').tofile(args.save/(view+'-direct.u8'))
            f['reflected']['lamp'].astype('uint8').tofile(args.save/(view+'-reflect.u8'))
            for name in ('theta','z'):
                np.ascontiguousarray(f['direct'][name],dtype='<f4').tofile(args.save/(view+'-'+name+'.f32'))
    data=json.dumps(out,indent=2,allow_nan=False,default=float)
    print(data)
    if args.save:
        (args.save/'pocket.json').write_text(data+'\n',encoding='utf8')


if __name__=="__main__":
    main()
