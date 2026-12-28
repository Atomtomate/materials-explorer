"""Audit of the optional larger cut, including coverage, attachments and output."""
import argparse
from collections import Counter
import hashlib
import json
from math import atan2, hypot, pi, sqrt
from pathlib import Path

import bmesh
import bpy
import cycles_device
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import fixture
from .. import kite, module
from ..globe import trace

TIES=module.PREFIX+'Tensioners'


def stamp(items):
    return hashlib.sha256(repr(items).encode()).hexdigest()


def triangle_area(a,b,c):
    u,v=[[p[k]-a[k] for k in range(3)] for p in (b,c)]
    return .5*sqrt(sum((u[k-2]*v[k-1]-v[k-2]*u[k-1])**2 for k in range(3)))


def budget(rose):
    """Independent double-precision areas and one-sided outward RGB totals."""
    mesh=rose.data
    mesh.calc_loop_triangles()
    faces,back={},[]
    for i,m in enumerate(mesh.materials):
        tag=m.name.removeprefix(module.PREFIX)
        p=m.node_tree.nodes.get('Principled BSDF')
        ink=p.inputs['Emission Color'].links[0].from_node
        assert ink.inputs[0].links[0].from_socket.name=='Backfacing'
        assert tuple(ink.inputs[2].default_value[:3])==(0,0,0)
        rgb=list(ink.inputs[1].default_value[:3])
        strength=p.inputs['Emission Strength'].default_value
        area=0.
        for t in mesh.loop_triangles:
            if t.material_index!=i:
                continue
            abc=[tuple(mesh.vertices[k].co) for k in t.vertices]
            area+=triangle_area(*abc)
            if tag.startswith('Table'):
                assert t.normal.y>.99999 and all(abs(v[1]-.005)<1.e-7 for v in abc)
                if tag=='Table west':
                    assert sum(v[0] for v in abc)<0
                back.append(abc)
        faces[tag]=dict(areaMm2=area*1.e6,rgb=rgb,radiance=strength,
                        outward=[pi*area*strength*c for c in rgb])
    assert len(back)==16
    return dict(faces=faces,table=stamp(sorted(back)),total=[sum(a['outward'][k] for a in faces.values())
                for k in range(3)])


def local_tree(ob):
    m=ob.data
    m.calc_loop_triangles()
    v=[x.co.copy() for x in m.vertices]
    t=[tuple(p.vertices) for p in m.loop_triangles]
    return BVHTree.FromPolygons(v,t,all_triangles=True),v,t


def hardware(s):
    rose=s.objects[trace.ROSE]
    mesh=rose.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_contiguous for e in bm.edges)
    volume=bm.calc_volume(signed=True)
    assert volume>0 and min(f.calc_area() for f in bm.faces)>1e-10
    bm.free()
    gem,points,tri=local_tree(rose)
    assert not [(i,j) for i,j in gem.overlap(gem) if not set(tri[i])&set(tri[j])]
    controls={}
    for name in (TIES,trace.POLES,trace.IVORY,trace.RIM):
        ob=s.objects[name]
        assert ob.matrix_world==rose.matrix_world
        t,v,indices=local_tree(ob)
        collisions=gem.overlap(t)
        counts=[0]*8
        for _,k in collisions:
            p=min((v[i] for i in indices[k]),key=lambda v:v.length)
            counts[round(atan2(p.z,p.x)*4/pi)%8]+=1
        if name in (trace.IVORY,trace.RIM):
            assert not any(counts)
        if name==TIES:
            assert all(counts),counts
        if name==trace.POLES:
            assert counts[2] and counts[6]
            for z in (-.373,.373):
                assert min((a-Vector((0,0,z))).length for a in v)<1e-7
        else:
            assert max(a.length for a in v)<.36
        controls[name]=dict(intersections=counts,coords=stamp([tuple(a) for a in v]),
            poleAnchors=stamp([tuple(a) for a in v if abs(a.z)>.19]))
    return dict(contacts=controls,volumeCm3=volume*1.e6,gemCoords=stamp(list(map(tuple,points))),
                maximumVertexMm=max(p.length for p in points)*1000,
                vertices=len(points),triangles=len(tri))


def parallax(s,tree,shell,receivers):
    """Track the original 303 *surface points* after a small lateral eye move."""
    origin=trace.Sensor(s)
    points={}
    for label,q in receivers.items():
        points[label]=[tree.through(origin.o,origin.ray(i+.5,j+.5)).hit.p.copy()
                       for i,j in q['pixels']]
    rows=[]
    for offset in (-300,-150,0,100,150,200,250,300):
        eye=trace.Sensor(s)
        eye.o.x+=.001*offset
        sites={}
        for label,pts in points.items():
            hits=Counter()
            for point in pts:
                pix=eye.solve(shell,point)
                hit=tree.through(eye.o,eye.ray(*pix)).hit
                hits[hit.obj if hit else 'miss']+=1
                if hit and hit.obj==trace.IVORY:
                    assert (hit.p-point).length<1e-5
            sites[label]=hits
        rows.append(dict(eyeUOffsetMm=offset,hits=sites))
    return rows


def view(s):
    """All image locations are actual native 1024 pixel centres."""
    eye=trace.Sensor(s)
    tree=trace.Tree(s)
    shell=trace.Tree(s,(trace.SHELL,))
    receivers=trace.marks(eye,tree,shell)
    points={}
    for label,q in receivers.items():
        native=Vector(q['pixel'])*.5
        bare=Vector(q['bare'])
        ids=[]
        for j in range(int(native.y)-6,int(native.y)+7):
            for i in range(int(native.x)-6,int(native.x)+7):
                path=tree.through(eye.o,eye.ray(2*i+1,2*j+1))
                if (Vector((i+.5,j+.5))-native).length<=trace.R*.5+.44:
                    assert path.hit.obj==trace.IVORY
                if path.hit and path.hit.obj==trace.IVORY and (eye.project(path.hit.p)-bare).length<=trace.R:
                    ids.append([i,j])
        assert len(ids)>31
        points[label]=dict(centre=list(native),ids=ids,twicePixels=len(q['pixels']),
                           twiceStamp=stamp(q['pixels']))
    counts=Counter()
    masks={key:[] for key in ('stone','attachments','rim','witness','hoop','outside')}
    faces={}
    x,y,w,h=fixture.BOX
    for j in range(y,y+h):
        for i in range(x,x+w):
            d=eye.ray(2*i+1,2*j+1)
            if hypot(i+.5-355,j+.5-52.5)<4:
                assert tree.first(eye.o,d) is None
                masks['outside'].append([i,j])
            if eye.o.cross(d).length>.382:
                continue
            assert i!=x and j!=y and i!=x+w-1 and j!=y+h-1
            q=tree.through(eye.o,d)
            hit=q.hit
            if hit and hit.obj==trace.SHELL and q.exit:
                counts['backWall']+=1
                continue
            counts[hit.obj if hit else 'miss']+=1
            if not hit:
                continue
            if hit.obj==trace.ROSE:
                masks['stone'].append([i,j])
                faces.setdefault(hit.mat.removeprefix(module.PREFIX),[]).append([i,j])
            if hit.obj==TIES and abs(hit.p.x)>.05:
                masks['attachments'].append([i,j])
            if hit.obj==trace.IVORY:
                masks['witness'].append([i,j])
            if hit.obj==trace.RIM:
                masks['rim'].append([i,j])
            if hit.obj==trace.HOOPS and hit.p.y<-.31:
                masks['hoop'].append([i,j])
    gaps={}
    for key,ids in {'hoop':masks['hoop'],'rim':masks['rim'],'witness':masks['witness'],
                    'near':points['near']['ids']}.items():
        # Closest centre-to-centre pixel distance at the native print scale.
        gaps[key]={}
        for name in ('stone','attachments'):
            gaps[key][name]=sqrt(min((x-i)**2+(y-j)**2 for x,y in masks[name] for i,j in ids))
    slide=parallax(s,tree,shell,receivers)
    print('Eye offsets',[(a['eyeUOffsetMm'],a['hits']['near'][trace.IVORY]) for a in slide])
    return dict(marks=points,counts=counts,masks=masks,facets=faces,slide=slide,
        gaps=gaps,fractionOpen=counts['backWall']/sum(counts.values()))


def sweep(s,reference):
    """Horizontal tip reach in 1 mm steps at fixed height, diagonal and shoulder.

    Rays through the bare shell are reusable because this changes only points
    in the cavity. Test initially visible parts of the gauge. Separately test
    which stone paths the *front* hoop would obscure if present.
    """
    eye=trace.Sensor(s)
    shell=trace.Tree(s,(trace.SHELL,))
    twice=trace.marks(eye,trace.Tree(s),shell)
    def paths(ids,scale):
        for i,j in ids:
            d=eye.ray((i+.5)*scale,(j+.5)*scale)
            q=shell.through(eye.o,d)
            if q.exit and q.last is not None:
                yield (q.exit.p+q.last*trace.EPS,q.last)
    bundles={k:list(paths(reference['masks'][k],2)) for k in ('rim','witness','hoop')}
    for label,info in reference['marks'].items():
        bundles[label]=list(paths(info['ids'],2))
        bundles[label+'2']=list(paths(twice[label]['pixels'],1))
        assert len(bundles[label])==len(info['ids'])
        assert len(bundles[label+'2'])==info['twicePixels']
    for k in ('rim','witness'):
        assert len(bundles[k])==len(reference['masks'][k])
    gem,ties=(s.objects[key].data for key in (trace.ROSE,TIES))
    rest=[[v.co.copy() for v in m.vertices] for m in (gem,ties)]
    def restore():
        for mesh,pts in zip((gem,ties),rest):
            for v,p in zip(mesh.vertices,pts):
                v.co=p
            mesh.update()
    def sample(layout):
        restore()
        if layout:
            kite._enlarge(gem,layout)
            kite._contacts(ties,layout)
        tree=trace.Tree(s,(trace.ROSE,TIES))
        z={}
        for key,bundle in bundles.items():
            cnt=Counter()
            for origin,d in bundle:
                hit=tree.first(origin,d)
                if hit and (hit.obj==trace.ROSE or (hit.p.y<.121 and abs(hit.p.z)<.2)):
                    cnt[hit.obj]+=1
            z[key]=dict(stone=cnt[trace.ROSE],ties=cnt[TIES],n=len(bundle))
        return z
    _,z,d,v=kite.RADII
    original=sample(None)
    trials={str(x):sample((x,z,d,v)) for x in range(135,201)}
    same=174/135
    proportional=sample((174,174,same*100,same*50))
    restore()
    assert not original['near']['stone'] and not original['far']['stone']
    assert trials['200']['near2']['stone']>0
    return dict(original=original,fixed=[z,d,v],horizontal=trials,proportional174=proportional)


def controls(device,ref,balanced):
    cases=[]
    for mood,switch,state,on,bias in (('night',True,'field',True,False),('night',False,'field',False,False),
            ('dawn',True,'field',True,False),('dawn',True,'control',False,False),
            ('day',True,'field',False,False),('day',False,'field',False,False),
            ('night',True,'field',True,True),('night',False,'field',False,True),
            ('dawn',True,'field',True,True),('dawn',True,'control',False,True),
            ('day',True,'field',False,True)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s=bpy.context.scene
        assert device==cycles_device.configure(s,device['backend'])
        s['tideMood'],s['tideStar']=mood,switch
        def signature():
            return (s.world,s.camera,s.compositing_node_group,s.render.engine,s.cycles.samples,
                    s.render.resolution_x,s.render.resolution_y,tuple(s.items()))
        before=signature()
        report=kite.build(s,state,balance=bias)
        bpy.context.view_layer.update()
        assert signature()==before and report['active']==on
        assert len(s.objects)==5 and not len(bpy.data.lights)
        assert all(ob.type=='MESH' for ob in s.objects)
        assert hardware(s)==ref['hardware']
        output=budget(s.objects[trace.ROSE])
        if on:
            assert output==(balanced if bias else ref['budget'])
        else:
            assert max(output['total'])==0 and len(output['faces'])==6
        for ob in s.objects:
            if ob.name==trace.ROSE:
                continue
            for m in ob.data.materials:
                for n in m.node_tree.nodes:
                    assert n.type!='EMISSION'
                    if n.type=='BSDF_PRINCIPLED':
                        assert n.inputs['Emission Strength'].default_value==0
        cases.append(dict(mood=mood,switch=switch,state=state,active=on,bias=bias,total=output['total']))
    return cases


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,default=fixture.DEST/'frozen')
    cli.add_argument('--dest',type=Path,default=fixture.DEST/'geometry')
    args=cli.parse_args()
    args.dest.mkdir(parents=True,exist_ok=True)
    expose=fixture.lock(args.root)
    s,r=fixture.assemble(expose,'night')
    device=r['device']
    rows={}
    for form in ('prism','kite'):
        fixture.settle(s,r,form)
        row=rows[form]=dict(budget=budget(s.objects[trace.ROSE]),hardware=hardware(s),
                            report=r.get('treatment',r['parts']['signal']))
        print(form,row['budget']['total'],row['hardware']['contacts'][TIES]['intersections'])
        result=view(s)
        print(form,result['gaps'],result['counts'],result['fractionOpen'])
        print(form,{k:len(v['ids']) for k,v in result['marks'].items()})
        row['view']=result
        (args.dest/(form+'.json')).write_text(json.dumps(row,ensure_ascii=False),encoding='utf-8')
    a,b=rows['prism'],rows['kite']
    assert a['budget']['table']==b['budget']['table']
    for k,item in a['budget']['faces'].items():
        changed=b['budget']['faces'][k]
        assert item['rgb']==changed['rgb']
        for left,right in zip(item['outward'],changed['outward']):
            assert abs(left-right)<1e-6*max(left,right)
    assert a['view']['marks']==b['view']['marks']
    for key,x in a['hardware']['contacts'].items():
        y=b['hardware']['contacts'][key]
        assert x['poleAnchors']==y['poleAnchors']
        if key!=TIES:
            assert x['coords']==y['coords']
    kite._balance(s.collection.children[module.PREFIX+'Tide rose'],True)
    balanced=budget(s.objects[trace.ROSE])
    assert balanced['table']==b['budget']['table']
    for x,y in zip(balanced['total'],b['budget']['total']):
        assert abs(1.-x/y)<1.e-6
    print('Balanced reverse',balanced['faces']['Table'],balanced['faces']['Table west'])
    s,r=fixture.assemble(expose,'night',device=device)
    widths=sweep(s,a['view'])
    print('174 mm horizontal tip',widths['horizontal']['174'])
    print('174 mm all axes',widths['proportional174'])
    print('First loss',next(k for k,v in widths['horizontal'].items()
                             if v['near2']['stone']+v['near2']['ties']))
    checks=controls(device,b,balanced)
    sources=[Path(p) for p in (trace.__file__,fixture.__file__,kite.__file__,__file__)]
    audit=dict(device=device,revision=r['revision'],sweep=widths,controls=checks,balanced=balanced,
        worker={p.name:fixture.digest(p) for p in sources})
    (args.dest/'audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('All checks passed',device)


if __name__=='__main__':
    main()
