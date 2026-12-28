"""Find dark-facing opals with a reflected path to the eye in the wet boards."""
from argparse import ArgumentParser
import json
from pathlib import Path
import bpy
from mathutils import Vector
from .. import fairlead
from ..quay import A,B,Z
from . import landing,bracket


def sample(o,face,n):
    pts=[o.matrix_world@o.data.vertices[j].co for j in face.vertices]
    for i in range(n):
        for j in range(n):
            u,v=(i+.5)/n,(j+.5)/n
            yield pts[0].lerp(pts[1],u).lerp(pts[3].lerp(pts[2],u),v)


def calculate(args):
    s,record,tree,target,lint=landing.setup(4)
    tree,names=bracket.make_tree(s)
    owner,slots=fairlead.sectors(s)
    cam=s.camera
    eye=cam.location.copy()
    mirror=eye.copy()
    mirror.z=2*.80446-eye.z
    q=cam.matrix_world.to_3x3().inverted()
    rows=[]
    for key,f in slots.items():
        if args.chosen and key not in fairlead.DETAIL:
            continue
        n=(owner.matrix_world.to_3x3()@f.normal).normalized()
        pts=list(sample(owner,f,args.samples))
        def clear(a,b):
            d=b-a
            return n.dot(d)>0. and tree.ray_cast(a+d.normalized()*.000012,d.normalized(),d.length-.00008)[0] is None
        seen=[sum(clear(p,eye+Vector((dx,0,dz))) for p in pts)
              for dx in (-.127,0,.127) for dz in (-.095,0,.095)]
        leaks=sum(clear(p,v) for p in pts for v in lint)
        glints=[]
        for p in pts:
            d=(p-mirror).normalized()
            a=(.80446-mirror.z)/d.z
            xy=mirror+a*d
            # Find the actual deck along the rising sightline. Ignore the
            # slight tilt of individual wet patches for this mirror witness.
            to_floor=(xy-eye).normalized()
            hit,normal,i,dist=tree.ray_cast(eye,to_floor,6.)
            if hit is None or names[i]!='deck' or normal.z<.995 or not clear(p,hit):
                continue
            x,y,z=q@(hit-eye)
            u=.5-x*32/(36*z)
            v=.5+y*32/(36*z)*16/9
            if 0.<u<1 and 0.<v<1:
                glints.append([u*1024,v*576])
        hit=0
        if args.chosen and key in fairlead.DETAIL:
            for tag,v,nrm in target:
                if tag=='deck' and any(clear(p,v) for p in pts):
                    hit+=1
        rows.append(dict(key=key,normal=[round(n.dot(v),6) for v in (A,B,Z)],
                     area=f.area,seen=seen,lint=leaks,glints=glints,nearby=hit))
    return rows


if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('dest',type=Path)
    a.add_argument('--samples',type=int,default=3)
    a.add_argument('--chosen',action='store_true')
    ns=a.parse_args()
    rows=calculate(ns)
    good=[]
    for r in rows:
        k=r['key']
        ok=not sum(r['seen']) and not r['lint']
        if ok and r['glints']:
            good.append((*k,len(r['glints'])))
        if ns.chosen and k in fairlead.DETAIL:
            assert ok,(k,r['seen'],r['lint'])
            print(k,len(r['glints']),r['nearby'])
    print('candidates',good)
    ns.dest.parent.mkdir(exist_ok=True,parents=True)
    ns.dest.write_text(json.dumps(dict(samples=ns.samples,rows=rows),ensure_ascii=False)+'\n',encoding='utf8')
