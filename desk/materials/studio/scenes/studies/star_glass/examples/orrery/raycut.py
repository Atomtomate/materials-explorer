"""An optical section in the plane of a measured incoming and reflected ray.

With no flags, check the archived polylines. --preview builds a fresh
upper instrument and writes diagnostic data to scratch. Only --drawings
replaces this example's ray-data.js, leaving the photographic evidence alone.
"""
from argparse import ArgumentParser
import json

import numpy as np

from . import rays, section

PREFIX='window.starSections = '
DEST=section.HERE/'ray-data.js'
PLACES={'core':[533,387],'panel':[623,524],'both':[486,528],'between':[610,398]}


def gap(paths,point):
    delta=[]
    for loop in paths:
        a=np.array(loop)
        u=np.roll(a,1,axis=0)-a
        f=np.clip(np.sum(u*(point-a),axis=1)/np.maximum(1.e-16,np.sum(u*u,axis=1)),0.,1.)
        delta.append(np.linalg.norm(point-a-f[:,None]*u,axis=1).min())
    return float(min(delta))


def passes(loops,start,end):
    a,b=np.array(start),np.array(end)
    d=b-a
    cross=lambda p,q:p[...,0]*q[...,1]-p[...,1]*q[...,0]
    for ring in loops:
        p=np.array(ring)
        r=np.roll(p,1,axis=0)-p
        den=cross(r,d)
        ok=np.abs(den)>1.e-12
        t=cross(a-p[ok],d)/den[ok]
        u=cross(a-p[ok],r[ok])/den[ok]
        if ((t>=0)&(t<=1)&(u>=0)&(u<=1)).any():
            return True
    return False


def cut(parts,start,fold,end):
    # The two ray segments define a plane. Its origin is the closest point
    # to the centre of the bead. Planes differ from one sample to the next.
    w=rays.unit(np.cross(start-fold,end-fold))
    v=rays.unit(rays.Z-w*(rays.Z@w))
    u=np.cross(v,w)
    if start@u>end@u:
        u=-u
        w=-w
    offset=(fold-rays.A)@w
    origin=rays.A+offset*w
    basis=np.stack([u,v,w],axis=1)
    path=(np.stack([start,fold,end])-origin)@basis
    assert np.abs(path[:,2]).max()<1.e-7
    layers={}
    for role,key in [('glass','binary0'),('halo','mantle0'),('core','source0'),('mirror','foil0')]:
        part=parts['stars.'+key]
        depth=(part.xyz-origin)@w
        if depth.min()<0.<depth.max():
            # Undo the tiny offset used for axis-aligned construction cuts.
            layers[role]=section.contours(part,origin-w*section.OFFSET,basis)
    return dict(local=path[:,:2].round(5).tolist(),origin=origin.round(6).tolist(),
                basis=basis.round(8).tolist(),offset=round(float(offset),6),layers=layers)


def trace():
    import bpy
    from scenes.studies.star_glass import check
    from . import facets, well, witness, lightpath as lp, speculum as op, reflection
    if (section.RAW/'vault-fan.npz').exists():
        assert PLACES=={k:pt[:2] for k,pt in witness.locations().items()}
    trees=well.guard()
    graph=bpy.context.evaluated_depsgraph_get()
    parts={o.get('pieceId'):o for o in bpy.context.scene.objects}
    rays3d=check.snapshot(bpy.data.collections['02 · Star glass'])
    foil,ball,shell=[facets.Surface(parts[key],graph)
                      for key in ('stars.foil0','stars.binary0','globe.shell')]
    x,y=np.array(list(PLACES.values())).T
    p,d=facets.eye(x,y)
    p,d=shell.refract(p,d,1./rays.INDEX)
    p,d=shell.refract(p,d,rays.INDEX)
    start,incoming=ball.refract(p,d,1./op.INDEX)
    f,n,face,good=foil.cast(start,incoming)
    assert np.all(good&(face%2==0)&(face<288*25*2))
    outgoing=lp.bounce(incoming,n)
    exit,d=ball.refract(f,outgoing,op.INDEX)
    inner,r=shell.refract(exit,d,1./rays.INDEX)
    outer,s,direct=shell.refract(inner,r,rays.INDEX,final=True)
    panel=direct&reflection.panel(outer-rays.O,s,facets.PLANE)
    source=rays.A+op.CORE@lp.AXES
    miss=lp.near_source(f,outgoing,source)
    records={}
    for i,(name,xy) in enumerate(PLACES.items()):
        drawing=cut(rays3d,start[i],f[i],exit[i])
        lengths=[tree.ray_cast(exit[i],d[i],float(np.linalg.norm(inner[i]-exit[i])))[3]
                 for tree in trees]
        stop=min([length for length in lengths if length is not None],default=None)
        drawing.update(pixel=xy,hit=bool(miss[i]<lp.HOT),panel=bool(panel[i]),
                       stop=stop,missMm=round(float(miss[i]),6),
                       normal=n[i].round(8).tolist(),face=int(face[i]))
        records[name]=drawing
    return records


def verify(records):
    assert set(records)==PLACES.keys()
    for name,q in records.items():
        assert q['pixel']==PLACES[name]
        assert q['hit']==(name in ('both','core'))
        assert (q['panel'] and q['stop'] is None)==(name in ('panel','both'))
        if name=='between':
            assert q['panel'] and .34<q['stop']<.36
        if name in ('panel','between'):
            assert q['offset']>1.88 and q['missMm']>1.88
        if name in ('core','both'):
            assert 0<q['offset']<.2 and q['missMm']<.2
        L=q['layers']
        path=np.array(q['local'])
        a,f,b=path
        distances=[gap(L[part],p) for part,p in [('glass',a),('mirror',f),('glass',b)]]
        assert max(distances)<.00025,(name,distances)
        assert passes(L.get('core',[]),f,b)==q['hit']
        assert not passes(L.get('core',[]),a,f)
        R=np.array(q['basis'])
        start,fold,end=path@R[:,:2].T+np.array(q['origin'])
        np.testing.assert_allclose(R.T@R,np.eye(3),atol=2.e-8)
        n=np.array(q['normal'])
        light=rays.unit(fold-start)
        expected=light-2*(n@light)*n
        assert np.linalg.norm(expected-rays.unit(end-fold))<.00001
        for ell in L.values():
            assert ell and all(len(loop)>=3 for loop in ell)
        print(name,q['pixel'],'panel',q['panel'],'stop mm',q['stop'],'to source centre',q['missMm'],
              'mm, plane offset',q['offset'],'mm, sections',list(L),'max contact error',round(max(distances),6))


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    copy=args.add_mutually_exclusive_group()
    copy.add_argument('--preview',action='store_true')
    copy.add_argument('--drawings',action='store_true')
    cmd=args.parse_args()
    if cmd.preview or cmd.drawings:
        records=trace()
        verify(records)
        dest=section.RAW/'path-preview.js' if cmd.preview else DEST
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(PREFIX+json.dumps(records,separators=(',',':'),allow_nan=False)+';\n',encoding='utf-8')
        assert records==section.read(dest,PREFIX)
    else:
        verify(section.read(DEST,PREFIX))
