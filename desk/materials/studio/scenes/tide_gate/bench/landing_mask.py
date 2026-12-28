"""Visible dock materials, identified by a ray through each full-image pixel centre."""
from argparse import ArgumentParser,Namespace
from pathlib import Path
from collections import Counter
import json
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .. import expose
from ..dust import module as locker


def identify(s):
    dg=bpy.context.evaluated_depsgraph_get()
    vertices,polys,labels=[],[],[]
    for obj in s.objects:
        if obj.type!='MESH' or obj.hide_render or obj.name=='T0 · Salt spray on the landing':
            continue
        ev=obj.evaluated_get(dg)
        mesh=ev.data
        names={}
        for i,m in enumerate(mesh.materials):
            if not m or not m.node_tree or not any(n.inputs['Surface'].links for n in
                        m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'):
                continue
            key={'T0 · Mooring lines':'rope','T0 · Slippery running boards':'deck',
                 'T0 · Enamel stand':'enamel'}.get(obj.name,'other')
            if obj.name=='T0 · Spray garden':
                key='bloom' if m.name.endswith(('Marguerite','pollen')) else 'leaves'
            if obj.name.startswith(locker.PREFIX):
                key='locker'
            names[i]=key
        if not names:
            continue
        start=len(vertices)
        vertices.extend(ev.matrix_world@v.co for v in mesh.vertices)
        for f in mesh.polygons:
            if f.material_index in names:
                polys.append(tuple(v+start for v in f.vertices))
                labels.append(names[f.material_index])
    return BVHTree.FromPolygons(vertices,polys),labels


def main(args):
    record=json.loads(args.input.read_text(encoding='utf8'))
    w,h=record['fullSize']
    left,top,right,bottom=record['clip']
    assert [w,h]==[1536,864] and record['view']=='inlet'
    options=Namespace(view='inlet',width=w,seed=1827,samples=1,bounces=5,ev=0.,lamps=['all'],groups=True,
                   without=['air','sky','water','city','ferry','cascade','port','gardens'],control=[],
                   fit=['octant','kite','cartridge'],fittings=['pivots','meridians','valve','stand','reader','cleat'],
                   craft=['sockets','wick','rain','bracket','footlight','petals'])
    s,local=expose.assemble(options,'night')
    for k in ('quay.py','frame.py','swing.py','iris.py','skirt.py','wick.py','joinery.py','paint.py'):
        assert record['source'][k]==local['source'][k],k
    assert list(record['camera'][0])==list(local['camera'][0])
    tree,labels=identify(s)
    camera=s.camera
    basis=camera.matrix_world.to_3x3()
    eye=camera.matrix_world.translation
    keys=['other','bloom','leaves','rope','deck','enamel','locker']
    mask=np.zeros((bottom-top,right-left),dtype='u1')
    for y in range(top,bottom):
        for x in range(left,right):
            d=(basis@Vector(((x+.5-.5*w)*36/(w*32),(.5*h-y-.5)*36/(w*32),-1.))).normalized()
            point,n,idx,distance=tree.ray_cast(eye,d,6.)
            if point is not None:
                mask[y-top,x-left]=keys.index(labels[idx])
    counts=Counter(keys[i] for i in mask.ravel())
    print(counts)
    assert all(counts[k]>100 for k in keys)
    dest=args.input.parent/'dock-mask.bin'
    dest.write_bytes(mask.tobytes())
    dest.with_suffix('.json').write_text(json.dumps(dict(keys=keys,clip=record['clip'],counts=counts,
        digest=expose.digest(dest),source=local['source']),indent=2,ensure_ascii=False)+'\n',encoding='utf8')


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('input',type=Path)
    main(p.parse_args())
