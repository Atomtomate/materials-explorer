"""Geometry of a turned submerged flight. Flat-water refraction, two locked cameras.

Launch by path through -m cycles_device. No GPU render. Only the local rig is built.
"""
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import assembly
import alignment
from turn_run import fit

HERE = Path(__file__).parent
GATES = {'inlet':(1024,576),'shelf':(576,324)}


def project(eye,aim,lens,size,point):
    eye,aim,target=map(Vector,(eye,aim,point))
    up=Vector((0,0,1))
    f=(aim-eye).normalized()
    right=f.cross(up).normalized()
    top=right.cross(f)
    h,d,n=eye.z,-target.z,1.333
    v=target-eye
    v.z=0.
    lo,hi=0.,v.length
    for _ in range(45):
        t=(lo+hi)*.5
        if t+d*t/math.sqrt(n*n*h*h+(n*n-1)*t*t)>v.length:
            hi=t
        else:
            lo=t
    crossing=eye+v.normalized()*lo-up*h
    w=crossing-eye
    fac=size[0]*lens/(36*w.dot(f))
    return (size[0]/2+fac*w.dot(right),size[1]/2-fac*w.dot(top)),crossing


def tree(scene):
    # Opaque blockers around the landing and the registered receiver. The free
    # surface is handled analytically, the remote city and atmospheres excluded.
    verts,polys,labels=[],[],[]
    deps=bpy.context.evaluated_depsgraph_get()
    for obj in scene.objects:
        if obj.type!="MESH" or obj.hide_render:
            continue
        if obj.name.startswith('Water · '):
            if 'Spring' in obj.name or 'Open tide' in obj.name:
                continue
        elif obj.name not in ('T0 · Slippery running boards','T0 · Dowel plugs and dog spikes',
            'T0 · Tide staff','T0 · Tally marks under the tide','T0 · Eelgrass and river stones'):
            continue
        ev=obj.evaluated_get(deps)
        v0=len(verts)
        verts.extend(ev.matrix_world@v.co for v in ev.data.vertices)
        for p in ev.data.polygons:
            polys.append(tuple(v0+i for i in p.vertices))
            labels.append(obj.name)
    return BVHTree.FromPolygons(verts,polys),labels


def check(view,camera,geometry,t):
    bvh,labels=geometry
    eye=Vector(camera[0])
    size=GATES[view]
    def trace(p,q):
        r=q-p
        hit,n,i,_=bvh.ray_cast(p,r.normalized(),r.length+.018)
        return labels[i] if hit is not None else 'open'
    def xy(p):
        return project(*camera,size,p)[0]
    def point(j,x,z):
        return t.point(j,x,.003,z)
    rows=[]
    for j,(q,d) in enumerate(t.STAIRS):
        a,b=t.ENDS[j]
        lower=t.DEPTH_BELOW[j]
        height=lower-d
        points=[]
        counts={}
        for i in range(101):
            x=a+(b-a)*(i+.5)/101
            p=Vector(point(j,x,-height*.5))
            pixel,crossing=project(*camera,size,p)
            u,v=pixel
            if not (0<=u<size[0] and 0<=v<size[1]):
                reason="outside"
            else:
                first=trace(eye,crossing)
                if first!='open':
                    reason=first
                else:
                    hit,n,index,_=bvh.ray_cast(crossing,(p-crossing).normalized(),(p-crossing).length+.025)
                    if hit is None:
                        reason='joint'
                    elif (hit-p).length<.007 and labels[index]=='Water · Limestone' and abs(n.z)<.15:
                        reason='visible'
                    else:
                        reason=labels[index]
            counts[reason]=counts.get(reason,0)+1
            if reason=='visible':
                top=xy(point(j,x,0.))
                bottom=xy(point(j,x,-height))
                points.append([*pixel,bottom[1]-top[1]])
        assert sum(counts.values())==101 and points,counts
        span=max(p[0] for p in points)-min(p[0] for p in points)
        slope=(points[-1][1]-points[0][1])/(points[-1][0]-points[0][0])
        rows.append(dict(depth_m=d,exposed_m=height,flags=counts,
            first_px=points[0][:2],last_px=points[-1][:2],span_px=span,
            meanVerticalHeight_px=sum(p[2] for p in points)/len(points),slope=slope))
    return rows


def main():
    sys.path.insert(0,str(assembly.DEFAULT))
    from scenes.tide_gate import expose,water
    water.__path__.append(str(HERE))
    from scenes.tide_gate.water import turned as t
    summary=json.loads((HERE/'assembly'/'meter.json').read_text(encoding="utf-8"))
    cfg=SimpleNamespace(view='inlet',width=1024,seed=1827,samples=24,bounces=5,ev=0.,
                        groups=False,control=[],without=[],lamps=['all'])
    s,rec=expose.assemble(cfg,'day')
    assert summary['day-base']['source']==rec['source']
    baseline=rec['faces']
    variant=t.apply(s)
    projections={}
    def observe(j,old,new):
        bounds={}
        for view,size in GATES.items():
            for label,pts in (("bad",old),("correct",new)):
                pixels=[project(*expose.VIEWS[view],size,p)[0] for p in pts]
                bounds[view+'_'+label]=[[min(axis),max(axis)] for axis in zip(*pixels)]
        projections[j]=bounds
    audit=fit(s,t,observe)
    bpy.context.view_layer.update()
    assert not any(rec['lights'].values())
    geo=tree(s)
    post=s.objects['T0 · Tide staff']
    assert (post.location+Vector((2.12,3.98,0.))-Vector((*t.STAFF,0.))).length<.0001
    # Check the whole circular footprint against the unmodified rod drum.
    slab=s.objects[t.P+'Limestone'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    for i in range(128):
        a=math.tau*i/128
        x,y=t.STAFF[0]+.17*math.sin(a),t.STAFF[1]+.17*math.cos(a)
        ok,p,_,_=slab.ray_cast((x,y,.2),(0,0,-1))
        assert ok and abs(p.z+.35)<1.e-4
    sea=s.objects[t.P+'Open tide']
    tips=[]
    for obj in s.objects:
        if obj.name in ('T0 · Tally marks under the tide','T0 · Eelgrass and river stones') or (
                obj.name.startswith(t.P) and obj.name.removeprefix(t.P) in
                ('Shingle','Kelp','Star rule','Cobalt rim','Dark edge','Long eelgrass')):
            for v in obj.data.vertices:
                x,y,z=v.co
                if z>=-.056:
                    ok,p,_,_=sea.ray_cast((x,y,.2),(0,0,-1))
                    assert ok and p.z>z,(obj.name,v.co[:],p[:])
                    tips.append(dict(mesh=obj.name,xyz=v.co[:],clearance_m=p.z-z))
                if z>-.36:
                    assert math.hypot(x-t.STAFF[0],y-t.STAFF[1])>.17, (obj.name,v.co[:])
    q=t.STAFF[1]-t.SKEW*(t.STAFF[0]-.9)
    margin=min(q-t.STAIRS[1][0]-.408,t.STAIRS[0][0]-q)/math.hypot(1,t.SKEW)-.17
    assert margin>.06
    record=dict(variant=variant,staffClearance_m=margin,tipsAboveWorstCaseTrough=tips,
        alignment=audit,turnedAffected_px=projections,alignmentSource=assembly.hashfile(Path(alignment.__file__)),
        version=bpy.app.version_string,device=rec['device'],originalFaces=baseline,
        turnedFaces=sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'),
        originalWater=rec['source']['water/module.py'],source=assembly.hashfile(Path(t.__file__)))
    for view in GATES:
        record[view]=check(view,expose.VIEWS[view],geo,t)
        record[view+'Staff_px']=project(*expose.VIEWS[view],GATES[view],(*t.STAFF,0))[0]
    for key in ('inlet','shelf'):
        print(key,[(r['flags'],round(r['meanVerticalHeight_px'],2)) for r in record[key]])
    s,rec=expose.assemble(cfg,'day',rec['device'])
    projections={}
    t.shoal.apply(s,"both")
    record['shoalAlignment']=alignment.align(s,t.shoal,observe=observe)
    record['shoalAffected_px']=projections
    (HERE/'assembly'/'aligned'/'sightlines.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


if __name__=="__main__":
    main()
