"""Confirm that every part of the assembly bears on a closed island."""
from collections import defaultdict, Counter
import json
from check import fitting, bpy, BVHTree, Vector, OUT, np, collection, check_mesh


def components(o):
    data=o.data
    xyz=np.empty((len(data.vertices),3),'f')
    data.vertices.foreach_get('co',xyz.ravel())
    parent=list(range(len(xyz)))
    def root(k):
        while parent[k]!=k:
            k=parent[k]
        return k
    for edge in data.edges:
        i,j=(root(v) for v in edge.vertices)
        if i!=j:
            parent[max(i,j)]=min(i,j)
    triangles=defaultdict(list)
    for tri in data.loop_triangles:
        ids=tuple(tri.vertices)
        triangles[root(ids[0])].append(ids)
    for key,faces in triangles.items():
        ids,local=np.unique(np.array(faces),return_inverse=True)
        triangles=local.reshape(-1,3)
        p=xyz[ids].astype(float)
        a,b,c=(p-p.mean(axis=0))[triangles.T]
        volume=np.sum(np.cross(a,b)*c)/6.
        assert volume>1.e-9,(o.name,key,volume)
        yield (o.name.split(' · ')[-1],key,p.min(axis=0),p.max(axis=0),
               BVHTree.FromPolygons(p.tolist(),triangles.tolist(),all_triangles=True),p[0])


def inside(point,solid):
    aim=Vector((.4527,-.1937,.567)).normalized()
    p=Vector(point)
    passes=0
    while passes<300:
        p=solid.ray_cast(p,aim,601.)[0]
        if p is None:
            return passes%2==1
        p+=aim*.0001
        passes+=1
    raise ValueError('Repeated coincident intersection')


def main():
    m=fitting()
    group=collection(bpy.context.scene,'Check support')
    shapes,trees,base=m._forms(group,m._palette())
    parts=[]
    for obj in shapes:
        check_mesh(obj)
        parts+=list(components(obj))
    lower=np.array([p[2] for p in parts])
    upper=np.array([p[3] for p in parts])
    connections=defaultdict(set)
    ground=set()
    for i,(_,_,lo,hi,mesh,start) in enumerate(parts):
        if lo[2]<-11.8:
            ground.add(i)
        hits=np.all((upper[:i]>=lo)&(lower[:i]<=hi),axis=1)
        for j in np.nonzero(hits)[0].tolist():
            _,_,lo2,hi2,other,start2=parts[j]
            if (mesh.overlap(other) or
                (np.all((lo>=lo2)&(hi<=hi2)) and inside(start,other)) or
                (np.all((lo2>=lo)&(hi2<=hi)) and inside(start2,mesh))):
                connections[i].add(j)
                connections[j].add(i)
    reached=set(ground)
    while True:
        follow=set.union(reached,*(connections[i] for i in reached))
        if follow==reached:
            break
        reached=follow
    free=set(range(len(parts)))-reached
    proof=dict(components=len(parts),islands=len(ground),reached=len(reached),trees=trees,
               members=Counter(p[0] for p in parts),
               detached=[(parts[i][0],parts[i][1],parts[i][5].tolist()) for i in free])
    print(proof)
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'support.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
    assert not free


if __name__=='__main__':
    main()
