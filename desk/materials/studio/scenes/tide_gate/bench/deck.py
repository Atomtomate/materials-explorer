"""Light available under the moving lamp and on the landward windbreak.

No renderer. At identical image samples, compute the diffuse white response
to the new lower face only, including the metal lip and surrounding solids.
Check its geometric access to the dry locker as a separate diagnostic.
"""
from argparse import ArgumentParser,Namespace
import json
from pathlib import Path
from math import sin,cos,pi,sqrt
from collections import defaultdict,Counter
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .. import expose,iris,vault
from ..frame import U,V
from ..dust import module as locker
from . import bracket,clearance,paths


def aperture(centre,count):
    # Equal weight in each of the three slots. Stratify along the bar.
    assert count%3==0
    for i in range(count):
        x=iris.HALF*(2.*((i//3+.5)/(count/3.))-1.)
        y=(i%3-1)*iris.PITCH+iris.WIDTH*((i*.618033988749895)%1.-.5)
        yield centre+U*x+V*y


def geometry(s,record):
    # The upper contact is intentional. Check that the emitting plane itself
    # sits clear of every moving hinge and of the tied grass.
    name=record['parts']['aperture']['name']
    obj=s.objects[name]
    assert obj.lightgroup=='Pilot'
    checks=clearance.body(s,'bracket')
    deps=bpy.context.evaluated_depsgraph_get()
    moved=obj.evaluated_get(deps)
    pts=[moved.matrix_world@p.co for p in moved.data.vertices]
    faces=[tuple(f.vertices) for f in moved.data.polygons]
    disk=[list(f.vertices) for f in moved.data.polygons if moved.data.materials[f.material_index].name.endswith('lower opal')]
    assert len(disk)==3
    emit=BVHTree.FromPolygons(pts,disk)
    body=BVHTree.FromPolygons(pts,faces)
    other={}
    for o in s.objects:
        if o==obj or o.type!='MESH' or o.hide_render:
            continue
        ev=o.evaluated_get(deps)
        mesh=ev.data
        view=BVHTree.FromPolygons([ev.matrix_world@p.co for p in mesh.vertices],
                                  [tuple(f.vertices) for f in mesh.polygons])
        n=len(body.overlap(view))
        k=len(emit.overlap(view))
        if n or k:
            other[o.name]=dict(allFaces=n,emitting=k)
    return dict(other=other,arm=checks)


def powers(point,n,tree,apertures):
    values=[]
    origin=point+n*.00012
    for p in apertures:
        d=p-origin
        length=d.length
        axis=d.normalized()
        projected=axis.z*n.dot(axis)
        if axis.z<=0. or projected<=0.:
            continue
        if tree.ray_cast(origin,axis,length-.00006)[0] is not None:
            continue
        values.append(projected/(pi*length*length))
    return len(values),sum(values)/len(apertures)


def assess(s,r,ns):
    a=r['parts']['aperture']
    bodies=geometry(s,r)
    print('contacts',bodies['other'],flush=True)
    bracket.IGNORE.add(locker.PREFIX+locker.MOTES)
    tree,labels=bracket.make_tree(s)
    disk=list(aperture(Vector(a['centre']),ns.sub))
    stats=defaultdict(list)
    storage=[]
    for xy,label,point,n in bracket.samples(s,tree,labels,stride=ns.stride):
        count,coefficient=powers(point,n,tree,disk)
        result=coefficient*a['area']*a['power']
        stats[label].append([count,result])
        storage.append([*xy,label,count,result])
    levels={}
    for label,rows in stats.items():
        count,val=np.array(rows).T
        levels[label]=dict(sampled=len(rows),open=int((count>0).sum()),mean=float(val.mean()),
                           p50=float(np.median(val)),p95=float(np.percentile(val,95)),peak=float(val.max()))
        print(label,len(rows),levels[label]['open'],round(levels[label]['mean'],6),
              round(levels[label]['p95'],6),flush=True)
    dark=Counter()
    for pos,_,_ in locker.layout():
        p=Vector(locker.world(pos))
        for t in disk:
            if p.z>=t.z:
                dark['behind']+=1
                continue
            _,_,i,_=tree.ray_cast(p,(t-p).normalized(),(t-p).length-.00005)
            key=labels[i] if i is not None else 'open'
            dark[key]+=1
    print('lint',dark,flush=True)
    return dict(evidence=storage,levels=levels,hardware=bodies,disk=a,lint=dark)


def local(ns):
    args=Namespace(view='inlet',width=1024,seed=1827,samples=1,bounces=4,ev=0.,lamps=['all'],groups=True,
                   without=['air','sky','water','city','ferry','cascade','port','gardens'],control=[],
                   fit=['clear','kite','cartridge'],fittings=['pivots','meridians','valve','stand','reader','cleat'],
                   craft=['sockets','wick','rain',ns.arm,ns.light])
    s,r=expose.assemble(args,'night')
    report=assess(s,r,ns)
    report.update(source=r['source'],apertureSamples=ns.sub,stride=ns.stride,craft=args.craft)
    path=ns.dest/f'{ns.arm}-{ns.light}-{ns.stride}-{ns.sub}.json'
    path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    assert report['lint']['open']==0
    assert report['hardware']['other']['T0 · Reader bracket']['allFaces']>0
    for key,contact in report['hardware']['other'].items():
        assert key=='T0 · Reader bracket' and contact['emitting']==0, key


def screen(ns):
    args=Namespace(view='inlet',width=1024,seed=1827,samples=1,bounces=5,ev=0.,lamps=['all'],groups=True,
                   without=[],control=[],fit=ns.fit,fittings=ns.fittings,craft=ns.craft)
    s,r=expose.assemble(args,'dawn')
    from .occult import visibility
    cast,hidden=visibility(s,r)
    names=r['parts']['screen']
    panel=s.objects[names['face']]
    # Whole camera cone, including the new braces, must miss the windbreak.
    for obj in [panel,s.objects[names['spars']]]:
        t=s.camera.matrix_world.inverted()@obj.matrix_world
        for p in obj.data.vertices:
            x,y,z=t@p.co
            assert z>=0 or abs(x)>-z*(18./32) or abs(y)>-z*(18./32)*9./16
    report={}
    panel.data.calc_loop_triangles()
    for k,(az,el,energy,_,tint) in vault.KEY.items():
        d=paths.axis(az,el)
        normals=panel.matrix_world.to_3x3()
        stops=Counter()
        # Integrate projected area at the source centre, excluding cloth
        # under an opaque part. Do not equate it with light on the landing.
        direct=clear=area=0.
        for f in panel.data.loop_triangles:
            # A patch can twist. Its quad centre need not lie on either
            # actual triangle. Test at the two real area centroids.
            p=panel.matrix_world@(sum((panel.data.vertices[i].co for i in f.vertices),Vector())/3.)
            n=normals@f.normal
            area+=f.area
            if n.dot(d)<=0.:
                stops['back-facing']+=1
                continue
            direct+=n.dot(d)*f.area
            what=cast(p+.00015*n,d,650)[0]
            stops[what or 'open']+=1
            if not what:
                clear+=n.dot(d)*f.area
        measure=dict(totalArea=area,projected=direct,clear=clear,obstructions=stops)
        report[k]=measure
        print(k,round(area,4),round(direct,4),round(clear,4),stops.most_common(5),flush=True)
    (ns.dest/'exposure.json').write_text(json.dumps(dict(source=r['source'],screen=names,
        sky=report,craft=args.craft,omitted=hidden),indent=2,ensure_ascii=False)+'\n',encoding='utf8')


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--sub',type=int,default=81)
    parser.add_argument('--stride',type=int,default=5)
    parser.add_argument('--arm',choices=['shortarm','bracket','longarm'],default='bracket')
    parser.add_argument('--light',choices=iris.STATES,default='footlight')
    parser.add_argument('--screen',action='store_true')
    expose.fitting.arguments(parser)
    ns=parser.parse_args()
    ns.dest.mkdir(exist_ok=True,parents=True)
    if ns.screen:screen(ns)
    else:local(ns)


if __name__=='__main__':
    main()
