"""Evaluate the physical work-lamp return. Analytical specular path support only."""
import argparse
import ast
import json
from pathlib import Path
import numpy as np
if __package__:
    from . import pocket as pk
else:
    import pocket as pk

HERE=Path(__file__).resolve().parent
for node in ast.parse((HERE/'return_cell.py').read_text(encoding='utf8')).body:
    if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id=='FACETS':
        FACETS=ast.literal_eval(node.value)
    if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id=='CENTRE':
        CENTRE=ast.literal_eval(node.value)
    if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Tuple) and node.targets[0].elts[0].id=='WIDTH':
        WIDTH,HEIGHT=ast.literal_eval(node.value)

LIGHT=np.array([-263.,-333.,1383.])
BANDS=((0,61,2.7,[0,1,0]),(0,65,2.4,[-1,0,0]),(0,60,1.7,[.872,.5,0]),(-21,58,1.9,[0,0,1]))


def fold(p,d,spec):
    """Intersect the shallow quadratic blank and reflect from its front."""
    x,y,a,b,c,k=spec
    u,v,z=p[:,0]-x,p[:,1]-y,p[:,2]-CENTRE
    e,f,g=d.T
    A=c*e**2+k*g**2
    B=f-a*e-2*c*u*e-b*g-2*k*z*g
    C=v-a*u-c*u**2-b*z-k*z**2
    det=B**2+4*A*C
    t=-2*C/(B+np.sign(B)*np.sqrt(np.where(det>=0,det,np.nan)))
    q=p+t[:,None]*d
    u,z=q[:,0]-x,q[:,2]-CENTRE
    w=WIDTH[FACETS.index(spec)]/2-1.5+np.sqrt(np.maximum(0.,1.5**2-np.maximum(0.,abs(z)-HEIGHT/2+1.5)**2))
    good=(abs(u)<=w)&(abs(z)<HEIGHT/2)&(t>0)
    n=pk.unit(np.array([-a-2*c*u,np.ones_like(u),-b-2*k*z]).T)
    return good,q,d-2*pk.dot(d,n)*n


def clear_lamp(p,d):
    """Exclude the lower rim and four approximated cage rings in the final 48 mm."""
    q,_,t=pk.cross(p,d,54,-1,LIGHT,False)
    good=t[:,0]>0
    k=np.flatnonzero(good)
    path=q[k,None,:]-d[k,None,:]*np.linspace(0,48,193)[None,:,None]
    rel=path-LIGHT
    dist=np.linalg.norm(rel[...,:2],axis=2)
    blocked=((dist<65)&(path[...,2]<1348)).any(axis=1)
    for dz,R,r,axis in BANDS:
        v=rel-[0,0,dz]
        h=pk.dot(v,pk.unit(np.array(axis,dtype=float)))
        rho=np.sqrt(np.maximum(0.,pk.dot(v,v)-h*h))
        blocked|=(((rho-R)**2+h*h)<r*r).any(axis=(1,2))
    clear=good.copy()
    clear[k[blocked]]=False
    _,_,t2=pk.cross(p,d,21,-1,np.array([161.,-287.,0.]))
    clear&=~((t2[:,0]>0)&(t2[:,0]<t[:,0]))
    return good,clear


def solve(info,factor):
    field=pk.fields(info,factor)
    spec=field['reflected']
    # Select rays that escape toward the gap between the rule and oil glass.
    good=spec['exits']&(spec['direction'][...,0]<0)
    p,d=spec['point'][good],spec['direction'][good]
    direct,free=clear_lamp(p,d)
    first,back,turn=fold(p,d,FACETS[1])
    second,front,heading=fold(back,turn,FACETS[0])
    both=first&second
    turn_hit,lamp=clear_lamp(front,heading)
    _,_,oil=pk.cross(back,turn,32,-1)
    blocked=(oil[:,0]>0)&(oil[:,0]<np.linalg.norm(back-front,axis=1))
    clip=back+turn*((-290-back[:,1])/turn[:,1])[:,None]
    blocked|=clip[:,0]<207.
    selected=both&lamp&~blocked
    def measure(mask):
        area=mask.sum()/(factor*factor)
        if not mask.any():
            return dict(area_px=0.)
        x,y,b=[field[name][good][mask] for name in ('X','Y','b')]
        return dict(area_px=area,centroid_px=[x.mean(),y.mean()],
                    span_px=[np.ptp(x)+1/factor,np.ptp(y)+1/factor],
                    totalReflection=(b>=pk.D).mean(),meanImpact=b.mean())
    mask=np.zeros_like(good)
    mask[good]=selected
    return dict(bare=measure(direct),bareClear=measure(free),
                returnOpen=measure(both&turn_hit),returnClear=measure(selected)),mask


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arc',type=Path)
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    if args.save:
        args.save.mkdir(exist_ok=True,parents=True)
    records={}
    for view in ('front','left'):
        ref=args.arc/f'night-{view}-arc.json'
        info=json.loads(ref.read_text(encoding='utf8'))
        detail,mask=solve(info,16)
        sparse,_=solve(info,8)
        detail['areaAt8x_px']=sparse['returnClear']['area_px']
        records[view]=detail
        if args.save:
            reduced=mask.reshape(224,2,304,2).sum(axis=(1,3))
            reduced.astype('uint8').tofile(args.save/(view+'-return.u8'))
    data=json.dumps(records,indent=2,allow_nan=False,default=float)
    print(data)
    if args.save:
        (args.save/'fold.json').write_text(data+'\n',encoding='utf8')


if __name__=="__main__":
    main()
