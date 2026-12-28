"""Separate the first core image from secondary light in the cool bead.

Use the nominal prescription of the actual rolled well. All geometric
calculations use mm and unit vectors. No operation here changes a scene or
an image. Performance of the real rough surfaces is checked with Cycles.
"""
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from . import rays, returns, margin, speculum as op, measure, reflection, well

AXES=np.stack([rays.X,rays.Y,rays.Z])
OUTER=1.88
HOT=margin.SOURCE[0]


def dot(a,b):
    return np.einsum('...i,...i->...',a,b)


def times(x,d):
    return x[...,None]*d


def bounce(d,n):
    return d-2*times(dot(d,n),n)


def through(p,d,rad,index):
    """From the inside to the boundary of a sphere. Flag total reflection."""
    c=dot(p,d)
    q=p+times(-c+np.sqrt(np.maximum(0.,c*c+rad*rad-dot(p,p))),d)
    n=q/rad
    tangent=(d-times(dot(n,d),n))*index
    h=1.-dot(tangent,tangent)
    out=tangent+times(np.sqrt(np.maximum(0.,h)),n)
    return q,np.where((h<0)[:,None],bounce(d,n),out),h<0


def foil(p,d):
    t=(-op.DEPTH-p[:,2])/d[:,2]
    for _ in range(8):
        q=p+times(t,d)
        height,gx,gy=op.slope(q[:,0],q[:,1],0,margin)
        error=q[:,2]-height
        t-=np.clip(error/(d[:,2]-gx*d[:,0]-gy*d[:,1]),-1.,1.)
    n=op.unit(np.stack([-gx,-gy,np.ones_like(gx)],axis=-1))
    return q,bounce(d,n)


def near_source(p,d,source):
    c=source-p
    return np.where(dot(d,c)>0,op.norm(np.cross(d,c)),1e6)


def outer(p,d,panels,first,details=None):
    """Return possible unobstructed panel paths in the smooth part of the shell."""
    p=p@AXES+(rays.A-rays.O)
    d=d@AXES
    q,k,bad=through(p,d,102.,1/rays.INDEX)
    out,ray,turn=through(q,k,107.,rays.INDEX)
    clear=~(bad|turn)&(q@rays.Z>102*np.cos(np.deg2rad(42)))&(out@rays.Z>107*np.cos(np.deg2rad(42)))
    if details is not None:
        details.update(start=p+rays.O,entrance=q+rays.O,exit=out+rays.O,direction=ray)
    for g in panels:
        hit=clear&reflection.panel(out,ray,g)
        if hit.any():
            first[g['name']]=hit
    return clear


def zones(q,trees=None,details=None):
    if trees is None:
        x,y,b,live,hot=returns.ray_set(0,q)
        shade=np.zeros_like(live)
    else:
        x,y,b,shade,live,hot=well.assign(q,trees)
    use=(b>2.42)&(b<5.39)&live&~shade
    x,y,b,hot=(w[use] for w in (x,y,b,hot))
    a,v,_=returns.beam(0,q,x,y)
    p,d=returns.toward(a,v,op.BALL,1./op.INDEX)
    p,d=p@AXES.T,d@AXES.T
    f,k=foil(p,d)
    r=near_source(f,k,op.CORE)
    assert np.array_equal(hot,r<HOT)
    mantle=near_source(f,k,0.)
    hit,k2,tir=through(f,k,op.BALL,op.INDEX)
    panels=reflection.get_panels('06:15' if q['frame']=='0615-off' else '00:00')
    paths={}
    eligible=outer(hit,k2,panels,paths,details)
    for name in paths:
        paths[name]&=~tir
    direct={}
    outer(p,bounce(v@AXES.T,p/op.BALL),panels,direct)
    cy=rays.pixel('ice',q['angle'],q['rect'],q['factor'])[1]
    result={'hot':hot,'within 1 mm':r<1.,'outer glow':mantle<OUTER,
            'inner hot after TIR':tir&(near_source(hit,k2,op.CORE)<HOT),
            'total internal reflection':tir,'return to clear shell':eligible&~tir}
    for prefix,hits in (('via foil',paths),('via glass',direct)):
        for name,value in hits.items():
            result[prefix+' to '+name]=value
    return x,y,b,y+.5<cy,result


def report(im,q,trees=None):
    x,y,b,up,regions=zones(q,trees)
    signal=np.asarray(im)[y,x].astype(float)
    luma=signal@measure.LUMA
    print(q['view'],q['frame'],'above, below',int(up.sum()),int((~up).sum()))
    # Preserve the threshold used for the 6× test and list other levels too.
    for name,subset in list(regions.items())+[(f'over {cut}',luma>cut) for cut in (164.,188.,216.)]:
        count=int(subset.sum())
        if count:
            values=[int((subset&side).sum()) for side in (up,~up)]
            print(name,values,round(float(np.mean(luma[subset])),2),
                  'of which over 188',int((subset&(luma>188)).sum()))
    return up,regions,luma


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('--guard',action='store_true',help='Use the real guard in a temporary build')
    args.add_argument('paths',nargs='+',type=Path)
    cfg=args.parse_args()
    trees=well.guard() if cfg.guard else None
    for path in cfg.paths:
        im,q=measure.registered(path)
        assert q['interior']=='almanac'
        report(im,q,trees)
