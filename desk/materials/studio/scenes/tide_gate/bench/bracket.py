"""Compare four physical placements of the same reading lamp.

Sample the same camera rays hitting the quay. Integrate the visible part
of a uniform sphere over solid angle against the normal. This measures
access to the source with the cage present, before transmission, indirect
light or the weathered materials change the result.
"""
from argparse import ArgumentParser,Namespace
from collections import Counter
import json
from math import sqrt,sin,cos,pi
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .. import expose
from ..frame import U,V,ORIGIN
from ..inventory import reader

IGNORE={'T0 · Fired mantle','T0 · Salt spray on the landing'}
R=.054
LABEL={'T0 · Mooring lines':'rope','T0 · Spray garden':'planting',
       'T0 · Slippery running boards':'deck','T0 · Enamel stand':'enamel'}


def make_tree(scene):
    """Opaque parts of the local test. Keep the guard but remove the opal."""
    deps=bpy.context.evaluated_depsgraph_get()
    verts,faces,names=[],[],[]
    for obj in scene.objects:
        if obj.type!='MESH' or obj.hide_render or obj.name in IGNORE:
            continue
        ev=obj.evaluated_get(deps)
        mesh=ev.data
        include=set()
        for i,m in enumerate(mesh.materials):
            if m and m.node_tree and m.name!=reader.GLOBE and any(
                n.inputs['Surface'].links for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'):
                include.add(i)
        if not include:
            continue
        start=len(verts)
        w=ev.matrix_world
        verts.extend(w@p.co for p in mesh.vertices)
        key=LABEL.get(obj.name,obj.name)
        for f in mesh.polygons:
            if f.material_index in include:
                faces.append(tuple(k+start for k in f.vertices))
                names.append(key)
    return BVHTree.FromPolygons(verts,faces),names


def samples(scene,tree,labels,stride=5):
    """Regular grid of true projected pixel centres on four selected receivers."""
    width,height=scene.render.resolution_x,scene.render.resolution_y
    camera=scene.camera
    rotation=camera.matrix_world.to_3x3()
    eye=camera.matrix_world.translation
    for j in range(310,height,stride):
        for i in range(0,631,stride):
            direction=(rotation@Vector(((i+.5-.5*width)*36/(width*32),
                                       (.5*height-j-.5)*36/(width*32),-1.))).normalized()
            point,n,idx,dist=tree.ray_cast(eye,direction,6.)
            if point is None or labels[idx] not in LABEL.values():
                continue
            if direction.dot(n)>0:
                n=-n
            yield (i,j),labels[idx],point,n


def illumination(tree,target,centre,n,count):
    d=centre-target
    assert d.length>R
    # Uniform solid angle over the apparent sphere. No random brightness
    # threshold or texture mask. The source subtends 2π(1-cos(a)).
    omega=1.-sqrt(1.-(R/d.length)**2)
    w=d.normalized()
    u=w.orthogonal().normalized()
    v=w.cross(u)
    energy,naked,hits=0.,0.,0
    p=target+.00015*n
    offset=(p-centre)
    k=offset.length_squared-R*R
    for i in range(count):
        z=1.-omega*(i+.5)/count
        t=i*2.399963229728653
        r=sqrt(1.-z*z)
        axis=w*z+r*(cos(t)*u+sin(t)*v)
        dot=n.dot(axis)
        if dot<=0:continue
        naked+=dot
        projection=-offset.dot(axis)
        stop=projection-sqrt(max(0.,projection*projection-k))
        if tree.ray_cast(p,axis,stop-.0001)[0] is not None:
            continue
        energy+=dot
        hits+=1
    return (energy*2*omega/count,naked*2*omega/count,hits)


def row(samples):
    assert samples
    v=np.array(samples,dtype=np.float64)
    actual,bare,count=v.T
    return dict(n=len(samples),mean=float(actual.mean()),bare=float(bare.mean()),
                open=int((count>0).sum()),median=float(np.median(actual)),
                p95=float(np.percentile(actual,95)),peak=float(actual.max()))


def test(arm,sub,stride):
    args=Namespace(view='inlet',width=1024,seed=1827,samples=1,bounces=4,ev=0.,lamps=['all'],groups=True,
                   without=['air','sky','water','city','ferry','cascade','port','gardens'],control=[],
                   fit=['clear','kite','cartridge'],fittings=['pivots','meridians','valve','stand','reader','cleat'],
                   craft=['sockets','wick','rain']+([arm] if arm else []))
    scene,record=expose.assemble(args,'night')
    light=scene.objects['T0 · Oil reader']
    centre=light.matrix_world@reader.P
    test=record['parts']['wick']['seat']
    assert np.max(np.abs(np.array(test['centreMm'])*.001-np.array(centre)))<1.e-6
    tree,labels=make_tree(scene)
    out={}
    for xy,label,point,n in samples(scene,tree,labels,stride):
        out[xy]=(label,tuple(point),illumination(tree,point,centre,n,sub))
    print(arm or 'on shelf',len(out),dict(Counter(v[0] for v in out.values())),flush=True)
    return dict(centre=list(centre),wick=test,arm=record['parts'].get('bracket'),source=record['source']),out


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--sub',type=int,default=53)
    p.add_argument('--stride',type=int,default=5)
    opts=p.parse_args()
    opts.dest.mkdir(parents=True,exist_ok=True)
    results,sets={},{}
    for arm in ('','shortarm','bracket','longarm'):
        key=arm or 'shelf'
        results[key],sets[key]=test(arm,opts.sub,opts.stride)
    # Reject any point hidden or replaced by the full assembly in any pose.
    shared=set.intersection(*(set(xs) for xs in sets.values()))
    accepted=sorted(k for k in shared if all(sets['shelf'][k][0]==xs[k][0] and
        (Vector(sets['shelf'][k][1])-Vector(xs[k][1])).length<.00005 for xs in sets.values()))
    for key,xs in sets.items():
        stats={label:row([xs[k][2] for k in accepted if xs[k][0]==label]) for label in LABEL.values()}
        results[key].update(covered=len(xs),shared=len(accepted),zones=stats)
        print(key,[(a,b['n'],b['open'],round(b['mean'],6)) for a,b in stats.items()],flush=True)
    output=dict(positions=results,sub=opts.sub,stride=opts.stride,
                method='E/(pi L), 54 mm radius. Unoccluded portion facing the eye-side vertex normal.')
    (opts.dest/('bracket-'+str(opts.sub)+'-'+str(opts.stride)+'.json')).write_text(
        json.dumps(output,indent=2,ensure_ascii=False)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
