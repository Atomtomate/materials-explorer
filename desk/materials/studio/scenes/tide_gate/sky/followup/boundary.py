"""How much empty space can we cut without clipping any nonzero density?"""
from collections import Counter, defaultdict
from itertools import product
import numpy as np
from .. import tight
from . import cone


def coincidences(bank):
    """Conservative coplanar overlap test using exact binary coordinates.

    Compare primitive integer plane equations, then reject disjoint face
    bounds. In the cube case the face bounds are the faces themselves.
    """
    def candidates(points,faces):
        buckets = defaultdict(list)
        p = np.asarray(points)
        for i,row in enumerate(bank):
            world = (p*row[3:]+row[:3])*4096
            assert np.array_equal(world,world.astype(np.int64))
            for f in faces:
                v = world[list(f)].astype(np.int64)
                n = np.cross(v[1]-v[0],v[2]-v[0])
                n //= np.gcd.reduce(n)
                if n[np.flatnonzero(n)[0]]<0:
                    n = -n
                assert (v@n==v[0]@n).all()
                buckets[(*n,v[0]@n)].append((i,v.min(axis=0),v.max(axis=0)))
        hits = []
        for faces in buckets.values():
            for j,(b,lo,hi) in enumerate(faces):
                for a,p,q in faces[:j]:
                    if np.all(np.maximum(lo,p)<=np.minimum(hi,q)):
                        hits.append([a,b])
        return dict(facePairs=len(hits),objectPairs=len(set(map(tuple,hits))),indices=hits)
    cube = np.array(list(product((-1,1),repeat=3)))
    faces = [np.flatnonzero(row==sign) for row in cube.T for sign in (-1,1)]
    return dict(cube=candidates(cube,faces),tight=candidates(*tight.mesh_data()))


def planes():
    xyz,faces = tight.mesh_data()
    xyz = np.asarray(xyz)
    edges = Counter((i,j) for f in faces for i,j in zip(f,f[1:]+f[:1]))
    assert len(edges)==288 and all(edges[j,i]==1 and edges[i,j]==1 for i,j in edges)
    assert len(xyz)-len(edges)//2+len(faces)==2
    limits,volume = [],0.
    for face in faces:
        p = xyz[face]
        normal = np.cross(p[1]-p[0],p[2]-p[0])
        normal /= np.linalg.norm(normal)
        h = normal@p[0]
        assert h>=1.-1.e-12
        assert np.max(xyz@normal)<=h+1.e-12 and np.max(np.abs(p@normal-h))<1.e-12
        limits.append((normal,h))
        volume += np.sum(np.cross(p[1:-1],p[2:])@p[0])/6.
    return limits,float(volume)


def clip_cube(p,v):
    a,b = (-1-p)/v,(1-p)/v
    return np.minimum(a,b).max(axis=1),np.maximum(a,b).min(axis=1)


def clip(limits,p,d,box):
    w = (p-box[:3])/box[3:]
    v = d/box[3:]
    lo,hi = clip_cube(w,v)
    k = (hi>lo)&(hi>0)
    start,end,v = lo[k],hi[k],v[k]
    yield np.where(k,lo,0.),np.where(k,hi,0.)
    for n,h in limits:
        if np.count_nonzero(n)==1:
            continue
        vel = v@n
        a = h-w@n
        # The parallel case is harmless inside the half-space.
        dt = a/np.where(vel==0,1,vel)
        start = np.where(vel<0,np.maximum(start,dt),start)
        end = np.where(vel>0,np.minimum(end,dt),end)
        end[(vel==0)&(a<0)] = 0.
    lo[k],hi[k] = start,end
    valid = k&(hi>lo)
    yield np.where(valid,lo,0.),np.where(valid,hi,0.)
    t,r,q = cone.closest(p,d,box)
    hit = (r<1)&(t>0)
    half = np.sqrt(np.maximum(0.,1-r*r))/q
    assert np.all(~hit|valid)
    assert np.all(lo[hit]<=t[hit]-half[hit]+1e-8)
    assert np.all(hi[hit]>=t[hit]+half[hit]-1e-8)
    yield np.where(hit,t-half,0.),np.where(hit,t+half,0.)


def coverage(bank,directions):
    """Clip camera rays against empty boundaries before any other geometry."""
    limits,volume = planes()
    summary = dict(rays=len(directions),vertices=96,faces=50,localVolume=volume)
    counts = np.zeros((3,4))
    for k in range(0,len(directions),8192):
        chunk = directions[k:k+8192]
        bounds = [list(clip(limits,cone.EYE,chunk,row)) for row in bank]
        for j,ranges in enumerate(zip(*bounds)):
            low,high = np.stack(ranges,axis=-1)
            order = np.argsort(low,axis=-1)
            lo = np.take_along_axis(low,order,axis=1)
            hi = np.take_along_axis(high,order,axis=1)
            last = np.maximum.accumulate(hi,axis=1)
            spans = np.maximum(hi[:,1:]-np.maximum(last[:,:-1],lo[:,1:]),0.)
            union = (hi[:,0]-lo[:,0]).sum()+spans.sum()
            counts[j] += [(hi>lo).sum(),((hi>lo).any(axis=1)).sum(),(hi-lo).sum(),union]
    for label,(hits,rays,total,union) in zip(("cube","tight","ellipsoid"),counts):
        summary[label] = dict(hits=int(hits),rays=int(rays),metresPerRay=float(total/len(directions)),
                              unionMetresPerRay=float(union/len(directions)))
    return summary
