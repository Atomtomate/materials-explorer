"""Visibility and irradiance around the reader's undercut before choosing a window."""
from argparse import ArgumentParser,Namespace
from pathlib import Path
from collections import Counter
import json
from math import pi
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .. import expose,skirt
from ..dust import module as locker
from . import bracket


def lenses(owner,sub):
    rows=skirt.slots(owner)
    for i,face in sorted(rows.items()):
        pts=[owner.matrix_world@owner.data.vertices[k].co for k in face.vertices]
        n=(owner.matrix_world.to_3x3()@face.normal).normalized()
        for a in range(sub):
            for b in range(sub):
                u,v=(a+.5)/sub,(b+.5)/sub
                p=pts[0].lerp(pts[1],u).lerp(pts[3].lerp(pts[2],u),v)
                yield i,p,n,face.area/(sub*sub)


def coverage(tree,p,normal,disk):
    # Direct integrated source-to-point coupling before tint and receiver
    # reflectance. Include only the outward hemisphere of a one-sided light.
    for i,t,n,_ in disk:
        d=p-t
        if d.dot(n)<=0.:
            continue
        length=d.length
        d.normalize()
        response=1. if normal is None else -normal.dot(d)
        if response<=0.:
            continue
        if tree.ray_cast(t+d*.000012,d,length-.00012)[0] is not None:
            continue
        yield i,d.dot(n)*response/(pi*length*length)


def run(ns):
    args=Namespace(view='inlet',width=1024,seed=1827,samples=1,bounces=4,ev=0.,lamps=['all'],groups=True,
                   without=['air','sky','water','city','ferry','cascade','port','gardens'],control=[],
                   fit=['clear','kite','cartridge'],fittings=['pivots','meridians','valve','stand','reader','cleat'],
                   craft=['sockets','wick','rain','bracket','footlight'])
    s,record=expose.assemble(args,'night')
    scale=record['parts']['aperture']['before']*skirt.PERCENT
    owner=s.objects['T0 · Oil reader']
    disk=list(lenses(owner,ns.sub))
    bracket.IGNORE.add(locker.PREFIX+locker.MOTES)
    tree,names=bracket.make_tree(s)
    plants=s.objects['T0 · Spray garden'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    garden=BVHTree.FromPolygons([plants.matrix_world@v.co for v in plants.data.vertices],
                              [list(p.vertices) for p in plants.data.polygons])
    points,views=[],[]
    for xy,name,p,normal in bracket.samples(s,tree,names,ns.stride):
        if name=='planting':
            _,_,i,dist=garden.find_nearest(p)
            assert dist<.0001
            mat=plants.data.materials[plants.data.polygons[i].material_index].name
            name='bloom' if mat.endswith(('Marguerite','pollen')) else 'leaves'
        response=np.zeros(64)
        for i,k in coverage(tree,p,normal,disk):
            response[i]+=k*scale/(ns.sub**2)
        points.append((xy,name))
        views.append(response)
    names=np.array([p[1] for p in points])
    rows=np.stack(views)
    expected=rows[:,skirt.SECTORS].mean(axis=1)
    result={}
    for name in sorted(set(names)):
        mask=names==name
        values=expected[mask]
        avg=rows[mask].mean(axis=0)
        q=np.percentile(values,[50.,95.,99.])
        result[name]=dict(points=len(values),lit=int(np.count_nonzero(values)),
                          mean=float(values.mean()),quantiles=q.tolist(),bySector=avg.tolist())
        print(name,len(values),np.count_nonzero(values),round(values.mean(),6),np.round(q,6),
              'best',int(np.argmax(avg)),round(float(avg.max()),5),flush=True)
    visible=Counter(i for i,w in coverage(tree,s.camera.location,None,disk))
    offsets={}
    for dx in (-.127,0.,.127):
        for dz in (-.095,0.,.095):
            p=s.camera.location+Vector((dx,0,dz))
            offsets[str((dx,dz))]=sum(i in skirt.SECTORS for i,w in coverage(tree,p,None,disk))
    print('offsets',offsets,flush=True)
    passed=Counter(i for pos,_,_ in locker.layout()
                   for i,w in coverage(tree,Vector(locker.world(pos)),None,disk))
    leaks=sum(passed[i] for i in skirt.SECTORS)
    print('observer',visible,'locker',sorted(passed),leaks,flush=True)
    print('most favourable',sorted(map(int,np.argsort(result['bloom']['bySector'])[-15:])),flush=True)
    design=skirt.build(s,record['parts']['wick'],record['parts']['aperture'])
    print('bare outlet',design,flush=True)
    checks=dict(observer=visible,nearby=offsets,lint=passed,leaks=leaks,groups=result,source=record['source'],outlet=design,
                stride=ns.stride,n=ns.sub,lintPaths=len(list(locker.layout()))*ns.sub**2*len(skirt.SECTORS))
    ns.dest.mkdir(exist_ok=True,parents=True)
    name=ns.dest/f'petals-{ns.stride}-{ns.sub}.json'
    name.write_text(json.dumps(checks,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    assert not leaks and all(i not in visible for i in skirt.SECTORS)
    assert not any(offsets.values())


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('dest',type=Path)
    p.add_argument('--sub',type=int,default=2)
    p.add_argument('--stride',type=int,default=4)
    run(p.parse_args())
