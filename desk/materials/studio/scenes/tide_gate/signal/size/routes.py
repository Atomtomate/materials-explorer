"""Direct paths in the two sizes. No renders or changes to the field assembly."""
import argparse
from collections import Counter, defaultdict
from importlib import import_module
import hashlib
import json
from math import hypot, pi, sin, cos, radians
from pathlib import Path
import sys
import types

import bpy
from mathutils import Vector

from .. import module
from ..globe import trace, beam, uv
from . import fixture

TIES=module.PREFIX+'Tensioners'
LATER='8994264603ad3d91d904db924d9d241762957bffa0c716f8ff3e5ef31e782362'


def centroids(n):
    # The n² small triangles have exactly equal area.
    points=[]
    for i in range(n):
        for j in range(n-i):
            points.append(((i+1/3)/n,(j+1/3)/n))
            if i+j<n-1:
                points.append(((i+2/3)/n,(j+2/3)/n))
    assert len(points)==n*n
    return points


def direct(s,n,target):
    """Scene-linear blue reflected by the flat diffuse face before the globe.

    Visibility is binary for this direct term. A ray meeting another surface
    first contributes nothing here, even if it might go on by refraction.
    """
    ob=s.objects[trace.ROSE]
    mesh=ob.data
    tree=trace.Tree(s,(trace.ROSE,TIES,trace.POLES,trace.RIM))
    tri=centroids(n)
    rec=Vector(target)
    assert abs(rec.y-.121)<1e-7
    blue=s.objects[trace.IVORY].data.materials[0]
    matte=next(node for node in blue.node_tree.nodes if node.type=='BSDF_DIFFUSE')
    assert matte.inputs['Roughness'].default_value==0
    rho=matte.inputs['Color'].default_value[2]
    totals=defaultdict(Counter)
    count=Counter()
    for k,t in enumerate(mesh.loop_triangles):
        a,b,c=(tree.xyz[j] for j in tree.faces[k])
        u,v=b-a,c-a
        normal=u.cross(v)
        area=.5*normal.length
        normal.normalize()
        assert normal.dot(t.normal)>.99999
        source_cos=(rec-a).dot(normal)
        if source_cos<=0:
            continue
        slot=mesh.materials[t.material_index]
        name=slot.name.removeprefix(module.PREFIX)
        if name=='Table':
            name+=' west' if a.x+b.x+c.x<0 else ' east'
        bsdf=slot.node_tree.nodes.get('Principled BSDF')
        Le=bsdf.inputs['Emission Color'].links[0].from_node.inputs[1].default_value[2]
        Le*=bsdf.inputs['Emission Strength'].default_value
        coeff=rho*Le*area*source_cos/(pi*n*n)
        row=totals[name]
        for x,y in tri:
            vec=a+u*x+v*y-rec
            r2=vec.length_squared
            light=coeff*(-vec.y)/(r2*r2)
            assert light>=0
            row['unblocked']+=light
            _,_,index,dist=tree.tree.ray_cast(rec,vec.normalized())
            if index==k:
                kind='direct'
            elif index is None or dist>=vec.length-2e-6:
                kind='boundary'
            else:
                kind=tree.tags[index][0].removeprefix(module.PREFIX)
            row[kind]+=light
            count[kind]+=1
    total=Counter()
    for values in totals.values():
        total.update(values)
    west,east=[totals['Table '+x] for x in ('west','east')]
    shift=.125*(west['direct']-east['direct'])
    assert total['boundary']<5e-5
    return dict(byMaterial=totals,counts=count,total=total,
                rear=west['direct']+east['direct'],shift=shift,
                adjusted=total['direct']+shift)


def world_hit(s,graph,transform,o,d):
    """First geometrical surface after leaving the globe, omitting volume boxes."""
    start=transform @ o
    ray=(transform.to_3x3() @ d).normalized()
    for _ in range(32):
        hit,p,_,index,obj,_=s.ray_cast(graph,start,ray,distance=1100.)
        if not hit:
            return 'open',None
        if obj.type=='MESH' and index>=0 and index<len(obj.data.polygons):
            slot=obj.data.polygons[index].material_index
            if slot<len(obj.data.materials):
                m=obj.data.materials[slot]
                if m and m.node_tree:
                    out=next((x for x in m.node_tree.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output),None)
                    if out and not out.inputs['Surface'].is_linked and out.inputs['Volume'].is_linked:
                        start=p+ray*.0005
                        continue
        return obj.name,p.copy()
    raise ValueError('Too many volume interfaces')


def centre_paths(s):
    """Single forward Snell route, smooth limit at each actual facet normal."""
    all_parts=trace.Tree(s)
    no_stone=trace.Tree(s,tuple(k for k in trace.SELECT if k!=trace.ROSE))
    eye=trace.Sensor(s)
    obj=s.objects[trace.ROSE]
    graph=bpy.context.evaluated_depsgraph_get()
    settings={}
    for material in obj.data.materials:
        inputs=material.node_tree.nodes.get('Principled BSDF').inputs
        settings[material.name]=[inputs[key].default_value for key in ('IOR','Transmission Weight','Roughness')]
    assert len({v[0] for v in settings.values()})==1
    ior=next(iter(settings.values()))[0]
    def terminal(tree,start,ray):
        out=tree.through(start+trace.EPS*ray,ray)
        if not out.exit:
            return (out.hit.obj if out.hit else 'miss'),None
        if out.last is None:
            return 'TIR at shell',None
        return world_hit(s,graph,obj.matrix_world,out.exit.p+out.last*.00005,out.last)
    records=[]
    for x in range(222,236):
        for y in range(181,195):
            if hypot(x+.5-457.55/2,y+.5-375.86/2)>=5.25:
                continue
            ray=eye.ray(2*x+1,2*y+1)
            p=all_parts.through(eye.o,ray)
            assert p.hit.obj==trace.ROSE
            base,b=terminal(no_stone,p.exit.p,p.last)
            inside=trace.refract(p.last,p.hit.n,1/ior)
            second=all_parts.first(p.hit.p+inside*trace.EPS,inside)
            assert second and second.obj==trace.ROSE
            out=trace.refract(inside,second.n,ior)
            if out is None:
                end,a='TIR at stone',None
            else:
                end,a=terminal(all_parts,second.p,out)
            records.append(dict(xy=[x,y],absent=base,present=end,
                first=p.hit.mat.removeprefix(module.PREFIX),
                exitFace=second.mat.removeprefix(module.PREFIX),
                shiftM=(a-b).length if a is not None and b is not None and base==end else None))
    counts={k:Counter(item[k] for item in records) for k in ('absent','present','first','exitFace')}
    return dict(settings=settings,counts=counts,paths=records)


def admission(s,dest):
    """Keep the original pump plane, two grids and blade positions on model-4."""
    uv.check()
    tree=trace.Tree(s)
    stone=trace.Tree(s,(trace.ROSE,))
    records={}
    for angle in (0,6):
        direction=(0,cos(radians(angle)),-sin(radians(angle)))
        records[angle]=[]
        for n in (144,288):
            target=dest/('kite-'+str(angle)+'.npy') if n==288 else None
            row=beam.beam(tree,stone,direction,n,True,target)
            print('Kite pump',angle,n,row['response']['design'])
            records[angle].append(row)
    return records


def socket_recheck(path,device,geo):
    """Load the archived fitting, including the coordinator's inner retainers."""
    f=path/'night.json'
    assert fixture.digest(f)==LATER
    rec=json.loads(f.read_text(encoding='utf-8'))
    code=path/'code'/'scenes'/'tide_gate'
    for k,h in rec['source'].items():
        assert fixture.digest(code/k)==h,k
    mod=types.ModuleType('t5_sockets')
    mod.__path__=[str(code.resolve())]
    sys.modules[mod.__name__]=mod
    expose=import_module('.expose',mod.__name__)
    focus=rec['parts']['focusing']
    options=argparse.Namespace(width=1024,view='inlet',samples=36,seed=1827,bounces=5,groups=True,
        control=[],ev=0.,lamps=['all'],without=[],fit=list(rec['fit'].values()),
        fittings=rec['fittings'],craft=rec['craft'],focus=focus['mode'],spectrum=focus['spectrum'],
        sub=focus['measure']['sub'],flux_seed=focus['measure']['seed'])
    s,r=expose.assemble(options,'night',device)
    assert r['parts']['focusing']['measure']['rays']==focus['measure']['rays']
    if r['source']!=rec['source']:
        raise ValueError(set(r['source'].items())^set(rec['source'].items()))
    for k in ('fit','craft','fittings','camera','source','objects','faces','device'):
        assert json.loads(json.dumps(r[k]))==rec[k],k
    info=r['parts']['sockets']
    assert json.loads(json.dumps(info))==rec['parts']['sockets']
    tree=trace.Tree(s,(*trace.SELECT,info['object']))
    shell=trace.Tree(s,(trace.SHELL,))
    sensor=trace.Sensor(s)
    marks=trace.marks(sensor,tree,shell)
    points={}
    for k,q in marks.items():
        native=geo['kite']['view']['marks'][k]
        old=geo['prism']['view']['marks'][k]
        assert native==old
        packed=hashlib.sha256(repr(q['pixels']).encode()).hexdigest()
        assert packed==native['twiceStamp']
        for i,j in native['ids']:
            hit=tree.through(sensor.o,sensor.ray(2*i+1,2*j+1)).hit
            assert hit and hit.obj==trace.IVORY
            assert (sensor.project(hit.p)-Vector(q['bare'])).length<=trace.R
        points[k]=dict(centre=q['pixel'],twiceStamp=packed,native=len(native['ids']),twice=len(q['pixels']))
    return dict(receipt=LATER,objects=r['objects'],faces=r['faces'],marks=points,
                sockets=info['checks'])


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,default=fixture.DEST/'frozen')
    cli.add_argument('--dest',type=Path,default=fixture.DEST/'geometry')
    cli.add_argument('--later',type=Path,default=fixture.DEST.parents[1]/'joint'/'model-7c')
    args=cli.parse_args()
    expose=fixture.lock(args.root)
    s,r=fixture.assemble(expose,'night')
    result=dict(device=r['device'],revision=r['revision'],worker=fixture.digest(Path(__file__)))
    geo={}
    for cut in ('prism','kite'):
        fixture.settle(s,r,cut)
        geo[cut]=json.loads((args.dest/(cut+'.json')).read_text(encoding='utf-8'))
        paths=centre_paths(s)
        print(cut,'centre',paths['counts'])
        rows={}
        for n in (16,40,80):
            rows[n]={k:direct(s,n,q) for k,q in trace.POINTS.items()}
            for k,v in rows[n].items():
                print(cut,n,k,v['total'],'shift',v['shift'])
        result[cut]=dict(centre=paths,quadrature=rows)
    result['admission']=admission(s,args.dest)
    # Keep the independent model-4 diagnostics if the later archive cannot load.
    (args.dest/'routes-model4.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    result['installed']=socket_recheck(args.later,r['device'],geo)
    print('Fitted sightlines',result['installed'])
    (args.dest/'routes.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
