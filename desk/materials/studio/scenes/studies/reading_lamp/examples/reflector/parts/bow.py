"""Trace the narrow, warm rectangle up the evaluated dome in the fixed room.

This is geometry, not a render. It uses neither the BRDF nor the texture
normal, and tests for occlusion by room objects before hitting the panel.
"""
import argparse
import json
from types import SimpleNamespace
import bpy
import numpy as np
from mathutils import Vector
from scenes.studies.reading_lamp.examples.fitting import render as rig,trial
from scenes.trial.workshop import project
from . import dome,window,turn,press as study


def body(mesh):
    xyz=dome.coordinates(mesh).astype(float)
    normals=np.empty_like(xyz,dtype='f')
    mesh.vertices.foreach_get('normal',normals.ravel())
    station,=np.nonzero((abs(xyz[:,2]-4)<.00001)&(xyz[:,0]>48)&(abs(xyz[:,1])<.00001))[0]
    first=station+dome.STEPS
    n=3*dome.STEPS
    rows=(len(xyz)-(352-39)*dome.STEPS)//n
    assert rows in (119,159)
    def select(data):
        return data[first:first+rows*n].reshape(rows,n,3)
    return select(xyz),window.unit(select(normals).astype(float))


def record(scene,graph,shade):
    T=shade.matrix_world
    eye=np.array(T.inverted()@scene.camera.matrix_world.translation)
    a=np.arctan2(eye[1],eye[0])
    p,n=body(shade.data)
    theta=(np.arctan2(p[0,:,1],p[0,:,0])-a+np.pi)%(2*np.pi)-np.pi
    take=(theta>0)&(theta<np.pi/2)
    order=np.argsort(theta[take])
    p=p[:,take][:,order]
    n=n[:,take][:,order]
    v=window.unit(p-eye)
    d=np.sum(v*n,axis=2,keepdims=True)
    rays=v-2*n*d
    q=p.reshape(-1,3)
    rays=rays.reshape(-1,3)
    lights=dict(window.lights(scene,T,q,rays))
    key='Rim.001'
    depth=lights[key]
    good=(depth<1e8)&(depth<=np.min(np.stack(list(lights.values())),axis=0))&(d.ravel()<0)
    offset=.007
    first=int(good.sum())
    for i in np.flatnonzero(good):
        u=T.to_3x3()@Vector(rays[i])
        start=T@Vector(q[i])+u*offset
        hit,*_=scene.ray_cast(graph,start,u,distance=float(depth[i]-offset))
        if hit:
            good[i]=False
    valid=good.reshape(p.shape[:2])
    def xy(v):
        u,w=project(T@Vector(v))
        return [round(6*(1664*u-1336),3),round(6*(936*w-266),3)]
    result=[]
    for i,row in enumerate(valid):
        if not np.any(row):
            continue
        spans=[]
        inside=np.flatnonzero(row)
        for group in np.split(inside,1+np.flatnonzero(np.diff(inside)>1)):
            a,b=int(group[0]),int(group[-1])
            spans.append([xy(p[i,a]),xy(p[i,b]),b-a+1])
        result.append([round(float(p[i,:,2].mean()),5),spans])
    assert len(result)>12
    return dict(name=key,candidates=first,direct=int(good.sum()),rows=result)


def trace(version):
    config=SimpleNamespace(settings=study.resolve(None),samples=28,threads=1)
    room,root=rig.Stage().prepare('dawn',1664,config)
    trial.apply(root,'revised')
    study.apply(root,version)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    shade=turn.parts(root)['shade'].evaluated_get(graph)
    result=record(room,graph,shade)
    rows=result['rows']
    assert all(len(s)==1 for _,s in rows)
    mid=np.array([[(a+b)/2 for a,b in zip(*s[0][:2])] for _,s in rows])
    j=mid[:,0].argmax()
    print(version,result['candidates'],'aimed,',result['direct'],'visible on',len(rows),'rings')
    print('Outer return at h',rows[j][0],'mm')
    print('Low, right limit, high',mid[[0,j,-1]].round(2).tolist())
    window.DEST.mkdir(exist_ok=True,parents=True)
    (window.DEST/('bend-'+version+'.json')).write_text(json.dumps(result,separators=(',',':'))+chr(10))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trials',nargs='+',choices=['arcgold','broadgold','roundgold','highgold','dropgold'])
    args=parser.parse_args()
    for version in args.trials:
        trace(version)
