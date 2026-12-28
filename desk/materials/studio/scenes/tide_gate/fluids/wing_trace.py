"""One side reflection between the trapped bubble ray and the nominal opal front."""
import argparse
import ast
import json
from pathlib import Path
import numpy as np
if __package__:
    from . import pocket as pk
else:
    import pocket as pk

def dimensions():
    out={}
    for node in ast.parse(Path(__file__).with_name('wings.py').read_text(encoding="utf-8")).body:
        if isinstance(node,ast.Assign):
            target=node.targets[0]
            vals=ast.literal_eval(node.value)
            if isinstance(target,ast.Tuple):
                out.update({k.id:v for k,v in zip(target.elts,vals)})
            else:
                out[target.id]=vals
    return out


def side_hit(q,d,side,param,inspect=False):
    """Solve both blades in a frame with its lateral axis pointing outward."""
    u,v,z=q.T
    i,j,k=d.T
    x,a,c,y0=param["HALF"],side*param["RAKE"],param["BEND"],param["PIVOT"]
    # q.x + i*t = x + a*(q.y + j*t - y0) + c*(q.y + j*t - y0)^2
    W=i-a*j-2*c*(v-y0)*j
    C=x-u+a*(v-y0)+c*(v-y0)**2
    det=W*W-4*c*j*j*C
    root=np.sqrt(np.where(det>=0,det,np.nan))
    # Positive crossing derivative selects the first silvered side.
    with np.errstate(divide='ignore',invalid='ignore'):
        t=np.where(W>=0,2*C/(W+root),(W-root)/(2*c*j*j))
    t=np.where(np.isfinite(t),t,np.nan)
    at=q+t[:,None]*d
    before=t[:,None]
    l=at[:,1]
    hit=(l>=param['START'])&(l<=param['END'])&(t>0)
    hit&=(at[:,2]>1278+param['INSET'])&(at[:,2]<1491-param['INSET'])
    n=pk.unit(np.array([np.ones_like(l),-a-2*c*(l-y0),np.zeros_like(l)]).T)
    back=d-2*pk.dot(d,n)*n
    # The final exit at 34.55 mm represents the inward-facing crown. Cover
    # refraction, small catches, edge contact and subsequent paths are omitted.
    dest,N,t=pk.cross(at,back,34.55,1,np.zeros(3))
    angle=np.degrees(np.arctan2(dest[:,0],dest[:,1]))
    def blocked(P,R,origin=at,direction=back,limit=t):
        rel=origin-P
        axis=direction[:,:2]
        with np.errstate(divide='ignore',invalid='ignore'):
            k=np.clip(-pk.dot(rel[:,:2],axis)/pk.dot(axis,axis),0,limit)
        return np.linalg.norm((rel+k*direction)[:,:2],axis=1)<R
    bead=36.5*np.array([np.sin(np.radians(51.)),np.cos(np.radians(51.)),0])
    opposite=bead*[-1.,1.,1.]
    hit&=~blocked(bead,1.25,q,d,before)&~blocked(opposite,1.25,q,d,before)
    path=hit&(t[:,0]>0)&(abs(angle)<=50)&(dest[:,2]>1290)&(dest[:,2]<1487)
    path&=pk.dot(N,back)[:,0]>.05
    path&=~blocked(np.zeros(3),32.04)&~blocked(bead,1.25)&~blocked(opposite,1.25)
    if inspect:
        # Additional return geometry check. Test the actual segment length
        # to a tessellated crown rather than a constant radial envelope.
        def clear(distance):
            return (~blocked(np.zeros(3),32.04,at,back,distance)&
                    ~blocked(bead,1.25,at,back,distance)&
                    ~blocked(opposite,1.25,at,back,distance))
        return hit,path,before,at,back,clear
    return hit,path


def paths(info,factor):
    field=pk.fields(info,factor)
    b,r=field['b'],field['reflected']
    test=(b>=pk.D)&(b<.9)
    mask=np.zeros(b.shape,dtype='uint8')
    param=dimensions()
    out={}
    for side in (-1,1):
        active=r['exits']&test&(side*r['theta']>51)&(side*r['theta']<94)
        q=(r['point'][active]-pk.AXIS)*[side,1,1]
        d=r['direction'][active]*[side,1,1]
        hit,path=side_hit(q,d,side,param)
        mask[active]=path.astype('uint8')*(1 if side<0 else 2)
        out['towardRule' if side<0 else 'towardStay']=dict(blade_px=hit.sum()/factor**2,
            opal_px=path.sum()/factor**2)
    out.update(combined_px=(mask>0).sum()/factor**2,combinedFraction=(mask>0).sum()/test.sum())
    return out,mask


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arc',type=Path)
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    out={}
    for view in ('front','left'):
        info=json.loads((args.arc/('night-'+view+'-arc.json')).read_text(encoding="utf-8"))
        record,mask=paths(info,8)
        check,_=paths(info,16)
        record['deltaAt16x']=abs(record['combinedFraction']-check['combinedFraction'])
        out[view]=record
        if args.save:
            args.save.mkdir(exist_ok=True,parents=True)
            mask.tofile(args.save/(view+'-wing.u8'))
    text=json.dumps(out,indent=2,default=float,allow_nan=False)
    print(text)
    if args.save:
        (args.save/'wing.json').write_text(text+'\n',encoding="utf-8")


if __name__=="__main__":
    main()
