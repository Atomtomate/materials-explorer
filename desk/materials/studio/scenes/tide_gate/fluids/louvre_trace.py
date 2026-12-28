"""Direct access through round or oval pilot apertures and fixed opal blades."""
import argparse
import ast
import json
from pathlib import Path
import numpy as np
if __package__:
    from . import pocket as pk
else:
    import pocket as pk

def settings():
    values={}
    path=Path(__file__).with_name('louvre.py')
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name):
            values[node.targets[0].id]=ast.literal_eval(node.value)
    return values


def access(p,d,cfg):
    """Check each end of the pilot bore and every full blade plane."""
    open_port=np.zeros(len(p),bool)
    admitted=np.zeros_like(open_port)
    for side in (-1,1):
        angle=np.radians(18*side)
        N=np.array([np.sin(angle),np.cos(angle),0])
        h=np.array([np.cos(angle),-np.sin(angle),0])
        k=pk.dot(p-pk.AXIS,N)
        path=np.ones(len(p),bool)
        z=[]
        for radius in cfg['RADII']:
            t=(radius-k)/pk.dot(d,N)
            q=p+t*d-pk.AXIS
            r=np.hypot(pk.dot(q,h)[:,0],(q[:,2]-1349)/cfg['ASPECT'])
            path&=(t[:,0]>0)&(r<cfg['INNER'])
            z.append(q[:,2]-1349-cfg['SLOPE']*(radius-np.mean(cfg['RADII'])))
        low,high=np.minimum(*z)-cfg['GAUGE']/2,np.maximum(*z)+cfg['GAUGE']/2
        shadow=np.zeros_like(path)
        for k in range(-cfg['COUNT'],cfg['COUNT']+1):
            shadow|=(low<k*cfg['PITCH'])&(high>k*cfg['PITCH'])
        admitted|=path&~shadow
        open_port|=path
    return open_port,admitted


def gas(info,cfg,factor):
    field=pk.fields(info,factor)
    direct=field['direct']
    ok=direct['lamp']
    open_path,shut=access(direct['point'][ok],direct['direction'][ok],cfg)
    mask=np.zeros(ok.shape,dtype='uint8')
    mask[ok]=open_path.astype('uint8')+shut.astype('uint8')
    results=dict(open_px=open_path.sum()/factor**2,shielded_px=shut.sum()/factor**2)
    for side in (-1,1):
        active=(mask==2)&(side*direct['theta']>0)
        x=field['X'][active]
        y=field['Y'][active]
        results['left' if side<0 else 'right']=dict(area_px=len(x)/factor**2,
            centroid_px=[x.mean(),y.mean()],span_px=[np.ptp(x)+1/factor,np.ptp(y)+1/factor])
    return results,mask


def background(degrees,cfg):
    # 5 mm below the meniscus to 12 mm above the foot.
    if degrees=='front':
        eye=np.array([0.,-np.hypot(980,3150),1640.])
    else:
        theta=np.radians(degrees)
        eye=np.array([178+3020*np.sin(theta),-275-3020*np.cos(theta),1640])
    x=pk.unit(np.array([-(eye[1]+290),eye[0]-247,0]))
    rows=np.linspace(12,138,253)
    cols=np.linspace(-.90,.90,181)*32.
    loc=pk.AXIS+np.array([0,0,1278])+x[None,None,:]*cols[None,:,None]+np.array([0,0,1.])*rows[:,None,None]
    d=pk.unit(loc.reshape(-1,3)-eye)
    p,v=pk.through_wall(eye,d)
    f=pk.leave(p,v)
    open_path,shielded=access(f['point'],f['direction'],cfg)
    def stats(r):
        N=(r&f['lamp']).reshape(len(rows),len(cols))
        return dict(total=N.mean(),peakRow=N.mean(axis=1).max())
    return dict(angle=degrees,open=stats(open_path),shielded=stats(shielded))


def fine(info,cfg,factor):
    """Integrate across the slat pitch without allocating a large full field."""
    cx,cy={'front':(372,372),'left':(361,368)}[info['view']]
    n=38*factor
    cast,_=pk.camera(info)
    masks=np.zeros((28*factor,n),dtype='uint8')
    for start in range(0,28*factor,32):
        stop=min(28*factor,start+32)
        y,x=np.mgrid[start:stop,0:n]
        p,d=pk.through_wall(*cast(cx-19+(x+.5)/factor,cy-14+(y+.5)/factor))
        q=pk.CENTER-p
        impact=pk.dot(q,q)-pk.dot(q,d)**2
        ok=impact[...,0]<(pk.RADIUS*pk.D)**2
        if not ok.any():
            continue
        p,d=p[ok],d[ok]
        a,N,_=pk.cross(p,d,pk.RADIUS,-1,pk.CENTER,False)
        g=pk.bend(d,N,pk.OIL)
        b,N,_=pk.cross(a,g,pk.RADIUS,1,pk.CENTER,False)
        ray=pk.leave(b,pk.bend(g,-N,pk.D))
        good=ray['lamp']
        plain,lit=access(ray['point'][good],ray['direction'][good],cfg)
        codes=np.zeros_like(good,dtype='uint8')
        side=ray['theta'][good]>0
        # 1 is blocked by a blade. 2 and 3 label direct access to either port.
        codes[good]=np.where(lit,2+side.astype('uint8'),plain.astype('uint8'))
        masks[start:stop][ok]=codes
    summary=dict(open_px=(masks>0).sum()/factor**2,shielded_px=(masks>=2).sum()/factor**2)
    weights=[]
    for name,value in [('blocked',1),('left',2),('right',3)]:
        hit=masks==value
        y,x=np.nonzero(hit)
        position=np.column_stack([cx-19+(x+.5)/factor,cy-14+(y+.5)/factor])
        measure=np.linalg.eigvalsh(np.cov(position.T))
        summary[name]=dict(area_px=len(x)/factor**2,centroid_px=position.mean(axis=0).tolist(),
            aspect=float(np.sqrt(measure.max()/measure.min())))
        count=hit.reshape(224,factor//8,304,factor//8).sum(axis=(1,3))
        weights.append(count.astype('uint8'))
    return summary,np.asarray(weights)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arc',type=Path)
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    cfg=settings()
    out=dict(geometry=cfg)
    for v in ('front','left'):
        info=json.loads((args.arc/('night-'+v+'-arc.json')).read_text(encoding='utf-8'))
        record,mask=gas(info,cfg,8)
        coarse,_=fine(info,cfg,8)
        assert coarse['shielded_px']==record['shielded_px']
        assert coarse['open_px']==record['open_px']
        check,_=fine(info,cfg,32)
        precise,weights=fine(info,cfg,64)
        record['difference_px']=abs(check['shielded_px']-precise['shielded_px'])
        record['fine']=precise
        # A circular aperture at the same minimum width, pitch and angle
        # keeps only the central eleven blades.
        circle={**cfg,'ASPECT':1.,'COUNT':5}
        record['circle']=fine(info,circle,64)[0]
        out[v]=record
        if args.save:
            args.save.mkdir(exist_ok=True,parents=True)
            mask.tofile(args.save/(v+'-louvre.u8'))
            weights.tofile(args.save/(v+'-louvre-fine.u8'))
    out['background']=[background(a,cfg) for a in ('front',*range(-30,31,5))]
    text=json.dumps(out,indent=2,default=float,allow_nan=False)
    print(text)
    if args.save:
        (args.save/'louvre.json').write_text(text+'\n',encoding="utf-8")


if __name__=='__main__':
    main()
