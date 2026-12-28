"""CPU geometry and incident-light tests against the frozen model-9 host."""
import argparse
from collections import Counter
import importlib.util
import json
from math import sqrt
import os
from pathlib import Path
import sys
from time import perf_counter

os.environ['NOCTURNE_DEVICE'] = 'CPU'
ARCHIVE = Path('D:/Constellate-render-cache/TideGate/joint/model-9')
OUT = ARCHIVE.parents[1]/'loggia'
HOME = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ARCHIVE/'code'))

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scenes.tide_gate import abutment, cascade, city, expose, gardens, hill, paint, spillway
from scenes.tide_gate.bench import paths
from scenes.tide_gate.joinery import X, Z, collection

assert Path(expose.__file__).resolve().is_relative_to(ARCHIVE.resolve())
PROOF = json.loads((ARCHIVE/'day.json').read_text('utf-8'))
KEYS = {k: Vector(json.loads((ARCHIVE/(k+'.json')).read_text('utf-8'))['natural']['direction'])
        for k in ('day','dawn','night')}
EYE = Vector(PROOF['camera'][0])
LOOK = (Vector(PROOF['camera'][1])-EYE).normalized()
UP = X.cross(LOOK)
FOCAL = 1024*PROOF['camera'][2]/36
STONE = {'City • '+attr for attr in ('cream','ivory','bluff','chalk','sand')}


def launch(quick):
    if not quick:
        args = argparse.Namespace(view='inlet', width=1024, seed=PROOF['seed'],
            samples=1, bounces=PROOF['volumeBounces'], lamps=['all'], groups=True,
            without=[], control=[], fit=list(PROOF['fit'].values()),
            fittings=PROOF['fittings'], craft=PROOF['craft'])
        s, rec = expose.assemble(args, 'day')
        assert rec['device']['backend'] == 'CPU'
        assert rec['fit'] == PROOF['fit'] and rec['craft'] == PROOF['craft']
        return s
    s = bpy.context.scene
    city.build(s)
    g = collection(s, 'Isolated terraces')
    cascade._outlet(g, dressed=True)
    m = paint.palette()
    gardens.rooted(s,g,m)
    spillway.terraces(s,m)
    hill.build(s)
    abutment.build(s)
    bpy.context.view_layer.update()
    return s


def bank_for(s, selected=None):
    deps = bpy.context.evaluated_depsgraph_get()
    rows = []
    for obj in s.objects:
        if (obj.hide_render or obj.type!='MESH' or not any(paths.opaque(m) for m in obj.data.materials)):
            continue
        if selected is not None and obj.name not in selected:
            continue
        vs = [obj.matrix_world@Vector(p) for p in obj.bound_box]
        if not selected and not (any(p.y>16 for p in vs) and min(v.x for v in vs)<5.
                                 and max(v.x for v in vs)>-13. and max(v.z for v in vs)>5.):
            continue
        if obj.name=='Cube':
            continue
        assert obj.matrix_world.is_identity, obj.name
        rows.append((obj,BVHTree.FromObject(obj,deps)))
    return rows


def shot(bank, p, d, limit=900.):
    item = None
    for obj, tree in bank:
        point, n, k, dist = tree.ray_cast(p, d, limit)
        if point is not None and dist < limit:
            item, limit = (obj, point, n, k), dist
    return item


def project(p):
    q = Vector(p)-EYE
    t = FOCAL/q.dot(LOOK)
    return 512+q.x*t, 288-q.dot(UP)*t


def sight(x,y):
    return (FOCAL*LOOK+(x-512)*X+(288-y)*UP).normalized()


def mat(obj,i):
    return obj.data.materials[obj.data.polygons[i].material_index].name


def label(hit):
    if not hit:
        return '.'
    o,p,n,i=hit
    name = o.name
    if 'Loggia' in name:
        return {'Clock':'A','Cupola':'^','Cypress grove':'v',
                'Spring walk':'=','Eastern crag':'E'}[name.split(' · ')[-1]]
    if name == 'City • Copper domes':
        if p.y>37.4:
            return 'D' if p.z>11.98 else 'd'
        return 'Q' if p.z>8.835 else 'q'
    if name == 'City • Meridian clock':
        return 'o' if p.z>=13. else ('@' if (p-hill._CLOCK).dot(hill._F)>1.015 else 'c')
    if 'Copperwork' in name:
        return 'h'
    if 'panes' in name:
        return 'w'
    if 'pines' in name or 'sprays' in name:
        return 't'
    if 'spring' in name:
        return 's'
    if 'gardens' in name:
        return '+'
    if name == 'City • Headlands':
        return ':'
    return '#'


def survey(bank):
    print('Scope', [o.name for o,b in bank])
    for y in range(24,184,4):
        print('%3d'%y,''.join(label(shot(bank,EYE,sight(x,y))) for x in range(315,588,3)))
    for x in range(375,566,10):
        row=[]
        for y in range(90,169,6):
            hit=shot(bank,EYE,sight(x,y))
            row.append(label(hit)+(('%02d'%hit[1].y) if hit else '  '))
        print(x,' '.join(row))


def load():
    spec=importlib.util.spec_from_file_location('scenes.tide_gate.loggia',HOME/'loggia.py')
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def protected(hit):
    if not hit:
        return
    o,p,n,i=hit
    if o.name=='City • Copper domes':
        if mat(o,i)=='City • watch':
            return 'windows'
        if p.y>37.4 and p.z>11.98:
            return 'dome'
        if p.y<37.4 and p.z>8.842:
            return 'cupola'
    if o.name=='City • Meridian clock':
        q=p-hill._CLOCK
        if q.dot(hill._F)>.99 and (q.dot(hill._U)**2 + q.z*q.z)<.745**2:
            return 'dial'
        if q.z>1.693:
            return 'armillary'
    if o.name.endswith('Four watch panes'):
        return 'stair'


def direct(hit, bank):
    """Visibility of the hour's central directional ray at a geometric hit.

    Surface normals and shadows are geometric. This is intentionally a test
    of access to the key for the five existing warm stone finishes.
    """
    out={}
    if hit:
        obj,p,n,k=hit
        for key,d in KEYS.items():
            if n.dot(d)>0 and not shot(bank,p+d*.002,d):
                out[key]=1
                out[key+'Cos']=n.dot(d)
                name = mat(obj,k) if obj.name.startswith(('City','T0 · Loggia')) else ''
                if name in STONE:
                    out[key+'WarmStone']=1
                    out[key+'WarmCos']=n.dot(d)
    return out


def count(base, extra):
    combined=base+extra
    before, after = Counter(), Counter()
    marks, lost, covered = Counter(),Counter(),Counter()
    stats={o.name:Counter() for o,b in extra}
    old={o.name:Counter() for o,b in extra}
    collisions=[]
    # Include any shadows cast outside the projected outline, too.
    cast=Counter()
    cast_names=Counter()
    for x in range(310,590):
        for y in range(25,288):
            d=sight(x+.5,y+.5)
            host=shot(base,EYE,d)
            priority=protected(host)
            if priority:
                marks[priority]+=1
            test=shot(extra,EYE,d,(host[1]-EYE).length if host else 720.)
            if not test:
                if host:
                    obj,p,n,k=host
                    for hour,light in KEYS.items():
                        if (n.dot(light)>0 and shot(extra,p+light*.002,light)
                                and not shot(base,p+light*.002,light)):
                            cast[hour]+=1
                            if hour=='day':
                                cast_names[obj.name]+=1
                            if obj.name.startswith('City') and mat(obj,k) in STONE:
                                cast[hour+'WarmStone']+=1
                continue
            if priority:
                lost[priority]+=1
            o,p,n,i=test
            if priority and len(collisions)<35:
                collisions.append([x,y,o.name.split(' · ')[-1],mat(o,i),priority])
            covered[label(host)]+=1
            q=direct(host,base)
            before.update(q)
            old[o.name].update(q)
            q=direct(test,combined)
            after.update(q)
            stats[o.name].update(q)
            stats[o.name]['visible']+=1
    def rounded(counter):
        return {key:round(value,2) for key,value in counter.items()}
    return dict(host=rounded(before),trial=rounded(after),under=dict(covered),
                visible=dict(marks),lost=dict(lost),collisions=collisions,cast=dict(cast),
                shadowed=dict(cast_names),
                scope={key.split(' · ')[-1]:rounded(val) for key,val in stats.items()},
                old={key.split(' · ')[-1]:rounded(val) for key,val in old.items()})


def contacts(base,extra):
    """Track physical ties from the additions to the old mesh surfaces."""
    roots={}
    def find(v):
        while v!=roots[v]:
            roots[v]=roots[roots[v]]
            v=roots[v]
        return v
    def join(v,w):
        roots[find(v)]=find(w)
    roots[0]=0
    offset={}
    total=1
    for obj,tree in extra:
        offset[obj]=total
        total+=len(obj.data.vertices)
        roots.update({i:i for i in range(offset[obj],total)})
        for edge in obj.data.edges:
            i,j=edge.vertices
            join(i+offset[obj],j+offset[obj])
    idx={obj:[p.vertices[0]+offset[obj] for p in obj.data.polygons] for obj,t in extra}
    for j,(obj,bvh) in enumerate(extra):
        for old,tree in base:
            if old.name.startswith(('City • Headlands','City • Meridian','City • Copper',
                                    'Cascade','T0 · Hill · Copperwork')):
                for a,b in bvh.overlap(tree):
                    join(idx[obj][a],0)
        for other,tree in extra[j:]:
            for a,b in bvh.overlap(tree):
                join(idx[obj][a],idx[other][b])
    detached={}
    for obj,bvh in extra:
        for i,k in enumerate(idx[obj]):
            root=find(k)
            if root!=find(0) and root not in detached:
                loc=obj.data.polygons[i].center
                detached[root]=(obj.name.split(' · ')[-1],mat(obj,i),i,*[round(x,3) for x in loc])
    return list(detached.values())


def clearances(s,extra):
    """Analytic sphere tangent and direct projection of real foreground meshes."""
    g=PROOF['parts']['glass']
    delta=Vector(g['centre'])-EYE
    r=g['outer_m']
    x,w=delta.x,delta.dot(LOOK)
    edge=512+FOCAL*(x*w+r*sqrt(x*x+w*w-r*r))/(w*w-r*r)
    corners=[project(v.co) for obj,tree in extra for v in obj.data.vertices]
    left=min(x for x,y in corners)
    right=max(x for x,y in corners)
    top=min(y for x,y in corners)
    foot=max(y for x,y in corners)
    result=dict(bounds=[round(k,2) for k in (left,top,right,foot)],
                glassGap=round(left-edge,2))
    print('Bounds',result,flush=True)
    assert left>edge and left>310 and right<590 and top>25 and foot<288
    deps=bpy.context.evaluated_depsgraph_get()
    cascade=PROOF['parts']['cascade']
    groups=dict(steam=['T0 · Rising steam'],scale=['T0 · Tide staff'],
                cylinders=[o.name for o in s.objects if o.name.startswith('Fluids · ') and o.type=='MESH'],
                frame=['T0 · '+k for k in ('Polar mounts','Enamel stand','Meridians','Hydraulic lines')],
                spring=cascade['spring']['airObjects']+cascade['whitewater']['objects']+
                       cascade['race']['objects'])
    blockers={}
    for key,names in groups.items():
        assert names
        blockers[key]=[]
        for name in names:
            obj=s.objects[name]
            blockers[key].append((name,obj.matrix_world.inverted_safe(),BVHTree.FromObject(obj,deps)))
        result[key]=0
    for x in range(int(left),int(right)+1):
        for y in range(int(top),int(foot)+1):
            d=sight(x+.5,y+.5)
            if shot(extra,EYE,d):
                for key,trees in blockers.items():
                    if paths.trace(trees,EYE,d)[0]:
                        result[key]+=1
    print('Foreground',result,flush=True)
    assert not any(result[key] for key in groups)
    return result


def fine_checks(base,extra):
    """Use a 2x grid at the delicate edges of the clock and the Watch panes."""
    seen,covered=Counter(),Counter()
    changes=[]
    for x0,y0,x1,y1 in ((314,30,503,143),(565,187,583,221)):
        for x in range(x0*2,x1*2):
            for y in range(y0*2,y1*2):
                d=sight(.5*x+.25,.5*y+.25)
                host=shot(base,EYE,d)
                key=protected(host)
                if key:
                    seen[key]+=1
                    hit=shot(extra,EYE,d,(host[1]-EYE).length)
                    if hit:
                        covered[key]+=1
                        changes.append([.5*x+.25,.5*y+.25,hit[0].name,hit[3],key])
    return dict(seen=dict(seen),covered=dict(covered),changes=changes)


def background(s,base,extra):
    """Same 7 mm optical sampling used to choose the western abutment."""
    spec=PROOF['parts']['glass']
    c=Vector(spec['centre'])
    u=Vector((3.15,.98,0.)).normalized()
    def body(key):
        obj=s.objects[key]
        tree=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get())
        inv=obj.matrix_world.inverted()
        def cast(p,d):
            pt,n,i,dist=tree.ray_cast(inv@p,inv.to_3x3()@d,6.)
            return None if pt is None else obj.matrix_world@pt
        return cast
    shell=body('Glass · Hollow crown')
    jewel=body('Signal · Wind rose')
    counts=Counter()
    index=spec['ior']
    for i in range(-25,26):
        for j in range(-25,26):
            if (i*i+j*j)*.007**2>.18**2:
                continue
            p=EYE
            d=(c+.007*(i*u+j*Z)-EYE).normalized()
            for k,eta in enumerate((1/index,index,1/index,index)):
                if k==2 and jewel(p,d) is not None:
                    break
                pt=shell(p,d)
                n=(pt-c).normalized()
                if n.dot(d)>0:
                    n=-n
                a=-n.dot(d)
                d=(eta*d+(eta*a-sqrt(1.-eta*eta*(1.-a*a)))*n).normalized()
                p=pt+.00005*d
            else:
                counts['clear']+=1
                old=shot(base,p,d)
                assert old
                obj,q,n,f=old
                if 'Blue stone return' in obj.name:
                    counts['onAbutment']+=1
                if shot(extra,p,d,(p-q).length):
                    counts['occluded']+=1
                if n.dot(d)>0:
                    n=-n
                for hour,light in KEYS.items():
                    if (n.dot(light)>0 and shot(extra,q+.002*light,light)
                            and not shot(base,q+.002*light,light)):
                        counts[hour+'Shadow']+=1
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--quick', action='store_true')
    parser.add_argument('--survey', action='store_true')
    parser.add_argument('--map', action='store_true')
    args=parser.parse_args()
    s=launch(args.quick or args.survey)
    bank=bank_for(s)
    if args.survey:
        survey(bank)
        return
    m=load()
    lock=expose.signatures(s) if not args.quick else None
    objects=set(s.objects)
    palette=set(bpy.data.materials)
    assert not m.build(s,'control')['objects']
    start=perf_counter()
    report=m.build(s)
    bpy.context.view_layer.update()
    report['seconds']=round(perf_counter()-start,3)
    print('Fitting',json.dumps(report),flush=True)
    assert not m.build(s)['objects']
    extra=bank_for(s,report['objects'])
    assert set(s.objects)-objects=={obj for obj,tree in extra}
    assert set(bpy.data.materials)==palette
    if args.map:
        survey(bank+extra)
    for obj,tree in extra:
        assert not obj.data.validate(),obj.name
        assert all(m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value==0
                   for m in obj.data.materials)
    isolated=contacts(bank,extra)
    print('Detached',len(isolated),json.dumps(isolated[:15]),flush=True)
    coverage=count(bank,extra)
    print('Coverage',json.dumps({k:v for k,v in coverage.items() if k not in ('old','scope')}),flush=True)
    summary=dict(host=str(ARCHIVE),quick=args.quick,build=report,coverage=coverage,detached=isolated)
    assert not coverage['lost'] and not isolated
    assert coverage['scope']['Clock']['dayWarmStone']>coverage['old']['Clock']['dayWarmStone']
    for hour in KEYS:
        key=hour+'WarmStone'
        assert coverage['trial'][key]>coverage['host'][key]+coverage['cast'].get(key,0)
    if not args.quick:
        assert expose.signatures(s)==lock
        summary['clearance']=clearances(s,extra)
        summary['fine']=fine_checks(bank,extra)
        print('Fine',summary['fine'],flush=True)
        assert not set(summary['fine']['covered'])-{'windows','stair'}
        summary['star']=background(s,bank,extra)
        print('Star',summary['star'],flush=True)
        assert summary['star']==dict(clear=1590,onAbutment=1590)
    file='preview' if args.quick else 'verified'
    (OUT/(file+'.json')).write_text(json.dumps(summary,indent=2),encoding='utf-8')


if __name__ == '__main__':
    main()

