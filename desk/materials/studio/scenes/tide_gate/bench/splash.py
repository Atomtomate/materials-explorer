"""An area-weighted contrast probe for the four sheets behind the ferry.

This mask is built solely from geometry. A first hit in the trial must
stand in front of both the old wake and the water. Subsamples near the
struts come from an individual carrier, irrespective of its brightness.
"""
import json
from argparse import ArgumentParser,Namespace
from pathlib import Path
from math import floor,ceil
from collections import Counter
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .. import expose, ferry, foils


def bvh(ob,deps):
    obj=ob.evaluated_get(deps)
    mesh=obj.data
    return BVHTree.FromPolygons([obj.matrix_world@v.co for v in mesh.vertices],
                                [p.vertices[:] for p in mesh.polygons])


def masks(path,n):
    frame=path.parent/'dawn.json'
    old=json.loads(frame.read_text(encoding='utf8'))
    args=Namespace(view='inlet',width=1024,seed=1827,samples=1,bounces=5,lamps=['all'],groups=True,
                   without=[t for t in (*expose.TOPICS,*expose.FABRIC) if t not in ('water','ferry')],
                   control=[],fit=['smalt'],fittings=[],
                   craft='wake launch boarding turnwake tracery foils'.split())
    s,rec=expose.assemble(args,'dawn')
    new=rec['parts']['ferry']['foils']
    assert json.loads(json.dumps(new))==old['parts']['ferry']['foils']
    assert list(rec['camera'][0])==old['camera'][0]
    for key in ('foils.py','ferry.py','boarding.py','tracery.py','turnwake.py','water/module.py'):
        assert old['source'][key]==rec['source'][key],key
    cam=s.camera
    view=cam.matrix_world.to_3x3()
    eye=cam.matrix_world.translation
    f=cam.data.lens*1024./cam.data.sensor_width
    deps=bpy.context.evaluated_depsgraph_get()
    obj=s.objects[foils._NAME]
    hit=bvh(obj,deps)
    watchers=[ob for ob in s.objects if ob.type=='MESH' and not ob.hide_render and ob!=obj
              and (ob.name.startswith(ferry._PREFIX) or ob.name==rec['parts']['water']['surface'])]
    assert len(watchers)>=5
    banks=[(ob.name,bvh(ob,deps)) for ob in watchers]
    report=dict(count=n,source=rec['source'],record=expose.digest(frame),rows=[])
    for fan in new['fans']:
        start=fan['startFace']
        stop=start+fan['faces']
        faces=list(obj.data.polygons)[start:stop]
        projected=[]
        for i in {v for p in faces for v in p.vertices}:
            x,y,z=view.transposed()@(obj.matrix_world@obj.data.vertices[i].co-eye)
            projected.append((512-f*x/z,288+f*y/z))
        a=floor(min(x for x,y in projected))
        b=floor(min(y for x,y in projected))
        c=ceil(max(x for x,y in projected))
        e=ceil(max(y for x,y in projected))
        counts=Counter()
        covered=Counter()
        for j in range(b*n,e*n):
            for i in range(a*n,c*n):
                d=(view@Vector((((i+.5)/n-512)/f,(288-(j+.5)/n)/f,-1.))).normalized()
                pt,norm,id0,r=hit.ray_cast(eye,d,30.)
                if id0 is None or not start<=id0<stop:
                    continue
                distances=[(tree.ray_cast(eye,d,30.)[3],label) for label,tree in banks]
                depth,label=min(((value,key) for value,key in distances if value is not None),default=(1.e6,'sky'))
                if r>=depth:
                    continue
                counts[(i//n,j//n)]+=1
                covered[label]+=1
        area=sum(counts.values())/(n*n)
        assert area>8. and all(label in (rec['parts']['water']['surface'],ferry._PREFIX+'Runner crests',
                                           ferry._PREFIX+'Breaking turn') for label in covered),covered
        row=dict(front=fan['front'],side=fan['side'],extent=[a,b,c,e],coverage=covered,area=area,
                 samples=[[i,j,w] for (i,j),w in sorted(counts.items())])
        report['rows'].append(row)
        print(row['extent'],round(area,3),covered)
    assert not path.exists()
    path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('file',type=Path)
    p.add_argument('--sub',type=int,default=16)
    cfg=p.parse_args()
    masks(cfg.file,cfg.sub)
