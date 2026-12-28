"""Check the bracket against the real lamp, drum, guards and plants in each pose."""
from argparse import ArgumentParser,Namespace
import json
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from .. import expose
from ..inventory import reader

NAMES=['T0 · Oil reader','T0 · Fired mantle','T0 · Reader bracket']
LOCATIONS=['shelf','shortarm','bracket','longarm']


def body(scene,arm):
    deps=bpy.context.evaluated_depsgraph_get()
    roi=(Vector((-1.5,-1.15,.85)),Vector((-.846,-.556,1.545)))
    def in_region(obj):
        pts=[obj.matrix_world@Vector(p) for p in obj.bound_box]
        return all(min(p[i] for p in pts)<roi[1][i] and max(p[i] for p in pts)>roi[0][i] for i in range(3))
    def tree(obj):
        item=obj.evaluated_get(deps)
        mesh=item.data
        return BVHTree.FromPolygons([item.matrix_world@p.co for p in mesh.vertices],
                                    [tuple(p.vertices) for p in mesh.polygons])
    work={obj.name:tree(obj) for obj in scene.objects if obj.type=='MESH'
          and not obj.hide_render and in_region(obj) and ('Volume' not in obj.name)}
    assert all(n in work for n in NAMES[:2])
    if arm!='shelf':
        assert NAMES[2] in work
    details={}
    for i,name in enumerate(NAMES):
        if name not in work:continue
        row={}
        for candidate,other in work.items():
            if candidate==name or candidate in NAMES[:i]:continue
            contact=work[name].overlap(other)
            if contact:
                row[candidate]=len(contact)
        details[name]=row
    o=scene.objects[NAMES[0]]
    p=o.matrix_world@reader.P
    uv=world_to_camera_view(scene,scene.camera,p)
    return dict(position=list(p),uv=[uv.x,1-uv.y],candidates=len(work),intersections=details)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--positions',nargs='+',choices=LOCATIONS,default=LOCATIONS)
    a=parser.parse_args()
    reports={}
    for arm in a.positions:
        args=Namespace(view='inlet',width=1024,seed=1827,samples=1,bounces=4,ev=0.,lamps=['all'],groups=True,
                   without=['air','sky','water','city','ferry','cascade','port','gardens'],control=[],
                   fit=['clear','kite','cartridge'],fittings=['pivots','meridians','valve','stand','reader','cleat'],
                   craft=['sockets','wick','rain']+([arm] if arm!='shelf' else []))
        scene,record=expose.assemble(args,'night')
        x=body(scene,arm)
        print(arm,x,flush=True)
        reports[arm]={**x,'source':record['source'],'light':record['parts']['wick']}
    a.dest.parent.mkdir(parents=True,exist_ok=True)
    with a.dest.open('x',encoding='utf8') as f:
        json.dump(reports,f,indent=2,ensure_ascii=False)
        f.write('\n')


if __name__=='__main__':
    main()
