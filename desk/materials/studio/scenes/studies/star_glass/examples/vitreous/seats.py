"""Cut conforming seats for 36 applied markers. Coordinates are developed millimetres."""
from math import radians
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
from scenes.studies.star_glass.study import AXIS,ZERO,EAST,CENTER,START
from scenes.studies.star_glass.machined import turned
from .form import land

RADIUS=166.
STEPS=8
SEAT=.190
CORNERS=np.array([(0,-2.06),(1.05,0),(0,2.06),(-1.05,0)])
OUTLINE=np.vstack([np.linspace(a,b,STEPS,endpoint=False)
                   for a,b in zip(CORNERS,np.roll(CORNERS,-1,axis=0))])


def project(i,xy,h,width):
    x,z=xy.T
    z=z+2.10
    a=x/RADIUS+radians(START+i+5)
    radial=np.outer(np.cos(a),ZERO)+np.outer(np.sin(a),EAST)
    rise,slope=land(z,width)
    points=np.array(CENTER)+(RADIUS+rise+h)[:,None]*radial+np.outer(z,AXIS)
    normal=radial-np.outer(slope,AXIS)
    normal/=np.linalg.norm(normal,axis=-1)[:,None]
    return points.astype('f'),normal.astype('f')


def head(obj,i,width):
    # The underside and the cut floor use identical caps. The rim rises from
    # a taper, narrows to a wire and then steps down into a small gold trough.
    profile=[(-SEAT,1.),(-.062,.996),(.008,.996),(.027,.976),(.073,.844),
             (.079,.816),(.079,.772),(.056,.724),(.050,.698),(.050,.677),(.070,.625)]
    outline=np.vstack([s*OUTLINE for _,s in profile]+[[(0,0),(0,-.85),(0,.85)]])
    h=np.r_[np.repeat([h for h,_ in profile],len(OUTLINE)),-SEAT,.092,.092]
    points,_=project(i,outline,h,width)
    n=len(OUTLINE)
    centre=len(points)-3
    lo,hi=centre+1,centre+2
    faces=[(centre,j,(j-1)%n) for j in range(n)]
    for k in range(0,centre-n,n):
        faces.extend((k+j,k+(j+1)%n,k+n+(j+1)%n,k+n+j) for j in range(n))
    k=centre-n
    for j in range(n):
        ridge=hi if STEPS<=j<3*STEPS else lo
        faces.append((k+j,k+(j+1)%n,ridge))
    faces.extend([(k+STEPS,hi,lo),(k+3*STEPS,lo,hi)])
    mesh=obj.data
    mesh.clear_geometry()
    mesh.from_pydata(points.tolist(),[],faces)
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
    mesh.set_sharp_from_angle(angle=radians(12))
    turned(obj,CENTER,AXIS)
    obj['socketDepth']=SEAT


def mortise(verts,indices,normal,sizes,width):
    """Retriangulate just the four grid columns at each marker, before closing the glass."""
    d=verts-np.asarray(CENTER)
    height=d@AXIS
    angle=(np.degrees(np.arctan2(d@EAST,d@ZERO))-START)%360.
    local=angle%10-5
    radial=np.hypot(d@EAST,d@ZERO)
    upper=RADIUS+land(height,width)[0]
    starts=np.r_[0,np.cumsum(sizes)[:-1]]
    area=(local>=-.7501)&(local<=.5001)&(height>=-.6002)&(height<=4.5002)
    region=area&(abs(radial-upper)<.0002)
    cut=np.logical_and.reduceat(region[indices],starts)
    # The surrounding knots, the shared ten-degree seam and the face outside
    # the pocket stay exactly where the original degree engraving put them.
    n=STEPS*4
    ids=np.flatnonzero(region)
    order=np.lexsort((np.round(height[ids],3),np.round(angle[ids],4)))
    panels=ids[order].reshape(36,5,15)
    assert np.count_nonzero(cut)==36*4*14*2
    x=np.arange(5)*.3125-.75
    z=np.r_[-.6+.4*np.arange(13),4.35,4.50]
    grid=np.stack((np.repeat(np.radians(x)*RADIUS,15),np.tile(z-2.1,5)),axis=1)
    np.testing.assert_allclose(local[panels],np.broadcast_to(x[:,None],panels.shape),atol=.00005)
    np.testing.assert_allclose(height[panels],np.broadcast_to(z,panels.shape),atol=.0001)
    plan=np.vstack((grid,1.060*OUTLINE))
    paths=[list(range(len(grid),len(plan)))]
    _,_,tri,sources,_,owners=delaunay_2d_cdt(plan.tolist(),[],paths,0,.0001,True)
    # No extra point may be introduced on a shared edge.
    assert len(sources)==len(plan) and all(len(src)==1 for src in sources)
    tri=np.asarray([tuple(sources[j][0] for j in t) for t,owner in zip(tri,owners) if not owner])
    skip=np.repeat(cut,sizes)
    positions=[verts]
    faces=[indices[~skip]]
    smooth=[normal[~skip]]
    counts=[sizes[~cut]]
    next_id=len(verts)
    for k,panel in enumerate(panels):
        # The mouth leads into a tiny bevel and a taper to the exact floor.
        profile=[(0.,1.060),(-.062,1.009),(-SEAT,1.)]
        coords=np.vstack([s*OUTLINE for _,s in profile]+[[(0.,0.)]])
        h=np.r_[np.repeat([h for h,_ in profile],n),-SEAT]
        points,normals=project(k*10,coords,h,width)
        positions.append(points)
        rim=np.arange(next_id,next_id+n)
        top=np.r_[panel.ravel(),rim][tri]
        faces.append(top.ravel())
        original=verts[panel.ravel()].astype(float)-np.asarray(CENTER)
        axial=original@AXIS
        direction=original-np.outer(axial,AXIS)
        direction/=np.linalg.norm(direction,axis=1)[:,None]
        values=direction-np.outer(land(axial,width)[1],AXIS)
        values/=np.linalg.norm(values,axis=1)[:,None]
        smooth.append(np.vstack([values,normals[:n]])[tri.ravel()])
        counts.append(np.full(len(top),3))
        wall=[]
        for a in (rim,rim+n):
            b=a+n
            wall.extend(zip(np.roll(a,1),a,b,np.roll(b,1)))
        floor=next_id+3*n
        edge=rim+2*n
        base=np.stack((np.full(n,floor),np.roll(edge,1),edge),axis=-1)
        faces.extend((np.array(wall).ravel(),base.ravel()))
        counts.extend((np.full(2*n,4),np.full(n,3)))
        smooth.append(np.zeros((11*n,3),dtype='f'))
        next_id+=len(points)
    indices=np.concatenate(faces)
    live=np.zeros(next_id,dtype=bool)
    live[indices]=True
    lookup=np.cumsum(live)-1
    return (np.vstack(positions)[live],lookup[indices],np.vstack(smooth),
            np.concatenate(counts),lookup)

