"""Second occlusion audit on exposed stone. The nominal survey grid is untouched."""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import module as lamp
from check_mount import candidates
from survey import roles,LENS
from paths import flat_project,Q,SKEW,DEPTH


def exposed_targets(count=32):
    # The first pre-render sample at v=.40 is inside the dark edge.
    # Solve again within the same camera columns at clean Y offsets.
    grid=roles(count)
    p=grid['p'].copy()
    offsets=[.46,.52,.63]
    want=np.linspace(758.5,937.5,count)
    for j in range(4):
        rows=np.flatnonzero(grid['label']==j).reshape(3,count)
        for indices,v in zip(rows,offsets):
            lo,hi=np.full(count,.9),np.full(count,5.)
            for _ in range(38):
                m=.5*(lo+hi)
                left=flat_project(m,j,v,DEPTH[j])[0]<want
                lo,hi=np.where(left,m,lo),np.where(left,hi,m)
            p[indices,0]=lo
            p[indices,1]=Q[j]+SKEW*(lo-.9)+v
            assert np.max(np.abs(flat_project(lo,j,v,DEPTH[j])[0]-want))<.00001
    return p,grid['n'],grid['label'],offsets


def audit(scene):
    pts,normals,labels,offsets=exposed_targets()
    lens=np.array([tuple(lamp.point(((i+.5)/6-.5)*LENS[0],0.,((j+.5)/6-.5)*LENS[1]))
               for i in range(6) for j in range(6)])
    start=np.repeat(lens,len(pts),0)
    target=np.tile(pts,(36,1))
    vecs=target-start
    lengths=np.linalg.norm(vecs,axis=1)
    dirs=vecs/lengths[:,None]
    tmax=lengths-.00035
    ray=[(Vector(p+d*.000015),Vector(d)) for p,d in zip(start,dirs)]
    trees=dict(candidates(scene,start,target))
    old=lamp.Body()
    lamp.clamp(old)
    lamp.head(old,lamp.Body())
    hood=lamp.PREFIX+'Brass sector lamp'
    shades={'broad':BVHTree.FromPolygons(old.v,old.f,all_triangles=False),'grille':trees.pop(hood)}
    # Reject joints and bevels. A point has to be on the actual nominal
    # limestone face with a consistent surface normal.
    rock=trees['Water · Limestone']
    onStone=np.zeros(len(pts),bool)
    covered=np.zeros_like(onStone)
    for i,(p,n) in enumerate(zip(pts,normals)):
        q,d,f,dist=rock.find_nearest(Vector(p))
        if dist>.00035 or d.dot(Vector(n))<.995:
            continue
        onStone[i]=True
        a,b=Vector(p+.025*n),Vector(-n)
        for name,tree in trees.items():
            if name=='Water · Limestone':
                continue
            if tree.ray_cast(a,b,.02535)[3] is not None:
                covered[i]=True
                break
    keep=onStone&~covered
    def roleCount(mask):
        return np.bincount(labels[mask],minlength=8)
    used=roleCount(keep)
    assert np.min(used)>20
    roles=np.tile(labels,36)
    active=np.tile(keep,36)
    indices=np.flatnonzero(active)
    def hits(tree):
        d=np.full(len(start),np.inf)
        for i in indices:
            p,n=ray[i]
            value=tree.ray_cast(p,n,float(tmax[i]))[3]
            if value is not None and value<tmax[i]:
                d[i]=value
        return d
    names=list(trees)
    obstruction=np.stack([hits(tree) for tree in trees.values()])
    near=obstruction.min(0)
    who=obstruction.argmin(0)
    def count(mask):
        return np.bincount(roles[active&mask],minlength=8)
    result={}
    for name,obj in shades.items():
        limit=hits(obj)
        closed=limit<near
        clear=np.isinf(limit)&np.isinf(near)
        summary={'housing':count(closed),'clear':count(clear)}
        for j,key in enumerate(names):
            n=count((who==j)&~closed&~clear)
            if np.sum(n):
                summary[key]=n
        assert np.array_equal(sum(summary.values()),36*used)
        result[name]=dict(byRole=summary,clearShare=summary['clear']/(36*used),
            admitted=1.-summary['housing']/(36*used))
    return dict(planOffsets=offsets,originalPoints=len(pts),nearJointOrBevel=roleCount(~onStone),
        obscuredEndpoint=roleCount(covered),accepted=used,raysPerTarget=36,poseTolerance=.00035,
        endpointProbe=.025,retainedRays=len(indices),**result)
