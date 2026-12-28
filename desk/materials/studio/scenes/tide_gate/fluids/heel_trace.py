"""Direct and once-guided paths from the main oil cavity to the wet end face."""
import argparse
import json
from pathlib import Path
import numpy as np
if __package__:
    from . import pocket as pk
else:
    import pocket as pk

BOTTOM=1278.6


def step(p,d,first):
    """Stop at a void, cylindrical wet contact or the porcelain disk."""
    wall,n,t=pk.cross(p,d,28,1)
    t=t[:,0]
    with np.errstate(divide='ignore'):
        disk=(BOTTOM-p[:,2])/d[:,2]
    disk=np.where(disk>0,disk,np.inf)
    clear=(p[:,2]>BOTTOM)&(p[:,2]<1421)
    for dx,dy,z,r in pk.POCKETS:
        if first and (dx,dy,z,r)==pk.P:
            continue
        _,_,toward=pk.cross(p,d,r,-1,pk.AXIS+[dx,dy,z],False)
        clear&=~((toward[:,0]>0)&(toward[:,0]<np.minimum(disk,t)))
    return clear&(disk<t),clear&(t<disk)&(wall[:,2]<1421),wall,n


def paths(info,factor):
    field=pk.fields(info,factor)
    X,Y,b=field['X'],field['Y'],field['b']
    dark=(b>=pk.D)&(b<.9)
    cast,_=pk.camera(info)
    p,d=pk.through_wall(*cast(X[dark],Y[dark]))
    a,n,_=pk.cross(p,d,pk.RADIUS,-1,pk.CENTER,False)
    r=d-2*pk.dot(d,n)*n
    direct,side,w,n=step(a,r,True)
    g=pk.bend(r,-n,pk.OIL/pk.GLASS)
    outer,n,_=pk.cross(w,g,32,1)
    # Omit any ray touching the lower rolled glass or either smoothing strip.
    straight=(outer[:,2]>=1287)&(outer[:,2]<=1485.8)
    trapped=~np.isfinite(pk.bend(g,-n,pk.GLASS)[:,0])
    bounced=g-2*pk.dot(g,n)*n
    q,n,_=pk.cross(outer,bounced,28,-1)
    inward=pk.bend(bounced,n,pk.GLASS/pk.OIL)
    returned=step(q,inward,False)[0]&side&straight&trapped
    assert not (direct&returned).any()
    mask=np.zeros(b.shape,dtype='uint8')
    mask[dark]=direct.astype('uint8')+2*returned.astype('uint8')
    def describe(m):
        return dict(area_px=m.sum()/factor**2,fraction=m.sum()/dark.sum(),
                    centroid_px=[X[m].mean(),Y[m].mean()])
    result=dict(darkArea_px=dark.sum()/factor**2,direct=describe(mask==1),
                once=describe(mask==2),combined=describe(mask>0))
    return result,mask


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
        record['deltaAt16x']=abs(record['combined']['fraction']-check['combined']['fraction'])
        out[view]=record
        if args.save:
            args.save.mkdir(exist_ok=True,parents=True)
            mask.tofile(args.save/(view+'-heel.u8'))
    text=json.dumps(out,indent=2,default=float,allow_nan=False)
    print(text)
    if args.save:
        (args.save/'heel.json').write_text(text+'\n',encoding="utf-8")


if __name__=="__main__":
    main()
