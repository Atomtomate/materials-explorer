"""Where would an ideal mirror send the room camera through the lamp?

This diagnostic queries the evaluated Blender room and its actual area
lights. It does not render, sample a shader or infer brightness. It is
restricted to default 6x geometry at dawn and the fixed room camera.
"""
import argparse
from collections import Counter
import json
from types import SimpleNamespace
import bpy
import numpy as np
from mathutils import Vector
from scenes.studies.reading_lamp.examples.fitting import render as rig,trial
from scenes.studies.reading_lamp import render
from scenes.trial.workshop import project
from . import spin as study,turn,dome

DEST=render.SCRATCH/'reflector'/'paths'


def unit(v):
    return v/np.linalg.norm(v,axis=-1,keepdims=True)


def rays(eye,mesh,h):
    p=dome.coordinates(mesh).astype(float)
    normals=np.empty_like(p,dtype='f')
    mesh.vertices.foreach_get('normal',normals.ravel())
    # Sample actual parallels of the sheet only. This avoids hardware
    # at the same height and the underside with its 0.8 mm offset.
    row=(abs(p[:,2]-h)<.00001)&(np.hypot(p[:,0],p[:,1])>25)
    p=p[row]
    n=unit(normals[row].astype(float))
    front=np.arctan2(eye[1],eye[0])
    theta=(np.arctan2(p[:,1],p[:,0])-front+np.pi)%(2*np.pi)-np.pi
    take=(abs(theta)<np.pi/3)&(((eye-p)*n).sum(1)>0)
    order=np.argsort(theta[take])
    xyz,normal=p[take][order],n[take][order]
    v=unit(xyz-eye)
    out=v-2*normal*np.sum(v*normal,axis=1,keepdims=True)
    assert len(out) in (192,576)
    return np.degrees(theta[take][order]),xyz,out


def lights(room,T,p,d):
    for ob in room.objects:
        if ob.type!='LIGHT' or ob.hide_render or not ob.visible_glossy:
            continue
        data=ob.data
        if data.type!='AREA' or data.energy<=0 or data.specular_factor<=0:
            continue
        mat=np.array(ob.matrix_world.inverted()@T)
        xyz=p@mat[:3,:3].T+mat[:3,3]
        ray=d@mat[:3,:3].T
        den=ray[:,2]
        t=np.divide(-xyz[:,2],den,out=np.full(len(p),1e9),where=den>1e-8)
        q=(xyz+ray*t[:,None])[:,:2]
        rx=data.size/2
        ry=(data.size_y if data.shape in ('RECTANGLE','ELLIPSE') else data.size)/2
        if data.shape in ('DISK','ELLIPSE'):
            inside=(q[:,0]/rx)**2+(q[:,1]/ry)**2<=1
        else:
            assert data.shape in ('RECTANGLE','SQUARE')
            inside=(abs(q[:,0])<=rx)&(abs(q[:,1])<=ry)
        yield ob.name,np.where((t>0)&inside,t,1e9)


def runs(names):
    bounds=np.r_[0,np.flatnonzero(names[1:]!=names[:-1])+1,len(names)]
    return [[int(a),int(b),str(names[a])] for a,b in zip(bounds,bounds[1:])]


def record(scene,graph,shade,h):
    T=shade.matrix_world
    eye=T.inverted()@scene.camera.matrix_world.translation
    a,p,d=rays(np.array(eye),shade.data,h)
    candidates=dict(lights(scene,T,p,d))
    offset=.007
    closest=[]
    for point,ray in zip(p,d):
        v=T.to_3x3()@Vector(ray)
        start=T@Vector(point)+v*offset
        hit,pos,_,_,_,_=scene.ray_cast(graph,start,v)
        closest.append((pos-start).length+offset if hit else np.inf)
    candidates['Geometry']=np.array(closest)
    candidates['Outside']=np.full(len(p),1e8)
    hits=np.argmin(np.vstack(list(candidates.values())),axis=0)
    key=np.array(list(candidates))[hits]
    arc=runs(key)
    windows=Counter(label for _,_,label in arc)
    print(h,len(p),dict(windows),flush=True)
    # Reproject the measured geometry through the fixed reference camera.
    # This output supports an optional overlay, independent of the render.
    px=[]
    for point in p:
        u,v=project(T@Vector(point))
        px.append([round(6*(1664*u-1336),3),round(6*(936*v-266),3)])
    return dict(height=h,n=len(key),xy=px,startDeg=round(float(a[0]),6),
                endDeg=round(float(a[-1]),6),counts=dict(Counter(key)),runs=arc)


def inspect(version):
    config=SimpleNamespace(settings=study.resolve(None),samples=28,threads=1)
    room,root=rig.Stage().prepare('dawn',1664,config)
    trial.apply(root,'revised')
    study.apply(root,version)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    shade=turn.parts(root)['shade'].evaluated_get(graph)
    print('Room',version,flush=True)
    records=[record(room,graph,shade,h) for h in (7.5,11,15,19,22.5)]
    DEST.mkdir(parents=True,exist_ok=True)
    (DEST/(version+'.json')).write_text(json.dumps(records,separators=(',',':'))+chr(10))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trials',nargs='+',choices=['opal','dense','smooth','plain','reed'])
    args=parser.parse_args()
    for name in args.trials:
        inspect(name)
