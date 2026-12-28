"""Audit the engineering fit, actual camera sightlines and independent UV transfer."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import time

import bpy
import bmesh
import cycles_device

from . import rig,trace,intervention,beam,uv
from .. import prism, module as old


def geometry(ob):
    mesh = ob.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_contiguous for e in bm.edges)
    assert min(f.calc_area() for f in bm.faces)>1e-10
    volume = bm.calc_volume(signed=True)
    assert volume>0
    bm.free()
    back = [p for p in mesh.polygons if mesh.materials[p.material_index].name.endswith('Table')]
    assert len(back)==16 and min(p.normal.y for p in back)>.99999
    area = sum(p.area for p in back)
    assert max(v.co.length for v in mesh.vertices)<.1351
    assert len([v for v in mesh.vertices if v.co.length>.134])==8
    return dict(faceCount=len(mesh.polygons),volumeCm3=volume*1.e6,tableMm2=area*1.e6,
                coords=sha256(repr([tuple(v.co) for v in mesh.vertices]).encode()).hexdigest())


def powers(ob):
    ret = {}
    for m in ob.data.materials:
        b = m.node_tree.nodes.get('Principled BSDF')
        assert b and not b.inputs['Emission Strength'].is_linked
        ret[m.name]=b.inputs['Emission Strength'].default_value
    return ret


def contract(device):
    out=[]
    shape=None
    for mood,switch,state,active in (
            ('dawn',True,'field',True), ('dawn',False,'field',False),
            ('night',True,'field',True), ('night',False,'field',False),
            ('night',True,'control',False), ('day',True,'field',False),
            ('day',False,'field',False), ('day',True,'control',False)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        assert device==cycles_device.configure(s,device['backend'])
        s['tideMood'],s['tideStar']=mood,switch
        def signature():
            return (s.world,s.camera,s.compositing_node_group,s.render.engine,s.cycles.samples,
                    s.render.resolution_x,s.render.resolution_y,tuple(s.items()))
        before=signature()
        report=prism.build(s,state)
        assert before==signature()
        assert len(s.objects)==5 and all(ob.type=='MESH' for ob in s.objects)
        rose=s.objects[trace.ROSE]
        g=geometry(rose)
        if shape is None:
            shape=g['coords']
        assert shape==g['coords']
        levels=powers(rose)
        assert report['active']==active==(max(levels.values())>0.)
        assert levels[old.PREFIX+'Table']==(10. if active else 0.)
        assert not len(bpy.data.lights)
        assert len([m for m in bpy.data.materials if m.name.startswith(old.PREFIX)])==9
        for ob in s.objects:
            if ob==rose:
                continue
            for m in ob.data.materials:
                for n in m.node_tree.nodes:
                    assert n.type!='EMISSION'
                    if n.type=='BSDF_PRINCIPLED':
                        assert n.inputs['Emission Strength'].default_value==0
        out.append(dict(mood=mood,switch=switch,state=state,peak=max(levels.values()),
                        rear=levels[old.PREFIX+'Table']))
    return out,shape


def collect(s,dest,name,transfer):
    start=time.monotonic()
    stone=s.objects[trace.ROSE]
    stats=geometry(stone)
    parts=trace.Tree(s)
    shell=trace.Tree(s,(trace.SHELL,))
    eye=trace.Sensor(s)
    data = dict(geometry=stats,spots=trace.extra_marks(eye,parts),poles=trace.housing(s,eye,parts,shell),
                receivers=trace.marks(eye,parts,shell))
    print(name,data['geometry'],data['poles'])
    print(name,{k:(v['pixel'],v['shift'],len(v['pixels'])) for k,v in data['receivers'].items()})
    data['masks'],data['facets']=trace.material_masks(eye,parts)
    data['aperture']=trace.aperture(eye,parts)
    print(name,data['aperture'])
    print(name,{k:len(v) for k,v in data['masks'].items()})
    (dest/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    if transfer:
        transferPath=dest/name
        transferPath.mkdir(parents=True,exist_ok=True)
        flow=beam.inspect(s,parts,transferPath)
        (dest/(name+'-uv.json')).write_text(json.dumps(flow,indent=2)+'\n',encoding='utf-8')
    print(name,'seconds',round(time.monotonic()-start,2))
    return stats


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,default=rig.ORIGINAL)
    cli.add_argument('--dest',type=Path,default=rig.DEST/'rays')
    cli.add_argument('--transfer',action='store_true')
    args=cli.parse_args()
    args.dest.mkdir(parents=True,exist_ok=True)
    expose=rig.lock(args.root)
    s,record=rig.prepare(expose,'night',local=True)
    device=record['device']
    a=collect(s,args.dest,'old',args.transfer)
    intervention.apply(s,'prism','on',[])
    b=collect(s,args.dest,'prism',args.transfer)
    assert abs(a['tableMm2']-b['tableMm2'])<.01
    for mode in ('ink','metal'):
        s,_=rig.prepare(expose,'night',local=True,pinned=device)
        print(mode,intervention.apply(s,'old','on',[mode]))
    checks,shape=contract(device)
    assert b['coords']==shape
    sources=[Path(module.__file__) for module in (rig,trace,intervention,prism,old,beam,uv)]+[Path(__file__)]
    receipt=dict(device=device,revision=rig.digest(rig.ROOT/'lock.json'),checks=checks,
                 worker={file.name:rig.digest(file) for file in sources})
    (args.dest/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print('All checks passed',device)


if __name__=='__main__':
    main()
