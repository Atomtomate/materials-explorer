"""Sensitivity of the gas-return estimate to the actual shape of the opal.

Independent numerical intersection of the first surface of the pressed part.
The ray, silvered cheek and shield-bead tests are shared with wing_trace.py.
"""
import argparse
import json
from pathlib import Path
import numpy as np
if __package__:
    from . import wing_trace as wing, press_error as press
else:
    import wing_trace as wing, press_error as press

pk=wing.pk


def shell(compact,reverse):
    """Oil insert in the fixed oil-axis frame, in mm."""
    if compact:
        A,V=map(np.asarray,press.stations())
    else:
        A,V=np.linspace(-50,50,81),np.linspace(0,1,97)
    bottom=9+2.55*np.cos(np.pi*A/50.)
    top=212.
    if compact:
        z=np.broadcast_to(V[None,:],(len(A),len(V))).copy()*213.
        z[:,0],z[:,-1]=bottom,top
    else:
        z=bottom[:,None]+(top-bottom[:,None])*V
    a=A[:,None]
    radius=34.85-press.profile(a,z/213.,-9.)
    xyz=np.stack([radius*np.sin(np.radians(a)),radius*np.cos(np.radians(a)),1278+z],axis=-1)
    quads=np.stack([xyz[:-1,:-1],xyz[1:,:-1],xyz[1:,1:],xyz[:-1,1:]],axis=2).reshape(-1,4,3)
    if reverse:
        quads=np.roll(quads,1,axis=1)
    return np.concatenate([quads[:,[0,1,2]],quads[:,[0,2,3]]],axis=0)


class Surface:
    def __init__(self,triangles):
        self.lo=triangles.min(axis=(0,1))
        self.hi=triangles.max(axis=(0,1))
        self.nodes=[]
        if len(triangles)>48:
            axis=np.argmax(self.hi-self.lo)
            order=np.argsort(triangles[:,:,axis].mean(axis=1))
            self.nodes=[Surface(triangles[v]) for v in np.array_split(order,2)]
        else:
            p,b,c=triangles.transpose(1,0,2)
            v,w=b-p,c-p
            N=np.cross(v,w)
            denom=pk.dot(N,N)
            assert np.all(denom>1.e-10)
            self.p=p
            self.n=N/np.sqrt(denom)
            self.a=np.cross(w,N)/denom
            self.b=np.cross(N,v)/denom

    def nearest(self,origin,direction):
        upper=np.full(len(origin),np.inf)
        cosine=np.zeros_like(upper)
        def walk(node,ids):
            o,d=origin[ids],direction[ids]
            with np.errstate(divide='ignore',invalid='ignore'):
                x=(node.lo-o)/d
                y=(node.hi-o)/d
            parallel=d==0.
            outside=parallel&((o<node.lo)|(o>node.hi))
            x=np.where(parallel,-np.inf,x)
            y=np.where(parallel,np.inf,y)
            low=np.maximum(0,np.minimum(x,y).max(axis=1))
            high=np.minimum(upper[ids],np.maximum(x,y).min(axis=1))
            ids=ids[(low<=high)&~outside.any(axis=1)]
            if not len(ids):
                return
            if node.nodes:
                for child in node.nodes:
                    walk(child,ids)
                return
            o,d=origin[ids,None,:],direction[ids,None,:]
            v=node.p-o
            incidence=pk.dot(d,node.n)
            with np.errstate(divide='ignore',invalid='ignore'):
                t=pk.dot(node.n,v)/incidence
                p=t*d-v
                a,b=pk.dot(p,node.a),pk.dot(p,node.b)
            hit=(a>=-1.e-9)&(b>=-1.e-9)&(a+b<=1+1.e-9)&(t>1.e-7)
            distance=np.where(hit,t,np.inf)[:,:,0]
            choice=distance.argmin(axis=1)
            index=(np.arange(len(ids)),choice)
            dist=distance[index]
            used=dist<upper[ids]
            upper[ids[used]]=dist[used]
            cosine[ids[used]]=-incidence[:,:,0][index][used]
        walk(self,np.arange(len(origin)))
        return upper,cosine


def settle(sides,factor,compact,reverse,mask=None):
    surface=Surface(shell(compact,reverse))
    # A ray from the centre of the barrel at mid height must find the
    # centreline insert. The bisector is an explicit angular station.
    dist,cos=surface.nearest(np.array([[0.,0.,1380.]]),np.array([[0.,1.,0.]]))
    assert 34.<dist[0]<34.6 and cos[0]>.95,(dist[0],cos[0])
    out=[]
    for hit,nominal,q,d,before,at,back,clear,side,pick in sides:
        present=np.flatnonzero(hit)
        flip=np.array([side,1.,1.])
        prior,_=surface.nearest(q[present]*flip,d[present]*flip)
        actual,angle=surface.nearest(at[present]*flip,back[present]*flip)
        length=np.zeros((len(hit),1))
        length[present,0]=actual
        valid=np.zeros_like(hit)
        valid[present]=(prior>=before[present,0])&np.isfinite(actual)&(angle>.05)
        valid&=clear(length)
        if mask is not None:
            mask[pick]=valid.astype('uint8')*(1 if side<0 else 2)
        out.append(dict(nominal_px=nominal.sum()/factor**2,pressed_px=valid.sum()/factor**2,
                        lost_px=(nominal&~valid).sum()/factor**2,gained_px=(valid&~nominal).sum()/factor**2))
    return dict(toRule=out[0],toStay=out[1],
                overlap_px=sum(v['nominal_px']-v['lost_px'] for v in out),
                sum_px=sum(v['pressed_px'] for v in out))


def audit(info,factor=8,save=None):
    field=pk.fields(info,factor)
    b,r=field['b'],field['reflected']
    band=(b>=pk.D)&(b<.9)
    sides=[]
    for side in (-1,1):
        # Carry over the angular acceptance test of the nominal estimate.
        pick=r['exits']&band&(side*r['theta']>51)&(side*r['theta']<94)
        q=(r['point'][pick]-pk.AXIS)*[side,1.,1.]
        d=r['direction'][pick]*[side,1.,1.]
        hit,old,t,at,back,clear=wing.side_hit(q,d,side,wing.dimensions(),inspect=True)
        sides.append((hit,old,q,d,t,at,back,clear,side,pick))
    out={}
    for shape,compact in [('dense',False),('compact',True)]:
        masks=[np.zeros_like(b,dtype='uint8') for _ in range(2)]
        out[shape]=[settle(sides,factor,compact,i,mask) for i,mask in enumerate(masks)]
        if save is not None:
            assert factor==8
            save.mkdir(exist_ok=True,parents=True)
            # Only the support common to both diagonal choices.
            common=masks[0]&masks[1]
            common.tofile(save/(info['view']+'-wing-'+shape+'.u8'))
            out[shape+'Common_px']=(common>0).sum()/factor**2
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arc',type=Path)
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    out={}
    for view in ('front','left'):
        info=json.loads((args.arc/('night-'+view+'-arc.json')).read_text(encoding="utf-8"))
        out[view]=audit(info,save=args.save)
    text=json.dumps(out,indent=2,default=float,allow_nan=False)
    print(text)
    if args.save:
        args.save.mkdir(exist_ok=True,parents=True)
        (args.save/'wing-mesh.json').write_text(text+'\n',encoding="utf-8")


if __name__=="__main__":
    main()
