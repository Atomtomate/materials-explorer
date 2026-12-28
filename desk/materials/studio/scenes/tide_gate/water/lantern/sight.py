"""Can the submerged aperture itself shine directly at the inlet eye?"""
from pathlib import Path
import math
from hashlib import sha256
import argparse
import numpy as np
from survey import HERE,SCRATCH,LENS,LENGTH,IOR,read,dump,assert_frozen,unit,vec,dot,beam
from paths import Surface,EYE,filter_nodes,project,strip_mask,points
from support import angle

WAVES=SCRATCH.parent/'shelter'
ZONE=[516,443,638,529]


def same_mesh(src,waves,mood='night'):
    ref=assert_frozen(src,mood)
    old=read(waves/'boundary.json')
    for key in ('water/module.py','water/turned.py','water/smalt.py','water/shoal.py','focusing.py'):
        assert ref['source'][key]==old['source'][key],key
    assert ref['parts']['water']['seconds']==old['water']['seconds']==0.
    assert ref['parts']['focusing']['harmonics']==old['focus']['harmonics']
    assert ref['camera']==old['camera']
    assert ref['parts']['water']['staff']==[4.2,4.614]
    m=np.load(waves/'boundary.npz')
    identity=sha256(m['xyz'].tobytes()+m['normals'].tobytes()).hexdigest()
    for k in ('night-dark','night-lit','dawn-dark','dawn-lit'):
        p=src/(k+'.json')
        if p.exists():
            assert read(p)['held']['boundary']['Water · Open tide']==identity
    return identity


def evaluate(src=SCRATCH,waves=WAVES):
    identity=same_mesh(src,waves)
    surface=Surface(waves)
    proposal=read(src/'refine.json')['selected']
    yaw,l,r,t,b=proposal['beam']
    O=np.asarray(proposal['origin'])
    a=math.radians(yaw)
    U=np.array((math.cos(a),-math.sin(a),0.))
    F=np.array((math.sin(a),math.cos(a),0.))
    Z=np.array([0.,0.,1.])
    dx,h=LENS[0]/2,LENS[1]/2
    # Maximum vertical direction in the real flared mouth, allowing off-centre rays.
    maxrise=math.degrees(math.atan(math.tan(math.radians(t))+h/LENGTH))
    need=90.-math.degrees(math.asin(1./IOR))-maxrise

    # Interval through a rectangular emitter and an independent physical mouth.
    x0,y0,x1,y1=ZONE
    v,u=np.mgrid[y0:y1,x0:x1]
    result={}
    for mode in ('mesh','quiet','rough'):
        count=near=front=clear=0
        xs=[]
        ys=[]
        dots=[]
        slope=[]
        direct=[]
        rng=np.random.default_rng(84652) if mode=='rough' else None
        for dxp in filter_nodes(6):
            for dyp in filter_nodes(6):
                p,n,rays,w,d,g=surface.sample(u.ravel()+.5+dxp,v.ravel()+.5+dyp,
                       'mesh' if mode=='mesh' else 'quiet',rng)
                c=-dot(n,d)
                eta=1./IOR
                q=eta*d+(eta*c-np.sqrt(1.-eta*eta*(1.-c*c)))[:,None]*n
                along=dot(q,F)
                dist=dot(O-p,F)/np.where(np.abs(along)<1.e-10,1.e-10,along)
                hit=p+q*dist[:,None]-O
                opal=(np.abs(dot(hit,U))<dx)&(np.abs(hit[:,2])<h)&(dist>0.)
                facing=opal&(along<0.)
                mouth=hit+q*(LENGTH/np.where(np.abs(along)<1.e-10,1.e-10,along))[:,None]
                s,z=dot(mouth,U)/LENGTH,mouth[:,2]/LENGTH
                open_=facing&(s>np.tan(np.deg2rad(l)))&(s<np.tan(np.deg2rad(r)))
                open_&=(z>np.tan(np.deg2rad(b)))&(z<np.tan(np.deg2rad(t)))
                count+=len(p)
                near+=int(opal.sum())
                front+=int(facing.sum())
                clear+=int(open_.sum())
                dots.extend((-along[opal]).tolist())
                xs.extend(u.ravel()[opal].tolist())
                ys.extend(v.ravel()[opal].tolist())
                slope.append(np.arccos(np.clip(n[:,2],-1.,1.)).max())
                direct.append(beam(-q,proposal['beam']).max())
        assert near>0
        result[mode]=dict(paths=count,unprotectedHits=near,hitsFromFront=front,throughMouth=clear,
                unprotectedX=[min(xs),max(xs)],unprotectedY=[min(ys),max(ys)],
                mostForward=max(dots),maxNormalTilt_deg=np.rad2deg(max(slope)),
                peakDirectFactor=max(direct))
    return dict(boundaryIdentity=identity,clip=ZONE,sub=6,maxExitRise_deg=maxrise,
             minimumTiltForRefraction_deg=need,sensitivitySeed=84652,results=result)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=SCRATCH)
    parser.add_argument('--waves',type=Path,default=WAVES)
    args=parser.parse_args()
    data=evaluate(args.root,args.waves)
    print(data)
    dump(args.root/'sight.json',data)
