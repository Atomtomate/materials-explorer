"""Accelerated solid occlusion for solar probes at the four steps.

The light may arrive from anywhere in the finite solar or lunar disk.
Cull triangles against an enclosure of that whole cone, then compare the
first intersections with Blender's evaluated scene before accepting a map.
"""
from collections import Counter
from math import sin,radians
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from . import occult,photons as P
from .paths import opaque


def range_ratio(a,c,delta):
    assert c>delta
    vals=[(a+u*delta)/(c+v*delta) for u in (-1,1) for v in (-1,1)]
    return min(vals),max(vals)


def bounds(box,key):
    """Cover both the short underwater chord and displaced finite disc."""
    x0,x1,y0,y1=box
    a,b,c=key['direction']
    offset=2*sin(radians(.25*key['angle']))+2.e-6
    rx=range_ratio(a,c,offset)
    ry=range_ratio(b,c,offset)

    def filter(pts,ids):
        x,y,z=pts.T
        # XY enclosure is convex for each height. Model a vertical-sided
        # chamber below the water and an expanding frustum above it.
        # Overlap either one. Triangles straddling a boundary are retained.
        def allside(m):
            return np.all(m[ids],axis=1)
        wet=~(allside(z>.09)|allside(z< -1.12)|
              allside(x<x0)|allside(x>x1)|allside(y<y0)|allside(y>y1))
        high=~allside(z<-.09)
        for t,lo,hi,rng in ((x,x0,x1,rx),(y,y0,y1,ry)):
            left,right=rng
            high&=~(allside(t-left*z<lo-abs(.1*left))|
                    allside(t-right*z>hi+abs(.1*right)))
        return wet|high
    return filter


class Solid:
    def __init__(self,scene,record,box):
        self.reference,self.hidden=occult.visibility(scene,record)
        deps=bpy.context.evaluated_depsgraph_get()
        reduce=bounds(box,record['natural'])
        pts,faces=[],[]
        names=[]
        self.kept={}
        self.total=0
        count=0
        for obj in scene.objects:
            if obj.type!='MESH' or obj.name in self.hidden:
                continue
            assert not obj.hide_render and any(opaque(m) for m in obj.data.materials)
            evaluated=obj.evaluated_get(deps)
            mesh=evaluated.data
            if not len(mesh.polygons):
                continue
            coords=np.empty((len(mesh.vertices),3),'f')
            mesh.vertices.foreach_get('co',coords.ravel())
            world=np.asarray(evaluated.matrix_world,dtype='d')
            coords=coords@world[:3,:3].T+world[:3,3]
            mesh.calc_loop_triangles()
            triangles=np.empty((len(mesh.loop_triangles),3),np.int32)
            mesh.loop_triangles.foreach_get('vertices',triangles.ravel())
            self.total+=len(triangles)
            filtered=triangles[reduce(coords,triangles)]
            if not len(filtered):
                continue
            ix,map_to=np.unique(filtered.ravel(),return_inverse=True)
            pts.append(coords[ix])
            faces.append(map_to.reshape((-1,3))+count)
            names.extend([obj.name]*len(filtered))
            count+=len(ix)
            self.kept[obj.name]=len(filtered)
        self.names=names
        v=np.vstack(pts).tolist()
        f=np.vstack(faces).tolist()
        self.tree=BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0.)
        print('Kept',len(f),'of',self.total,'triangles in',len(self.kept),'objects',flush=True)

    def test(self,key,box,n=2048):
        x0,x1,y0,y1=box
        rng=np.random.default_rng(945)
        pts=np.stack([rng.uniform(x0,x1,n),rng.uniform(y0,y1,n),rng.uniform(-.041,.041,n)],axis=1)
        air=np.stack(P.sun(key['azimuth'],key['elevation'],key['angle'],(n,),rng),axis=1)
        water=np.stack([rng.uniform(.97,4.96,n),rng.uniform(2.49,7.43,n),rng.uniform(-1.,-.12,n)],axis=1)-pts
        observed={}
        for name,travel in (('air',air),('water',water)):
            hits,misses,bad=[],0,[]
            for p,d in zip(pts,travel):
                start,vec=Vector(p),Vector(d)
                limit=700. if name=='air' else vec.length
                vec.normalize()
                true,where,_=self.reference(start,vec,limit)
                point,_,face,distance=self.tree.ray_cast(start,vec,limit)
                if (true is None)!=(point is None):
                    bad.append(dict(at=list(p),aim=list(d),object=true,fast=self.names[face] if point else None))
                elif point is not None:
                    hits.append((point-where).length)
                else:
                    misses+=1
            worst=max(hits,default=0.)
            observed[name]=dict(hit=len(hits),clear=misses,disagree=len(bad),maxMetres=worst)
            print(name,observed[name],flush=True)
            assert not bad,bad[:3]
            assert worst<.02,(name,worst)
        return observed

    def trace(self,origins,directions,distances,labels=False):
        cast=self.tree.ray_cast
        xyz=zip(*(np.asarray(x).ravel().tolist() for x in origins))
        uvw=zip(*(np.asarray(x).ravel().tolist() for x in directions))
        samples=np.asarray(distances).ravel()
        ids=np.fromiter((hit if (hit:=cast(p,d,l)[2]) is not None else -1
                         for p,d,l in zip(xyz,uvw,samples.tolist())),dtype='i',count=len(samples))
        counts=None
        if labels:
            counts=Counter(self.names[i] for i in ids[ids>=0])
        return ids.reshape(np.shape(distances))<0,counts
