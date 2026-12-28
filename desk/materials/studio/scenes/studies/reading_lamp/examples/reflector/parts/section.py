"""Cut the evaluated metal, sleeve and optical stack through both axes.

Run from Studio. Writes only a small numerical section to the study's
scratch directory. It does not open a scene file or render the room.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path
import bpy
import numpy as np

from scenes.studies.reading_lamp.examples.fitting import check
from scenes.studies.reading_lamp import render
from . import dressed as study,turn
from .gauge import HEAD, local

DEST=render.SCRATCH/'reflector'/'sections'


def contours(section,index):
    """Segments come from split loop triangles. Connect them using the
    actual mesh-edge IDs so nearby parallel lips never fuse by accident.
    """
    plane=section[:,1]
    plane[np.abs(plane)<.00004]=0
    side=plane[index]<0
    ids=index[side.any(axis=1)&(~side).any(axis=1)]
    a=np.stack((ids,np.roll(ids,-1,axis=1)),axis=-1).reshape(-1,2)
    a=a[(plane[a[:,0]]<0)!=(plane[a[:,1]]<0)]
    keys=np.sort(a,axis=1)
    # A true crossing through a vertex sits on several edges.
    for j in (0,1):
        stop=plane[keys[:,j]]==0
        keys[stop,1-j]=keys[stop,j]
    hit,labels=np.unique(keys,axis=0,return_inverse=True)
    lo,hi=section[hit[:,0]],section[hit[:,1]]
    jump=lo[:,1]-hi[:,1]
    t=np.divide(lo[:,1],jump,out=np.zeros_like(jump),where=jump!=0)
    coords=lo[:,[0,2]]+t[:,None]*(hi-lo)[:,[0,2]]
    adjacency=defaultdict(set)
    for i,j in labels.reshape(-1,2):
        if i!=j:
            adjacency[i].add(j)
            adjacency[j].add(i)
    assert all(len(e)==2 for e in adjacency.values())
    paths=[]
    while adjacency:
        origin=next(iter(adjacency))
        q=[origin]
        last=origin
        while True:
            nxt=min(adjacency[last])
            adjacency[last].remove(nxt)
            adjacency[nxt].remove(last)
            if not adjacency[last]:
                del adjacency[last]
            if nxt==origin:
                del adjacency[origin]
                break
            q.append(nxt)
            last=nxt
        line=coords[q]
        # Eliminate only points on the same straight patch, to 0.00005 mm.
        left=np.roll(line,1,axis=0)
        right=np.roll(line,-1,axis=0)
        u=right-left
        v=line-left
        distance=np.abs((u[:,0]*v[:,1]-u[:,1]*v[:,0]))/np.maximum(np.linalg.norm(u,axis=1),1e-8)
        keep=np.where(distance>.00005)[0]
        if len(keep)>2:
            line=line[keep]
        paths.append(np.round(line,4).tolist())
    return paths


def trace(recipe):
    root=study.experiment(check.setup(),version=recipe)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    p=turn.parts(root)
    inv=p['shade'].matrix_world.inverted()
    off=np.array(inv@p['bulb'].matrix_world.translation)
    x=-off[:2]/np.linalg.norm(off[:2])
    matrix=np.array([[x[0],x[1],0],[-x[1],x[0],0],[0,0,1]])
    result={}
    for k in HEAD:
        if k not in p:
            continue
        obj=p[k].evaluated_get(graph)
        v=local(obj,inv)@matrix.T
        data=obj.data
        data.calc_loop_triangles()
        ids=np.empty((len(data.loop_triangles),3),dtype='i')
        data.loop_triangles.foreach_get('vertices',ids.ravel())
        result[k]=contours(v,ids)
        print(k,len(result[k]),'loops',sum(map(len,result[k])),'stations')
    offset=(matrix@off)[[0,2]]
    return {'version':recipe,'offsetMm':np.round(offset,4).tolist(),'section':result}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jobs',nargs='+',choices=study.TRIALS)
    args=parser.parse_args()
    DEST.mkdir(parents=True,exist_ok=True)
    for name in args.jobs:
        item=trace(name)
        (DEST/(name+'.json')).write_text(json.dumps(item,separators=(',',':'))+chr(10))
        print('Section',name,item['offsetMm'])


if __name__=='__main__':
    main()
