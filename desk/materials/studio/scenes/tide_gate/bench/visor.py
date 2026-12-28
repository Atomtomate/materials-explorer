"""Directional response of the installed three-slot reading lamp.

Measure a hypothetical white Lambertian receiver (no denoising) for the
same visible geometry under a constant opal and an angularly selective one.
The source is normalised on the projected southern unit hemisphere. A disc
of radius r with radial profile max(0,1-rho²/r²) has integral pi r² / 2.
"""
from argparse import ArgumentParser,Namespace
from pathlib import Path
from math import hypot,pi
import json

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .. import expose
from ..frame import U,V,Z
from ..dust import module as locker
from . import bracket,deck


def samples(s,record,n,stride):
    bracket.IGNORE.add(locker.PREFIX+locker.MOTES)
    tree,names=bracket.make_tree(s)
    dataset=record['parts']['aperture']
    obj=s.objects[dataset['name']]
    rotation=obj.matrix_world.to_3x3()
    assert (rotation@Vector((1,0,0))-U).length<1.e-6
    assert (rotation@Vector((0,1,0))-V).length<1.e-6
    assert (rotation@Vector((0,0,1))-Z).length<1.e-6
    disk=list(deck.aperture(Vector(dataset['centre']),n))
    plants=s.objects['T0 · Spray garden'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    garden=BVHTree.FromPolygons([plants.matrix_world@v.co for v in plants.data.vertices],
                              [list(p.vertices) for p in plants.data.polygons])
    points,views=[],[]
    for xy,name,p,normal in bracket.samples(s,tree,names,stride):
        if name=='planting':
            _,_,i,dist=garden.find_nearest(p)
            assert dist<.0001
            mat=plants.data.materials[plants.data.polygons[i].material_index].name
            name='bloom' if mat.endswith(('Marguerite','pollen')) else 'leaves'
        idx=len(points)
        points.append((xy,name,p.z))
        q=p+.00012*normal
        for source in disk:
            axis=q-source
            if axis.z>=0. or axis.dot(normal)>=0.:
                continue
            d=axis.length
            axis.normalize()
            if tree.ray_cast(q,-axis,d-.00006)[0] is not None:
                continue
            f=axis.z*normal.dot(axis)/(pi*d*d)
            views.append((idx,axis.dot(U),axis.dot(V),f*dataset['power']*dataset['area']/n))
    print('points',len(points),'segments',len(views),flush=True)
    return points,views


def profile(data,samples):
    idx,x,y,f=np.array(samples).T
    idx=idx.astype(int)
    names=np.array([p[1] for p in data])
    height=np.array([p[2] for p in data])
    counts=np.bincount(idx,minlength=len(data))
    result={}
    for k in sorted(set(names)):
        mask=names==k
        rays=names[idx]==k
        coeff=f[rays]
        if not len(coeff):
            continue
        def hist(a,b):
            return [n.tolist() for n in np.histogram(a[rays],bins=b,weights=coeff/coeff.sum())]
        loc=lambda c:round(float(c),5)
        entry=dict(points=int(mask.sum()),open=int(np.count_nonzero(counts[mask])),mean=loc(coeff.sum()/mask.sum()),
                   x=hist(x,np.linspace(-1.,1.,21)),y=hist(y,np.linspace(-1.,1.,21)),
                   z=[loc(a) for a in np.percentile(height[mask],[5,50,95])],
                   centroid=[loc(np.average(coord[rays],weights=coeff)) for coord in (x,y)])
        result[k]=entry
        print(k,entry['points'],entry['open'],entry['mean'],entry['z'],entry['centroid'],flush=True)
    return result


def compare(points,views,settings):
    idx,x,y,f=np.array(views).T
    idx=idx.astype(int)
    weights=np.ones_like(f)*(1.-sum(q[-1] for q in settings))
    for a,b,r,share in settings:
        assert hypot(a,b)+r<=1.+1.e-12 and r>0 and share>0
        weights+=2.*share/(r*r)*np.maximum(0.,1.-((x-a)**2+(y-b)**2)/(r*r))
    assert np.min(weights)>=0.
    u=np.bincount(idx,f,minlength=len(points))
    v=np.bincount(idx,f*weights,minlength=len(points))
    names=np.array([k for xy,k,z in points])
    result={}
    for k in sorted(set(names)):
        a,b=u[names==k],v[names==k]
        def q(row):
            return [float(v) for v in (row.mean(),*np.percentile(row,[50.,95.,99.]),row.max())]
        result[k]=dict(direct=q(a),trial=q(b),ratio=b.sum()/a.sum() if a.sum()>0. else None)
    return result


def run(ns):
    args=Namespace(view='inlet',width=1024,seed=1827,samples=1,bounces=4,ev=0.,lamps=['all'],groups=True,
                   without=['air','sky','water','city','ferry','cascade','port','gardens'],control=[],
                   fit=['clear','kite','cartridge'],fittings=['pivots','meridians','valve','stand','reader','cleat'],
                   craft=['sockets','wick','rain','bracket','footlight'])
    s,record=expose.assemble(args,'night')
    points,views=samples(s,record,ns.n,ns.stride)
    report=profile(points,views)
    stem=ns.dest/f'visor-{ns.stride}-{ns.n}'
    ns.dest.mkdir(exist_ok=True,parents=True)
    np.save(stem.with_suffix('.npy'),np.array(views),allow_pickle=False)
    r=dict(profile=report,layout=record['parts']['aperture'],cells=points,source=record['source'],
           hash=expose.digest(stem.with_suffix('.npy')))
    stem.with_suffix('.json').write_text(json.dumps(r,ensure_ascii=False)+'\n',encoding='utf8')


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('dest',type=Path)
    p.add_argument('--n',type=int,default=81)
    p.add_argument('--stride',type=int,default=4)
    run(p.parse_args())
