"""Direct physical comparison. One worker, two tight borders, no full-scene export."""
import argparse
import json
from pathlib import Path
import math
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import harbour as H
import aerostat as ship
from inspect_ship import exercise,validate
from paths import Surface,strips,dot,read,dump
from screen import split,blocked,hull,weighted

SHADOW=[240,286,976,352]


def through_box(p,r,t,lo,hi):
    inv=1./np.where(np.abs(r)>1.e-12,r,1.e-12)
    a,b=(lo-p)*inv,(hi-p)*inv
    enter=np.maximum(.0005,np.min(np.stack([a,b]),axis=0).max(1))
    leave=np.minimum(t,np.max(np.stack([a,b]),axis=0).min(1))
    return np.flatnonzero(leave>enter)


def first_hits(objects,p,r,maxdist,deps):
    t=maxdist.copy()
    hit=np.full(len(p),-1)
    names=[]
    for obj in objects:
        evaluated=obj.evaluated_get(deps)
        mat=evaluated.matrix_world
        box=np.asarray([tuple(mat@Vector(c)) for c in evaluated.bound_box])
        lo,hi=box.min(0),box.max(0)
        ids=through_box(p,r,t,lo,hi)
        if not len(ids):
            continue
        tree=BVHTree.FromObject(obj,deps)
        transform=mat.inverted()
        lin=transform.to_3x3()
        names.append(obj.name)
        for i in ids:
            origin=transform@Vector(p[i]+r[i]*.0005)
            direction=lin@Vector(r[i])
            k=direction.length
            _,_,_,dist=tree.ray_cast(origin,direction,k*float(t[i]))
            if dist is not None and .0005+dist/k<t[i]:
                t[i]=.0005+dist/k
                hit[i]=len(names)-1
    return hit,t,names


def mesh_audit(scene,col,dest):
    sample=strips(Surface(dest),4,'quiet')
    p,r,w=split(sample)
    deps=bpy.context.evaluated_depsgraph_get()
    hits,t,names=first_hits(col.objects,p,r,np.full(len(p),500.),deps)
    ok=hits>=0
    assert np.any(ok)
    def surface(obj):
        if obj.type!='MESH' or obj.hide_render or obj.name in col.objects:
            return False
        if obj.name=='Water · Open tide':
            return False
        for mat in obj.data.materials:
            if not mat or not mat.use_nodes:
                return True
            if any(n.type=='OUTPUT_MATERIAL' and n.inputs['Surface'].is_linked for n in mat.node_tree.nodes):
                return True
        return False
    # Conservative. Count all intervening non-volume geometry, even glass.
    other=[o for o in scene.objects if surface(o)]
    occ,_,blockers=first_hits(other,p[ok],r[ok],t[ok],deps)
    clear=ok.copy()
    clear[ok]=occ<0
    claim=blocked(p,r,hull(150.,48.,.405))
    def totals(mask):
        j=sample[:,2].astype(int)*3+sample[:,3].astype(int)
        numerator=np.bincount(j,weights=w*mask,minlength=12)
        denom=np.bincount(j,weights=w,minlength=12)
        return dict(samples=len(p),hits=mask.sum(),share=mask.mean(),
                    fresnelShare=weighted(mask,w),byStrip=(numerator/denom).reshape(4,3))
    record=dict(ellipsoid=totals(claim),prop=totals(ok),clear=totals(clear),
        intercepted={n:int(np.sum(hits==i)) for i,n in enumerate(names)},
        priorHits={n:int(np.sum(occ==i)) for i,n in enumerate(blockers) if np.any(occ==i)},
        normalModel='quiet, deterministic 4 x 4, nominal smooth directions',
        grid=['tread','mosaic','return'])
    dump(dest/'raycheck.json',record)
    print("Physical hits",np.sum(ok),np.sum(clear),weighted(clear,w),flush=True)


def check_water(scene,dest):
    water=scene.objects['Water · Open tide'].data
    water.calc_loop_triangles()
    m=np.load(dest/'boundary.npz')
    for key,collection,attr in [('xyz',water.vertices,'co'),('normals',water.vertex_normals,'vector'),
                              ('triangles',water.loop_triangles,'vertices')]:
        v=m[key]
        tab=np.zeros_like(v)
        collection.foreach_get(attr,tab.ravel())
        assert np.array_equal(tab,v)


def build(dest):
    scene,rec,expose=H.assemble()
    before=expose.signatures(scene)
    ref=read(dest/'open.json')
    for key in ('mood','view','camera','device','version','seed','samples','volumeBounces','lights',
                'exposure','clampIndirect','natural','fit','fittings','craft','source','lightgroups',
                'objects','materials','faces','vertices','clip','size','fullSize'):
        assert ref[key]==json.loads(json.dumps(rec[key])),key
    exercise(scene)
    existing=set(scene.objects)
    token=ship.apply(scene)
    bpy.context.view_layer.update()
    record=validate(token)
    assert set(scene.objects)-existing==set(token.objects)
    assert expose.signatures(scene)==before
    check_water(scene,dest)
    mesh_audit(scene,token,dest)
    rec.update(prop=json.loads(json.dumps(record,default=lambda v:v.tolist())),
               addedFiles={f:H.digest(H.HERE/f) for f in ('fly.py','aerostat.py','inspect_ship.py')},
               withPropFaces=sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH'),
               withPropObjects=len(scene.objects))
    return scene,rec,expose,token


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest',type=Path,default=H.SCRATCH)
    parser.add_argument('--shots',nargs='*',choices=('ship','shadow'),default=[])
    args=parser.parse_args()
    s,rec,expose,token=build(args.dest)
    for tag in args.shots:
        l,t,r,b=H.BORDER if tag=='ship' else SHADOW
        s.render.border_min_x,s.render.border_max_x=l/1024,r/1024
        s.render.border_min_y,s.render.border_max_y=(576-b)/576,(576-t)/576
        s.render.use_crop_to_border=s.render.use_border=True
        row=dict(rec,clip=[l,t,r,b],size=[r-l,b-t])
        H.render(s,row,expose,args.dest,tag)
    ship.restore(token)
    bpy.context.view_layer.update()
    assert len(s.objects)==rec['objects'] and len(bpy.data.materials)==rec['materials']
    check_water(s,args.dest)
    print('Restored',len(s.objects),'objects, original materials and water boundary',flush=True)


if __name__=="__main__":
    main()
