"""A fired, opaque fill in the original numeral recesses. All lengths are mm."""
from math import radians
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from library.trial.window import Finish
from scenes.studies.star_glass.study import AXIS,ZERO,EAST,CENTER,START
from scenes.studies.star_glass.lettering import _boundary
from ..form import land


def read(obj,index,lip):
    mesh=obj.data
    xyz=np.empty((len(mesh.vertices),3),dtype='f')
    mesh.vertices.foreach_get('co',xyz.ravel())
    x,y,z=((xyz-np.asarray(CENTER))@np.asarray([ZERO,EAST,AXIS]).T).T
    depth=166+land(z,lip)[0]-np.hypot(x,y)
    angle=np.arctan2(y,x)-radians(START+index)
    p=np.stack([166*np.arctan2(np.sin(angle),np.cos(angle)),z],axis=-1)
    top=abs(depth-.035)<.0002
    body=[]
    walls=[]
    upper=[]
    for f in mesh.polygons:
        xy=tuple(f.vertices)
        if all(top[j] for j in xy):
            upper.append(xy)
        elif any(top[j] for j in xy):
            assert len(xy)==4
            i=next(i for i in range(4) if top[xy[i]] and not top[xy[i-1]])
            walls.append(xy[i:]+xy[:i])
        else:
            body.append(xy)
    boundary=sorted(_boundary(upper))
    assert len(walls)==len(boundary)
    return xyz,p,body,walls,upper,boundary


def contains(pts,uv,edges):
    # Odd-even rule in developed coordinates. Retain the counters of a 0 or 8.
    x,y=pts.T
    result=np.zeros(len(pts),bool)
    ordered=np.argsort(y)
    sy=y[ordered]
    seg=uv[edges]
    limits=np.searchsorted(sy,seg[:,:,1])
    for (a,b),(j,k) in zip(seg,limits):
        block=ordered[min(j,k):max(j,k)]
        if len(block):
            edge=a[0]+(y[block]-a[1])*(b[0]-a[0])/(b[1]-a[1])
            result[block]^=(x[block]<edge)
    return result


def distance(pts,uv,edges):
    # A thin vertical wall above every outline gives exact closest points
    # to the straight segments between the original knots of each glyph.
    wall=np.vstack([np.column_stack((uv,np.full(len(uv),q))) for q in (-.2,.2)])
    sides=np.column_stack((edges,edges[:,::-1]+len(uv)))
    tree=BVHTree.FromPolygons(wall.tolist(),sides.tolist())
    near=np.array([tree.find_nearest((float(x),float(y),0.))[0] for x,y in pts])[:,:2]
    delta=pts-near
    d=np.linalg.norm(delta,axis=1)
    return d,delta/np.maximum(d[:,None],1.e-6)


def grid(uv,edges,pitch):
    x,y=uv.min(axis=0)
    u,v=uv.max(axis=0)
    row=np.arange(y+pitch*.39,v,pitch*.8660254)
    col=np.arange(x+pitch*.165,u,pitch)
    a,b=np.meshgrid(col,row)
    a[1::2]+=pitch/2
    pts=np.column_stack((a.ravel(),b.ravel()))
    pts=pts[contains(pts,uv,edges)]
    d,grad=distance(pts,uv,edges)
    keep=d>pitch*.24
    return pts[keep],d[keep],grad[keep]


def references(points,uv,upper,original):
    # Start on the old ruled surface, including its long straight side
    # spans. A second cylindrical surface over a chord would leave a split.
    flat=np.column_stack((uv,np.zeros(len(uv))))
    source=BVHTree.FromPolygons(flat.tolist(),upper,all_triangles=True)
    order=np.array([source.find_nearest((float(x),float(y),0.))[2] for x,y in points])
    ids=np.asarray(upper)[order]
    a,b,c=np.swapaxes(uv[ids],0,1)
    def cross(a,b):
        return a[:,0]*b[:,1]-a[:,1]*b[:,0]
    det=cross(b-a,c-a)
    v=cross(points-a,c-a)/det
    w=cross(b-a,points-a)/det
    weights=np.stack((1.-v-w,v,w),axis=-1)
    return np.einsum('ij,ijk->ik',weights,original[ids])


def triangulate(points,border):
    verts,_,faces,links,_,_=delaunay_2d_cdt(points.tolist(),border.tolist(),[],1,.000001,True)
    assert len(points)==len(verts)
    mapping=np.array([v[0] for v in links])
    tris=mapping[np.asarray(faces)]
    keep=contains(points[tris].mean(axis=1),points,border)
    front=tris[keep]
    assert set(_boundary(front.tolist()))==set(map(tuple,border))
    assert len(np.unique(front))==len(points)
    return front


def crown(obj,index,spec):
    old,uv,faces,walls,upper,edges=read(obj,index,spec['lip'])
    border=np.asarray(edges)
    cap=np.unique(upper)
    open_ids=np.setdiff1d(cap,border)
    old_id=np.full(len(old),-1,dtype=int)
    old_id[cap]=np.arange(len(cap))
    pitch=spec.get('pitchFill',.046)
    # Split the long side spans without moving either end, or the pocket floor.
    top=[*uv[cap]]
    xyz=[*old[cap]]
    outline=[]
    paths={}
    for a,b in edges:
        delta=uv[b]-uv[a]
        length=np.linalg.norm(delta)
        ids=[old_id[a]]
        for k in range(1,int(np.ceil(length/(pitch*1.36)))):
            t=k/np.ceil(length/(pitch*1.36))
            ids.append(len(top))
            top.append((1-t)*uv[a]+t*uv[b])
            xyz.append((1-t)*old[a].astype(float)+t*old[b])
        ids.append(old_id[b])
        paths[b,a]=ids[::-1]
        outline.extend(zip(ids,ids[1:]))
    rim=np.asarray(outline)
    top=np.asarray(top)
    xyz=np.asarray(xyz)
    from_edge=top[rim[:,1]]-top[rim[:,0]]
    from_edge/=np.linalg.norm(from_edge,axis=1)[:,None]
    edge_norm=np.zeros_like(top)
    side=np.column_stack((-from_edge[:,1],from_edge[:,0]))
    edge_norm[rim[:,0]]+=side
    edge_norm[rim[:,1]]+=side
    edge_norm/=np.maximum(np.linalg.norm(edge_norm,axis=1)[:,None],1.e-6)
    d=np.zeros(len(top))
    if len(open_ids):
        d[old_id[open_ids]],edge_norm[old_id[open_ids]]=distance(uv[open_ids],uv,border)
    # A staggered grid lets each face roll in two directions around the tip.
    pts,d2,grad2=grid(uv,border,pitch)
    base=references(pts,uv,upper,old)
    points=np.vstack([top,pts])
    position=np.vstack([xyz,base])
    depth=np.r_[d,d2]
    inward=np.vstack([edge_norm,grad2])
    tri=triangulate(points,rim)
    # Round off only the opaque fill. The blue glass still meets the entire
    # rim 35 microns below its own exterior. The counter keeps its opening.
    width=spec['widthFill']
    lift=spec['liftFill']
    fraction=np.maximum(0.,1.-depth/width)
    h=lift*(1.-fraction**2)
    slope=inward*(2.*lift/width*fraction[:,None])
    angle=points[:,0]/166+radians(START+index)
    radial=np.outer(np.cos(angle),ZERO)+np.outer(np.sin(angle),EAST)
    tangent=np.outer(-np.sin(angle),ZERO)+np.outer(np.cos(angle),EAST)
    rolled=land(points[:,1],spec['lip'])[1]
    normal=radial-slope[:,0,None]*tangent-np.outer(rolled+slope[:,1],AXIS)
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    position+=h[:,None]*radial
    target=np.r_[cap,np.arange(len(old),len(old)+len(points)-len(cap))]
    vertices=np.vstack([old,position[len(cap):]])
    vertices[cap]=position[:len(cap)]
    for a,b,c,d in walls:
        path=target[paths[a,b]]
        faces.extend((int(j),int(k),d) for j,k in zip(path,path[1:]))
        faces.append((b,c,d))
    n=len(faces)
    faces.extend(target[tri].tolist())
    mesh=obj.data
    mesh.clear_geometry()
    mesh.from_pydata(vertices.tolist(),[],faces)
    mesh.update()
    smooth=np.zeros(len(faces),bool)
    smooth[n:]=True
    mesh.polygons.foreach_set('use_smooth',smooth)
    split=np.zeros((len(mesh.loops),3),dtype='f')
    split[-tri.size:]=normal[tri.ravel()]
    mesh.normals_split_custom_set(split)
    mesh.update()
    obj['riseMicrons']=1000*lift
    obj['topTriangles']=len(tri)
    return len(mesh.loop_triangles)

def white():
    # Opaque fired powder polished to a glassy surface. The burnish and faint
    # bubbles affect the reflection while the ivory body scatters more broadly.
    g=Finish('SG · opal white figures')
    silica=g.noise(.211,2.1,distortion=.08)
    frit=g.noise(.103,1.81)
    pore=g.linear(g.noise(.059,1.92),9.,-6.64,True)
    wave=g.noise(.687,1.86)
    mix=g.linear(g.add(g.mul(silica,.78),g.mul(wave,.42)),1.64,-.466,True)
    tone=g.mix(mix,(.722,.556,.323,1),(.968,.872,.665,1))
    tone=g.mix(g.mul(pore,.48),tone,(.383,.244,.092,1))
    level=g.add(g.add(g.mul(wave,.89),g.mul(frit,.267)),g.mul(pore,-.439))
    gloss=g.add(g.linear(frit,.167,.031),g.mul(pore,.168))
    relief=g.node('Bump',.65,.0025)
    g.wire(relief.inputs['Height'],level)
    g.put('Normal',relief.outputs[0])
    g.put('Coat Normal',relief.outputs[0])
    g.put('Coat Roughness',gloss)
    g.put('Coat IOR',1.515)
    g.put('IOR',1.49)
    g.finish(tone,g.linear(silica,.205,.152),0.,.865)
    return g.material
