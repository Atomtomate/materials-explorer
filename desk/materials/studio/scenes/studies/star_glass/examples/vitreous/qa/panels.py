"""Form both sides of each 0.115 mm seat on the true arc of the dial."""
from math import radians
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
from scenes.studies.star_glass.study import AXIS,ZERO,EAST,CENTER,START
from scenes.studies.star_glass.lettering import _boundary
from .. import study
from ..form import land
from .fills import read,contains,distance,grid,triangulate,white

R=166.
ORIGIN=np.asarray(CENTER)
BASIS=np.array([ZERO,EAST,AXIS])
X=(np.arange(5,25)*.3125-4.5)*(np.pi*R/180)
Y=np.r_[np.linspace(-1.,4.2,14),np.linspace(4.35,5.55,9)]


def project(p,index,lip,depth,grad=None):
    a=p[:,0]/R+radians(START+index)
    z=p[:,1]
    h,m=land(z,lip)
    r=R+h-depth
    direction=np.outer(np.cos(a),ZERO)+np.outer(np.sin(a),EAST)
    point=ORIGIN+r[:,None]*direction+np.outer(z,AXIS)
    normal=direction-np.outer(m,AXIS)
    if grad is not None:
        tangent=np.outer(-np.sin(a),ZERO)+np.outer(np.cos(a),EAST)
        normal-=tangent*(R/r*grad[:,0])[:,None]+np.outer(grad[:,1],AXIS)
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    return point.astype('f'),normal.astype('f')


def outlines(o,index,lip):
    # The existing glyph sides contain both straight strokes and sampled
    # curves. Insert knots on long strokes before bending the enamel.
    old,uv,_,_,_,edges=read(o,index,lip)
    path={}
    p=[]
    first=[]
    for a,b in edges:
        path[a]=len(p)
        first.append(len(p))
        steps=int(np.ceil(np.linalg.norm(uv[a]-uv[b])/.115))
        p.extend(uv[a]+(uv[b]-uv[a])*(k/steps) for k in range(steps))
    e=np.arange(len(p))+1
    e[np.r_[first[1:],len(p)]-1]=[path[b] for a,b in edges]
    rim=np.stack((np.arange(len(p)),e),axis=1)
    return np.array(p),rim


def xy(x,y):
    i,j=np.meshgrid(x,y,indexing='ij')
    return np.column_stack((i.ravel(),j.ravel()))


def glass_plan(p,rim):
    # The perimeter retains the same points as the old sector and is shared
    # with the neighbouring surface. Everything inside this rectangle is new.
    grid_xy=xy(X,Y)
    binder=grid_xy[np.any((grid_xy==grid_xy.min(axis=0))|(grid_xy==grid_xy.max(axis=0)),axis=1)]
    x=np.linspace(X[0],X[-1],len(X)*2-1)[1:-1]
    z=np.r_[np.linspace(-1,4.2,27),Y[-9:]][1:-1]
    interior=xy(x,z)
    field=~contains(interior,p,rim)
    fine,_,_=grid(p,rim,.139)
    pool=interior[field]
    clear,_=distance(pool,p,rim)
    points=np.vstack([p,binder,pool[clear>.036],fine])
    rows,_,faces,links,_,_=delaunay_2d_cdt(points.tolist(),rim.tolist(),[],0,.000003,True)
    assert len(rows)==len(points)
    index=np.array([v[0] for v in links])
    tri=index[np.asarray(faces)]
    inside=contains(points[tri].mean(axis=1),p,rim)
    floor=tri[inside]
    assert set(_boundary(floor.tolist()))==set(map(tuple,rim))
    return points,len(binder),tri[~inside],floor


def face_plan(p,rim,index,spec):
    # The rim is shared with the blue glass. The top may rise by less than
    # the 35 microns left above the edge. The outline itself never moves.
    pts,d,grad=grid(p,rim,spec['pitchFill'])
    points=np.vstack([p,pts])
    front=triangulate(points,rim)
    side=p[rim[:,1]]-p[rim[:,0]]
    side=np.column_stack((-side[:,1],side[:,0]))/np.linalg.norm(side,axis=1)[:,None]
    tangent=side.copy()
    tangent[rim[:,1]]+=side
    tangent/=np.maximum(np.linalg.norm(tangent,axis=1)[:,None],1.e-6)
    rise=spec['liftFill']
    width=spec['widthFill']
    slope=np.maximum(0.,1.-np.r_[np.zeros(len(p)),d]/width)
    height=rise*(1.-slope**2)
    derivative=(2.*rise*slope/width)[:,None]*np.vstack([tangent,grad])
    xyz,normal=project(points,index,spec['lip'],.035-height,derivative)
    return xyz,normal,front


def number(o,index,spec,stations,base,material):
    p,rim=outlines(o,index,spec['lip'])
    lip=spec['lip']
    points,k,outer,bottom=glass_plan(p,rim)
    assert k==len(stations)
    # Share position arrays for every actual floor and its vertical return.
    top,tangent=project(points,index,lip,0.)
    floor,_=project(points,index,lip,.115)
    white_xyz,white_normal,tri=face_plan(p,rim,index,spec)
    floor_ids=np.unique(bottom)
    local=np.full(len(points),-1,dtype=int)
    local[floor_ids]=np.arange(len(floor_ids))
    assert np.array_equal(floor_ids[:len(p)],np.arange(len(p)))
    table=np.unique(outer)
    assert np.array_equal(table[:len(p)+k],np.arange(len(p)+k))
    new=np.r_[np.arange(len(p)),table[len(p)+k:]]
    vertices=np.vstack([top[new],white_xyz[:len(p)],floor[floor_ids]])
    u=np.empty(len(points),int)
    u[len(p):len(p)+k]=stations
    u[new]=base+np.arange(len(new))
    mouth=base+len(new)+np.arange(len(p))
    start=base+len(new)+len(p)
    hole=start+local[bottom]
    def wall(a,b):
        return np.column_stack((a[rim[:,0]],a[rim[:,1]],b[rim[:,1]],b[rim[:,0]]))
    corners=np.r_[u[outer].ravel(),wall(u,mouth).ravel(),wall(mouth,start+rim[:,0]).ravel(),hole.ravel()]
    sizes=np.r_[np.full(len(outer),3),np.full(2*len(p),4),np.full(len(bottom),3)]
    smooth=np.zeros((len(corners),3),'f')
    smooth[:outer.size]=tangent[outer.ravel()]
    # The ivory and blue meet along the same edges in reverse order.
    primary=np.arange(len(p))
    sides=wall(primary+len(white_xyz),primary)
    filled=np.vstack([white_xyz,floor[floor_ids]])
    ids=np.r_[tri.ravel(),sides.ravel(),(local[bottom[:,::-1]]+len(white_xyz)).ravel()]
    counts=np.r_[np.full(len(tri),3),np.full(len(p),4),np.full(len(bottom),3)]
    n=np.zeros((len(ids),3),'f')
    n[:tri.size]=white_normal[tri.ravel()]
    study._bulk(o.data,filled,ids,np.r_[0,np.cumsum(counts)[:-1]],n)
    o['riseMicrons']=spec['liftFill']*1000
    o['topTriangles']=len(tri)
    if material:
        o.data.materials[0]=material
    return vertices,corners,sizes,smooth


def fit(objects,spec):
    mesh=objects['equator.face'].data
    v=np.empty((len(mesh.vertices),3),dtype='f')
    ids=np.empty(len(mesh.loops),dtype='i')
    starts=np.empty(len(mesh.polygons),dtype='i')
    normal=np.empty((len(ids),3),dtype='f')
    mesh.vertices.foreach_get('co',v.ravel())
    mesh.loops.foreach_get('vertex_index',ids)
    mesh.polygons.foreach_get('loop_start',starts)
    mesh.corner_normals.foreach_get('vector',normal.ravel())
    sizes=np.diff(np.r_[starts,len(ids)])
    x,y,z=((v-ORIGIN)@BASIS.T).T
    angle=np.degrees(np.arctan2(y,x))-START
    tile=(np.rint(angle/10.).astype(int)%36)
    along=((angle+5.)%10.-5.)*(np.pi*R/180.)
    box=(along>=X[0]-.0002)&(along<=X[-1]+.0002)&(z>=Y[0]-.0002)&(z<=Y[-1]+.0002)
    remove=np.logical_and.reduceat((box&(np.hypot(x,y)>165.81))[ids],starts)
    keep=~np.repeat(remove,sizes)
    perimeter=np.intersect1d(ids[~keep],ids[keep])
    # Sort by integer stations. Decimal rounding is ambiguous at the half unit.
    station=np.rint((along[perimeter]/(np.pi*R/180.)+4.5)/.3125).astype(int)
    order=np.lexsort((z[perimeter],station,tile[perimeter]))
    stations=perimeter[order].reshape(36,-1)
    assert stations.shape==(36,82)
    grid_xy=xy(X,Y)
    binder=grid_xy[np.any((grid_xy==grid_xy.min(axis=0))|(grid_xy==grid_xy.max(axis=0)),axis=1)]
    assert np.abs(np.stack((along[stations],z[stations]),axis=2)-binder).max()<.0002
    xyz=[v]
    c=[ids[keep]]
    norm=[normal[keep]]
    blocks=[sizes[~remove]]
    mat=white() if spec.get('opal') else None
    count=len(v)
    for i,sector in enumerate(stations):
        o=objects['equator.number'+str(i*10)]
        vertex,corner,span,surface=number(o,i*10,spec,sector,count,mat)
        xyz.append(vertex)
        c.append(corner)
        norm.append(surface)
        blocks.append(span)
        count+=len(vertex)
    # Keep the actual glass and silver interfaces at their existing end of
    # the vertex array. The check compares all 686,592 covered triangles.
    hidden=len(objects['equator.silver'].data.vertices)-4*2304
    indices=np.concatenate(c)
    live=np.zeros(count,bool)
    live[indices]=True
    order=np.r_[np.flatnonzero(live[:len(v)-hidden]),np.arange(len(v),count),np.arange(len(v)-hidden,len(v))]
    assert len(order)==live.sum()
    lookup=np.full(count,-1,int)
    lookup[order]=np.arange(len(order))
    study._bulk(mesh,np.vstack(xyz)[order],lookup[indices],
                np.r_[0,np.cumsum(np.concatenate(blocks))[:-1]],np.vstack(norm))
