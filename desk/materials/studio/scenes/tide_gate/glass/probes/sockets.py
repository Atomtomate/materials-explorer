"""Audit only the fitted parts of model-5. No sky, camera or renders."""
import argparse
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import sys
from types import ModuleType

import bpy
import cycles_device

from .. import module, option
from .run import digest, treatment


FIVE = Path('D:/Constellate-render-cache/TideGate/joint/model-5/code/scenes/tide_gate')


def fingerprint(s):
    """Match vertex positions, winding and normals at all four bonded seats."""
    m=s.objects['Glass · Hollow crown'].data
    m.calc_loop_triangles()
    seats=[]
    for sign in (-1,1):
        for radius in (.382,.398):
            vs={v.index:tuple(v.co) for v in m.vertices if abs(v.co.x)<.019
                and abs(v.co.y)<.019 and abs(sign*v.co.z-radius)<.001}
            ts=[(tuple(f.vertices),tuple(f.normal),f.material_index,f.use_smooth,
                 [tuple(m.corner_normals[k].vector) for k in f.loops])
                for f in m.loop_triangles if all(i in vs for i in f.vertices)]
            assert len(vs)==9 and len(ts)==8
            assert all(t[2]==0 and t[3] for t in ts)
            seats.append((vs,ts))
    mesh,materials=[],[]
    for obj in s.objects:
        assert obj.type=='MESH' and obj.name.startswith('Glass · ')
        assert not obj.data.validate()
        mesh.append(([tuple(v.co) for v in obj.data.vertices],
                     [(tuple(p.vertices),p.use_smooth) for p in obj.data.polygons]))
        materials.append([p.material_index for p in obj.data.polygons])
        for mat in obj.data.materials:
            assert mat.name.startswith('Glass · ')
            assert not any(n.type=='EMISSION' for n in mat.node_tree.nodes)
            nodes = [(n.type,[(v.name,repr(v.default_value) if isinstance(v.default_value,(int,float))
                            else tuple(v.default_value) if hasattr(v.default_value,'__len__')
                            else str(v.default_value)) for v in n.inputs if hasattr(v,'default_value')])
                     for n in mat.node_tree.nodes]
            links = [(e.from_node.name,e.from_socket.identifier,e.to_node.name,e.to_socket.identifier)
                     for e in mat.node_tree.links]
            materials.append((mat.name,nodes,links))
    return dict(patches=sha256(repr(seats).encode()).hexdigest(),
                geometry=sha256(repr(mesh).encode()).hexdigest(),
                finish=sha256(repr(materials).encode()).hexdigest())


def check(a):
    parent=ModuleType('socket5')
    parent.__path__=[str(a.five.resolve())]
    sys.modules[parent.__name__]=parent
    frame,paint,signal,sockets=[import_module('socket5.'+k) for k in
                                 ('frame','paint','signal.module','retainers')]
    frozen={k:digest(a.five/k) for k in ('signal/module.py','frame.py','paint.py',
            'joinery.py','retainers.py','glass/module.py','glass/shoulder.py','glass/window.py')}
    assert frozen['retainers.py']=='60dcfac02d2650a4e19de0f42862c392fbd16a764939388bdbaf26e1c51cf774'
    for k in ('module','shoulder','window'):
        assert frozen['glass/'+k+'.py']==digest(Path(module.__file__).parent/(k+'.py'))
    out={}
    for name in ['original','plus5','finish-ar','pick-ar',*a.extra]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s=bpy.context.scene
        device=cycles_device.configure(s)
        s['tideMood'],s['tideStar']='day',False
        record=treatment(s,name)
        bpy.context.view_layer.update()
        assert record['emitters']==0 and len(s.objects)==2
        rec=fingerprint(s)
        assert not signal.build(s)['active']
        materials=paint.palette()
        frame.build(s,materials,'control')
        rec['assembly']=sockets.build(s,materials)
        rec['checks']=sockets.inspect(s)
        out[name]=rec
        print(name,rec['checks'],flush=True)
    assert len({r['patches'] for r in out.values()})==1
    assert len({out[k]['geometry'] for k in ['plus5','finish-ar','pick-ar']})==1
    assert out['finish-ar']['finish']==out['pick-ar']['finish']
    for name in a.extra:
        if name.startswith('quiet-'):
            assert out[name]['geometry']==out['pick-ar']['geometry']
    for mood in ('day','dawn','night'):
        for state in ('control','field'):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            s=bpy.context.scene
            cycles_device.configure(s)
            s['tideMood'],s['tideStar']=mood,True
            def snapshot():
                return (s.world,s.camera,s.render.engine,s.cycles.device,s.view_settings.exposure,
                        s['tideMood'],s['tideStar'])
            setup=snapshot()
            rec=option.build(s,state)
            assert snapshot()==setup and rec['state']==state and rec['mood']==mood
            assert not rec['emitters'] and len(s.objects)==(2 if state=='field' else 1)
            assert all(o.type=='MESH' and o.name.startswith('Glass · ') for o in s.objects)
            if state=='field':
                assert rec['startPolarDeg']==55 and rec['film_ior']==1.23
                assert not rec['rearRoughness'] and rec['innerCapDeg']==50
                assert rec['suppressedVertices']==0 and rec['drops']==15
                mesh=s.objects['Glass · Hollow crown'].data
                film=next(n for n in mesh.materials[1].node_tree.nodes if n.type=='BSDF_GLASS')
                assert abs(film.inputs['Thin Film IOR'].default_value-1.23)<1e-6
                assert abs(film.inputs['Thin Film Thickness'].default_value-550/(4*1.23))<1e-4
                assert sum(p.material_index==1 for p in mesh.polygons)==2*20*144
    a.output.write_text(json.dumps(dict(model='model-5',version=bpy.app.version_string,
        device=device,frozen=frozen,cases=out),indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('extra',nargs='*')
    p.add_argument('--five',type=Path,default=FIVE)
    check(p.parse_args())
