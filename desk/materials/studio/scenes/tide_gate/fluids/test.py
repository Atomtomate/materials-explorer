"""Audit the component in fresh scenes without rendering. Optionally check archived plates."""
from hashlib import sha256
import json
from math import asin, cos, degrees, isclose, pi, sqrt, tan
from pathlib import Path
import sys

import bmesh
import bpy
import cycles_device

from . import module as m
from .study import SOURCE, VIEWS, CHARTS, prepare, chart

HERE = Path(__file__).parent


def cylinder():
    """Horizontal parallel ray. n*r*sin(theta) is invariant at concentric walls."""
    for label, _, v, R, r, *_, index, loss in m.COLUMNS:
        for n in (1.,index):
            for f in (0, .5, .75, .9, .98):
                b = R*f
                if b>=n*r:
                    print(label, n, f, 'total internal reflection')
                    continue
                turn = 2*(asin(f)-asin(f/m.GLASS)+asin(b/(m.GLASS*r))-asin(b/(n*r)))
                chord = 2*sqrt(r*r-(b/n)**2)
                rail = b/cos(turn) - (-242.25-v)*tan(turn)
                print(label, n, f, 'chord mm, deflection deg, rail mm',
                      tuple(round(x,2) for x in (chord,degrees(turn),rail)))


def bounds(scene):
    bpy.context.view_layer.update()
    local = m.FRAME.inverted()
    dep = bpy.context.evaluated_depsgraph_get()
    xyz = []
    for obj in scene.objects:
        assert obj.type == 'MESH' and obj.name.startswith(m.PREFIX)
        ev = obj.evaluated_get(dep)
        transformation = local @ ev.matrix_world
        xyz.extend(tuple(v*1000 for v in transformation @ vert.co) for vert in ev.data.vertices)
    limits = []
    for axis, (lo, hi) in zip(zip(*xyz), ((53,302),(-331,-216),(1220,1551))):
        assert min(axis)>=lo-.001 and max(axis)<=hi+.001, (min(axis), max(axis))
        limits.append((round(min(axis),3), round(max(axis),3)))
    feed=bpy.data.objects[m.PREFIX+'Feed'].data.vertices
    end=[v.co for v in feed if abs(v.co.x-.053)<1e-6]
    assert end and abs(sum(v.y+.26 for v in end))<1e-5 and abs(sum(v.z-1.264 for v in end))<1e-5
    return limits


def boundaries():
    volumes = {}
    for key in ('Oil','Aqua','Opal','Ruby flutes'):
        me = bpy.data.objects[m.PREFIX+key].data
        bm = bmesh.new()
        bm.from_mesh(me)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges), key
        remaining = set(bm.faces)
        pieces = []
        while remaining:
            todo=[remaining.pop()]
            signed=0
            while todo:
                face = todo.pop()
                signed += face.normal.dot(face.calc_center_median())*face.calc_area()/3
                for e in face.edges:
                    for other in e.link_faces:
                        if other in remaining:
                            remaining.remove(other)
                            todo.append(other)
            pieces.append(signed*1e6)
        assert len(pieces)==(1+len(m.POCKETS) if key=='Oil' else 1)
        assert sum(piece>0 for piece in pieces)==1
        volumes[key]=[round(v,5) for v in sorted(pieces,reverse=True)]
        bm.free()
    for spec in m.COLUMNS:
        key, x, y, r, bore, lo, hi, level, lift, n, loss = spec
        me = bpy.data.objects[m.PREFIX+key].data
        assert len(me.materials)==1
        indices=me.attributes["relativeIOR"].data
        assert all(p.use_smooth and isclose(indices[i].value, n/m.GLASS if i<80 else n, abs_tol=1e-6)
                   for i,p in enumerate(me.polygons))
        jacket=bpy.data.objects[m.PREFIX+key+' jacket'].data
        assert {tuple(v.co) for v in jacket.vertices[-80:]}=={tuple(v.co) for v in me.vertices[80:160]}
        # A hole removes volume from the enclosing liquid. Triangulation
        # makes each polygonal bubble slightly smaller than an ideal sphere.
        ideal = sorted(4*pi*r**3/3000 for *_,r in m.POCKETS) if key=='Oil' else []
        assert all(.97 < -measured/sphere < 1. for measured,sphere in zip(volumes[key][1:],ideal))
        assert lo<level<level+lift<hi and 0<bore<r
    return volumes


def setup(mood, switch, state, backend):
    scene=prepare(320, 1)
    device=cycles_device.configure(scene, backend)
    scene['tideMood'],scene['tidePilot']=mood,switch
    def globals_():
        return (scene.world,tuple(scene.world.color),scene.camera,scene.render.engine,
                scene.cycles.device,scene.cycles.samples,scene.render.resolution_x,
                scene.view_settings.exposure,scene.view_settings.look)
    before=globals_()
    record=json.loads(json.dumps(m.build(scene,state)))
    assert globals_()==before
    on=mood!='day' and switch
    assert record['pilot'] is on
    emitters=[]
    for obj in scene.objects:
        for mat in obj.data.materials:
            assert mat.name.startswith(m.PREFIX)
            for node in mat.node_tree.nodes:
                assert node.type!='EMISSION'
                if node.type=='BSDF_PRINCIPLED' and node.inputs['Emission Strength'].default_value:
                    emitters.append(obj.name.removeprefix(m.PREFIX))
    assert sorted(emitters)==(['Aqua pilot strip','Oil pilot strip','Pilot button','Warning backing'] if on else [])
    for key in ['Oil','Aqua']:
        nodes = bpy.data.objects[m.PREFIX+key].data.materials[0].node_tree.nodes
        assert any(n.type=='VOLUME_ABSORPTION' for n in nodes)==(state=='field')
    return scene, device


def archive():
    report=json.loads((HERE/'report.json').read_text(encoding="utf-8"))
    data=json.loads((HERE/'measurements.json').read_text(encoding="utf-8"))
    assert report['id']=='fluids' and report['ready'] and report['status']=='verified'
    for k in ('title','control','field','held','result','limits','next','sources'):
        assert report[k]
    labels=[p['label'] for p in report['plates']]
    assert len(set(labels))==len(labels)>=2
    assert all(s['url'].startswith('https://') and s['title'] and s['use'] for s in report['sources'])
    ids=[Path(p['file']).stem for p in report['plates']]
    assert len({tuple(data['frames'][i]['size']) for i in ids})==1
    assert set(data['frames'])==set(VIEWS+CHARTS)
    for k,v in data['frames'].items():
        assert v['source']==SOURCE
        assert v['plate']==sha256((HERE/'plates'/(k+'.webp')).read_bytes()).hexdigest()
    assert all((HERE/p['file']).is_file() for p in report['plates'])
    print("Validated report and all plate hashes")


if __name__=="__main__":
    cylinder()
    device=None
    for mood,switch,state in [('dawn',True,'field'), ('night',True,'field'), ('day',True,'field'),
                              ('dawn',False,'field'), ('night',False,'control')]:
        scene,dev=setup(mood,switch,state,device['backend'] if device else None)
        assert device in (None,dev)
        device=dev
        if mood=='dawn' and switch:
            print("Local bounds mm",bounds(scene))
            print("Signed volumes mL",boundaries())
    for case in CHARTS:
        scene=prepare(320,1)
        assert cycles_device.configure(scene,device['backend'])==device
        chart.chart(scene,case,4)
    print("Geometry, states, switches, charts OK")
    if '--archive' in sys.argv:
        archive()
