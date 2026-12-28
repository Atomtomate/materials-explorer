"""First-hit gaps and potential reflected light at the near channel mark."""
from collections import Counter
import importlib.util
import json
from math import cos,sin,tau
import os
from pathlib import Path
import sys
os.environ['NOCTURNE_DEVICE']='CPU'

ARCHIVE=Path('D:/Constellate-render-cache/TideGate/joint/model-12')
OUT=ARCHIVE.parents[1]/'causeway'
HOME=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ARCHIVE/'code'))

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scenes.tide_gate import expose,port
from scenes.tide_gate.inventory.metal import Casting
from scenes.tide_gate.inventory.buoy import fitting
from scenes.tide_gate.joinery import Hull
from scenes.tide_gate.water import module as water
from scenes.tide_gate.bench import photons

PROOF=json.loads((ARCHIVE/'night.json').read_text('utf-8'))
assert Path(expose.__file__).resolve().is_relative_to(ARCHIVE.resolve())
EYE=Vector(PROOF['camera'][0])
F=1024.*32/36.
X,Y=port.BUOYS[0]


def custom(name):
    spec=importlib.util.spec_from_file_location('scenes.tide_gate.'+name,HOME/(name+'.py'))
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def direction(x,y):
    a,b=(x-512)/F,(288-y)/F
    return Vector((a*(1.+.012**2)**.5,1.-.012*b,b+.012)).normalized()


def offset(dy,lateral=0.):
    return Vector((X*dy/(Y-EYE.y)+lateral,dy,0.))


def station(j):
    h=Casting({},'Buoys')
    p=Vector((*port.BUOYS[j],0.))
    fitting._float(h,p,fitting.DETAIL[j])
    fitting._lantern(h,p,fitting.DETAIL[j])
    return BVHTree.FromPolygons(h.pts,h.faces),[list(h.lookup)[i] for i in h.ids]


def stairs():
    m=custom('causeway')
    out={}
    for name,size in (('arc',m._SIZE),('shell',m._SHELL),
                      ('trim',(4.33,.291,1.9,2.77,.122,.278,.17,10.43))):
        h=Hull(None,{},'Quay')
        m._structure(h,size)
        out[name]=BVHTree.FromPolygons(h.pts,h.faces)
    return out


def quiet(obj):
    spec=importlib.util.spec_from_file_location('waves',HOME/'water/shelter/paths.py')
    waves=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(waves)
    surf=waves.Surface.__new__(waves.Surface)
    data=obj.data
    xyz=np.empty((len(data.vertices),3),'f')
    normals=np.empty_like(xyz)
    data.vertices.foreach_get('co',xyz.ravel())
    data.vertices.foreach_get('normal',normals.ravel())
    wet=xyz[:,2]>-.1
    surf.xs,surf.ys=(np.unique(xyz[wet,j]).astype(float) for j in (0,1))
    w,h=len(surf.xs),len(surf.ys)
    surf.z=xyz[wet,2].astype(float).reshape(h,w)
    surf.n=normals[wet].astype(float).reshape(h,w,3)
    # The complete strip across the gap lies beyond the short-wave zone.
    # Retain this calculation for the apron at the bottom of the tested region.
    surf.filter_width=.1
    if data.materials[0].node_tree:
        bump=next((n for n in data.materials[0].node_tree.nodes
                   if n.type=='BUMP' and n.label=='Local capillary ridges'),None)
        if bump:
            surf.filter_width=bump.inputs['Filter Width'].default_value
    surf.short=list(photons.waves(PROOF['parts']['focusing']['harmonics'][5:],0.))
    return surf


def screen(sea,obj,landings):
    surf=quiet(obj)
    sample=[]
    for y in range(285,443):
        for x in range(886,980):
            d=direction(x+.5,y+.5)
            if y>=356:
                p,_,_,limit=sea.ray_cast(EYE,d,70.)
                assert p is not None
                sample.append((x,y,d,p,limit))
            else:
                sample.append((x,y,d,None,100.))
    wet=np.array([tuple(p) for x,y,d,p,L in sample if p is not None])
    _,n,ng=surf.mesh(wet[:,0],wet[:,1],True)
    ns=iter(surf.perturb(wet,n,ng,'quiet'))
    rows=[]
    for x,y,d,p,L in sample:
        ahead={}
        r=None
        if p is not None:
            n=Vector(next(ns))
            r=d-2.*n.dot(d)*n
        for key,tree in landings.items():
            direct=tree.ray_cast(EYE,d,L)[0] is not None
            glare=(r is not None and r.z>0 and tree.ray_cast(p,r,25.)[0] is not None)
            ahead[key]=(direct,glare)
        rows.append((x,y,d,p,r,L,ahead))
    return rows


def core(p,d):
    a=p-Vector((X,Y,1.177))
    u=d.copy()
    a.z/=1.855
    u.z/=1.855
    t=-a.dot(u)/u.dot(u)
    return t>0 and (a+t*u).length<.113


def draft(sea,pos,z=0.):
    def level(x,y):
        return sea.ray_cast(Vector((x,y,.6)),Vector((0.,0.,-1.)))[0].z-z
    x,y=pos
    water=[level(x+.495*cos(i*tau/96),y+.495*sin(i*tau/96)) for i in range(96)]
    return dict(centre=level(x,y),average=sum(water)/len(water),low=min(water),high=max(water))


def trial(rows,sea,buoy,dy,lateral=0.,dz=0.):
    bvh,mat=buoy
    move=offset(dy,lateral)
    move.z=dz
    rises={k:{} for k in rows[0][-1]}
    returns={k:[] for k in rises}
    base={}
    body=Counter()
    for x,y,d,p,r,L,ahead in rows:
        hit,_,f,_=bvh.ray_cast(EYE-move,d,L)
        if hit:
            base[x]=max(y,base.get(x,-1))
            body['total']+=1
            if mat[f]=='glass':
                body['glass']+=1
                if core(EYE-move,d):
                    body['mantle']+=1
        for key,(covered,shadow) in ahead.items():
            if covered:
                rises[key][x]=min(y,rises[key].get(x,999))
        if hit or r is None or r.z<=0:
            continue
        hit,_,f,L=bvh.ray_cast(p-move,r,32.)
        if not hit or mat[f]!='glass' or not core(p-move,r):
            continue
        if sea.ray_cast(p+.002*r,r,L-.002)[0] is not None:
            continue
        for key,(covered,shadow) in ahead.items():
            if not (covered or shadow):
                returns[key].append((x,y))
    s=dict(dy=dy,lateral=lateral,position=[X+move.x,Y+move.y],body=body,
           extent=[min(base),max(base),max(base.values())])
    for key,rail in rises.items():
        gaps={x:rail[x]-z-1 for x,z in base.items() if x in rail}
        gold=[(x,y) for x,y in returns[key] if x in base and base[x]<y<rail.get(x,450)]
        s[key]=dict(width=len(gaps),minimum=min(gaps.values()),median=float(np.median(list(gaps.values()))),
                    at=[x for x,v in gaps.items() if v==min(gaps.values())],
                    gold=len(gold),rows=sorted(set(y for x,y in gold)),
                    aboveStaff=sum(1 for x,y in gold if x<977))
    s['water']=draft(sea,s['position'],dz)
    return s


def main():
    col=bpy.context.scene.collection
    obj=water._sea(col,bpy.data.materials.new('Sample'),0.,True,True)
    bpy.context.view_layer.update()
    sea=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get())
    frames=screen(sea,obj,stairs())
    buoy=station(0)
    outcomes=[trial(frames,sea,buoy,dy) for dy in (0.,1.4,1.7,1.9,2.1,2.3,2.5,
              2.7,2.9,3.1,3.3,3.5,3.7,3.9,4.1,4.4,4.6,4.8,5.,5.2,5.4,5.6,5.8,6.,6.25,6.5)]
    outcomes+=[trial(frames,sea,buoy,dy,ox) for dy in (3.3,3.7,4.1,4.4,4.7,5.,5.3,5.6) for ox in (-.32,-.18,.14)]
    for dy in (4.6,4.7,4.8):
        outcomes.append(trial(frames,sea,buoy,dy,2.34-X*dy/(Y-EYE.y)))
    for j in (0,-3,-2,-1):
        a=outcomes[j]
        print(a['position'],a['body'],a['water'],a['arc'],a['shell'])
    OUT.mkdir(exist_ok=True)
    (OUT/'gaps.json').write_text(json.dumps(outcomes,indent=2),encoding='utf-8')


if __name__=='__main__':
    main()

