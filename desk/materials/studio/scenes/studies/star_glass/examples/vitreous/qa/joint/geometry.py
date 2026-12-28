"""Measure the joint in the saved, uncut geometry. No fits are inferred from a render.

Run after qa.inspection. The inspection file keeps the first four scenes and
their geometry unchanged. The additional four cameras use the recut lettering.
Read only the two instrument collections, without modifying the file.
"""
from collections import Counter
import json
from math import radians
import bpy
import numpy as np
from mathutils import Matrix
from scenes.studies.star_glass.study import ZERO,EAST,CENTER,START,AXIS
from ...form import land
from ... import render
from ..fills import read

SOURCE=render.WORK/'Star-glass-workbench.blend'
LIMIT=.0002
LIP=.805
Z=2.683
UP=np.asarray(AXIS,dtype=float)
UP/=np.linalg.norm(UP)
N=np.asarray(Matrix.Rotation(radians(START+40),3,AXIS)@ZERO,dtype=float)
N-=UP*N.dot(UP)
N/=np.linalg.norm(N)
T=np.cross(UP,N)
BASIS=np.asarray([ZERO,EAST,AXIS])
CUT=np.asarray([T,N,UP])
D0=166.+float(land(np.asarray([Z]),LIP)[0][0])


def vertices(obj):
    assert not obj.modifiers
    assert np.allclose(obj.matrix_world,np.eye(4),rtol=0.,atol=.000001)
    data=obj.data
    xyz=np.empty((len(data.vertices),3),'f')
    data.vertices.foreach_get('co',xyz.ravel())
    return xyz


def boundaries(mesh):
    ids=np.empty(len(mesh.loops),'i')
    starts=np.empty(len(mesh.polygons),'i')
    mesh.loops.foreach_get('vertex_index',ids)
    mesh.polygons.foreach_get('loop_start',starts)
    return ids,starts,np.diff(np.r_[starts,len(ids)])


def key(pts):
    # Rotate the smallest vertex to the front. Preserve winding.
    items=[x.tobytes() for x in pts]
    a=items.index(min(items))
    return b''.join(items[a:]+items[:a])


def pairs(obj,refit):
    xyz=vertices(obj)
    x,y,z=((xyz-np.asarray(CENTER))@BASIS.T).T
    depth=166.+land(z,LIP)[0]-np.hypot(x,y)
    ids,starts,sizes=boundaries(obj.data)
    zone=(z>-1.)&(z<5.55)
    bottom=zone&(abs(depth-.115)<LIMIT)
    rim=zone&(abs(depth-(.035 if refit else 0.))<LIMIT)
    floors=(sizes==3)&np.logical_and.reduceat(bottom[ids],starts)
    sides=(sizes==4)&(np.add.reduceat(bottom[ids].astype('i'),starts)==2)&(np.add.reduceat(rim[ids].astype('i'),starts)==2)
    rows=ids[starts[floors,None]+np.arange(3)]
    edge=ids[starts[sides,None]+np.arange(4)]
    print('Host faces on numbered band',len(rows),len(edge),flush=True)
    # Blender may choose different diagonals for a wall and its reverse.
    # Record the actual tessellated faces as well as the design polygons.
    owner=np.empty(len(obj.data.loop_triangles),'i')
    obj.data.loop_triangles.foreach_get('polygon_index',owner)
    tri=np.empty((len(owner),3),'i')
    obj.data.loop_triangles.foreach_get('vertices',tri.ravel())
    actual=Counter(map(key,xyz[tri[sides[owner]]]))
    return Counter(map(key,xyz[rows])),Counter(map(key,xyz[edge])),actual


def area(pts):
    v=pts.astype(float)
    a=v[:,1:-1]-v[:,:1]
    b=v[:,2:]-v[:,:1]
    return np.linalg.norm(np.cross(a,b),axis=-1).sum()*.5


def audit(group,refit):
    obj={o.get('pieceId'):o for o in group.objects if 'pieceId' in o}
    assert len(obj)==574
    floor,wall,triangles=pairs(obj['equator.face'],refit)
    stats=[]
    separated=[]
    for i in range(0,360,10):
        part=obj['equator.number'+str(i)]
        vertices(part)
        xyz,p,body,walls,upper,edges=read(part,i,LIP)
        body=xyz[np.asarray(body)]
        walls=xyz[np.asarray(walls)]
        assert body.shape[1]==3
        assert walls.shape[1]==4
        expected=Counter(map(key,body[:,::-1]))
        assert not (expected-floor),(i,len(expected-floor))
        floor.subtract(expected)
        if refit:
            upright=Counter(map(key,walls[:,::-1]))
            assert not (upright-wall),(i,len(upright-wall))
            wall.subtract(upright)
            polys=np.array([len(f.vertices)==4 for f in part.data.polygons])
            tess=np.array([tuple(f.vertices) for f in part.data.loop_triangles if polys[f.polygon_index]])
            assert len(tess)==2*len(walls)
            # If Blender tessellates a wall along different diagonals, the
            # two skins agree along the edges. At the intersection the
            # surfaces can differ slightly along the local face normal.
            faces=xyz[tess].reshape(-1,2,3,3)
            for pair in faces:
                rev=[key(t[::-1]) for t in pair]
                count=sum(h in triangles for h in rev)
                assert count in (0,2)
                if count==2:
                    continue
                points=np.unique(pair.reshape(-1,3),axis=0).astype(float)
                assert points.shape==(4,3)
                centre=points.mean(axis=0)
                axes=np.linalg.svd(points-centre,full_matrices=False)[2]
                proj=(points-centre)@axes.T
                # Express the two diagonal heights along the least-squares normal.
                order=np.argsort(np.arctan2(proj[:,1],proj[:,0]))
                a,b,c,d=proj[order]
                m=np.column_stack(((c-a)[:2],(b-d)[:2]))
                t,u=np.linalg.solve(m,(b-a)[:2])
                assert 0<t<1 and 0<u<1
                gap=(a+t*(c-a))-(b+u*(d-b))
                separated.append((i,abs(gap[2])*1000))
        stats.append([i,len(body),len(walls),area(body),area(walls)])
    assert not any(floor.values())
    if refit:
        assert not any(wall.values())
    print(group.name,'all numbers and then the 40 alone')
    print(np.round(np.sum(stats,axis=0)[1:],7),np.round(stats[4][1:],7),flush=True)
    if separated:
        hh=np.array(separated)
        print('Differences at tessellated wall diagonals',len(hh),'40',sum(hh[:,0]==40),
              'separation in microns',np.percentile(hh[:,1],[50,95,100]))
    return obj,stats,separated


def traces(obj,level,role):
    # Intersect the actual triangles with an axial plane, retaining the
    # connected paths in their true order around both shoulders of each cut.
    xyz=(vertices(obj).astype(float)-np.asarray(CENTER))@CUT.T
    data=obj.data
    tri=np.empty((len(data.loop_triangles),3),dtype='i')
    data.loop_triangles.foreach_get('vertices',tri.ravel())
    above=xyz[:,2]>=level
    signs=above[tri]
    crossing=signs.any(axis=1)&~signs.all(axis=1)
    ids=tri[crossing]
    mask=above[ids]
    pairs=np.stack((ids,np.roll(ids,-1,axis=1)),axis=2)
    entries=pairs[mask!=np.roll(mask,-1,axis=1)]
    segments=np.sort(entries,axis=1).reshape(-1,2,2)
    points=xyz[segments]
    a,b=points.transpose(2,0,1,3)
    s=(level-a[:,:,2])/(b[:,:,2]-a[:,:,2])
    slice_xy=(a+(b-a)*s[:,:,None])[:,:,:2]
    region=(np.abs(slice_xy[:,:,0])<=6.)&(slice_xy[:,:,1]>(165.94 if role=='glass' else 165.23))
    keep=region.all(axis=1)
    nodes={}
    links={}
    for ids,v in zip(segments[keep],slice_xy[keep]):
        left,right=map(tuple,ids)
        for vertex,other,q in ((left,right,v[0]),(right,left,v[1])):
            nodes[vertex]=(q[0],D0-q[1])
            links.setdefault(vertex,[]).append(other)
    paths=[]
    while links:
        ends=[k for k in links if len(links[k])==1]
        k=min(ends or links,key=nodes.get)
        run=[]
        first=k
        while k in links:
            run.append(nodes[k])
            adjacent=links.pop(k)
            k=next((target for target in adjacent if target in links),None)
            if k is None and not ends and first in adjacent:
                run.append(run[0])
        paths.append(np.asarray(run)*1000.)
    paths.sort(key=lambda c:c[:,0].min())
    assert len(paths)==(4 if role=='white' else 1),(role,len(paths),[p.shape for p in paths])
    if role!='white':
        assert paths[0][0,0]<-4400 and paths[0][-1,0]>4400
    return paths


def values(path,x):
    a=path[:-1]
    b=path[1:]
    cross=(a[:,0]<=x)!=(b[:,0]<=x)
    p=a[cross]
    q=b[cross]
    return np.sort(p[:,1]+(x-p[:,0])*(q[:,1]-p[:,1])/(q[:,0]-p[:,0]))


def draw(obj):
    glass,=traces(obj['equator.face'],Z,'glass')
    metal,=traces(obj['equator.silver'],Z,'metal')
    ivory=traces(obj['equator.number40'],Z,'white')
    residual=[]
    data=[]
    for stroke in ivory:
        lo,hi=np.percentile(stroke[:,0],[0,100])
        x=(lo+hi)*.5
        a,b=values(stroke,x)
        floor,=values(glass,x)
        backing,=values(metal,x)
        # Stay 6 microns inside each edge. Some vertical walls project
        # more than one intersection in this tangent coordinate system.
        for test in np.arange(lo+6,hi-6,1.):
            front,base=values(stroke,test)
            bed,=values(glass,test)
            residual.append(abs(base-bed))
        datum=1000.*(D0-np.sqrt(D0**2-(.001*x)**2))
        sample=np.array([lo,hi,x,hi-lo,a-datum,b-a,b-datum,backing-floor])
        print('Extent, centre, span, return, thickness, depth, blue left (microns)',np.round(sample,3))
        data.append(np.round(sample,3).tolist())
    print('Maximum local seat residual (microns)',max(residual),'at',len(residual),'probes')
    assert max(residual)<.00001
    return dict(widths=data,glass=glass.round(3).tolist(),metal=metal.round(3).tolist(),
                ivory=[path.round(3).tolist() for path in ivory],
                samples=len(residual))


def main():
    with bpy.data.libraries.load(str(SOURCE),link=False) as (available,section):
        section.collections=['02 · Star glass','02 · Star glass · precision']
    control,fit=section.collections
    old,previous,_=audit(control,False)
    obj,current,separation=audit(fit,True)
    result=dict(height=Z,datum=D0,control=draw(old),fit=draw(obj))
    for label,table in (('control',previous),('fit',current)):
        result[label]['contacts']=[row[:3]+[round(value,8) for value in row[3:]] for row in table]
    if separation:
        delta=np.array(separation)
        result['fit']['diagonals']=dict(count=len(delta),forty=int(sum(delta[:,0]==40)),maxUm=float(delta[:,1].max()))
    # Repeat the check after aligning the invisible wall diagonal.
    from .fired import bind
    host=obj['equator.face'].data
    top=vertices(obj['equator.number40']).copy()
    bind(obj,True)
    _,matched,off=audit(fit,True)
    assert not off and previous[4][1:3]==[309,233]
    assert matched==current and current[4][1:3]==[1378,504]
    assert np.array_equal(top,vertices(obj['equator.number40']))
    after=draw(obj)
    assert after['widths']==result['fit']['widths']
    result['joint']=after
    result['joint']['pairedTriangles']=sum(row[1]+2*row[2] for row in matched)
    assert result['joint']['pairedTriangles']==113800
    assert len(host.materials)==2 and len(host.loop_triangles)==1029260
    js='window.StarGlassSeat='+json.dumps(result,separators=(',',':'))+';\n'
    (render.WORK/'joint-data.js').write_text(js,encoding='utf-8')
    print('Recorded transverse traces through 40')


if __name__=='__main__':
    main()
