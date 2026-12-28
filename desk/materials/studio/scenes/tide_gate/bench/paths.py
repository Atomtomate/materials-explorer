"""Geometric sightline checks. A volume is not an opaque blocker."""
import argparse
from collections import Counter
import json
from math import cos,sin,radians
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .. import expose,port
from ..dust import module as dust


def opaque(m):
    if not m or not m.node_tree:
        return True
    return any(n.inputs['Surface'].is_linked for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL')


def visible_shells(s, deps):
    for obj in s.objects:
        if (obj.hide_render or obj.type!='MESH' or obj.name==dust.PREFIX+dust.MOTES or
                not any(opaque(m) for m in obj.data.materials)):
            continue
        tree = BVHTree.FromObject(obj,deps)
        yield obj.name,obj.matrix_world.inverted_safe(),tree


def trace(bank,p,d,limit=800):
    first,who = limit,None
    for name,inv,bvh in bank:
        local = inv.to_3x3()@d
        far = first*local.length
        hit = bvh.ray_cast(inv@p,local.normalized(),far)
        if hit[0] is not None:
            first,who = hit[3]/local.length,name
    return who,first


def axis(a,e):
    a,e = radians(a),radians(e)
    return Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e)))


def sun(s,bank,a,e):
    d = axis(a,e)
    inside = [q for q in bank if q[0].startswith(dust.PREFIX)]
    outside = [q for q in bank if not q[0].startswith(dust.PREFIX)]
    direct = [Vector(dust.world(p)) for p,_,_ in dust.layout()
              if not trace(inside,Vector(dust.world(p)),d,4)[0]]
    block = [trace(outside,p,d)[0] or 'clear' for p in direct]
    return dict(azimuth=a,elevation=e,open=len(direct),blockers=dict(Counter(block)))


def channel(s,bank):
    results = {}
    eye = s.camera.location
    def add(key,pupil,dist):
        target = Vector(pupil)
        uv = world_to_camera_view(s,s.camera,target)
        what,where = trace(bank,eye,(target-eye).normalized(),(target-eye).length-dist)
        results[key] = dict(u=round(uv.x,6),v=round(1-uv.y,6),blocker=what,
                            closest_m=round(where,4))
    for k,data in {**port.TOWERS,'Beam':port.GATE}.items():
        add(k,data[0],.739)
    for i,xy in enumerate(port.BUOYS):
        add('Buoy'+str(i+1),(*xy,1.18),.37)
    add('Hatch',dust.world((0,-.469,1.03)),.012)
    add('Pilot',dust.world((.102,-.291,1.40)),.025)
    add('Star',(-.98,-.25,2.025),.418)
    staff=s.objects.get('T0 · Tide staff')
    if staff:
        add('Staff',staff.matrix_world@Vector((*port.ROD,1.57)),.077)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--without',nargs='+',choices=expose.FABRIC,default=[])
    parser.add_argument('--sweep',action='store_true')
    expose.fitting.arguments(parser)
    a = parser.parse_args()
    args = argparse.Namespace(view='inlet',width=1600,seed=1827,samples=1,bounces=4,
                              lamps=['all'],groups=True,without=a.without,control=[],fit=a.fit,fittings=a.fittings,craft=a.craft)
    s,record = expose.assemble(args,'dawn')
    deps = bpy.context.evaluated_depsgraph_get()
    bank = list(visible_shells(s,deps))
    key = record['natural']
    paths = dict(dawn=sun(s,bank,key['azimuth'],key['elevation']),
                 targets=channel(s,bank),source=record['source'])
    if a.sweep:
        paths['sweep'] = [sun(s,bank,i/4.,8.2) for i in range(84,118)]
        for row in paths['sweep']:
            if row['blockers'].get('clear'):
                print(row)
    print(paths['dawn'])
    print(paths['targets'])
    a.dest.write_text(json.dumps(paths,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
