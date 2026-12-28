"""Verify the floor contacts, arm drape and two bearings of a packed room."""
from collections import Counter
import json
import os
from pathlib import Path
import re
import sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from library.components.test_gauge import coordinates,transformed
from ..trial import stage,evidence
from .lab import fingerprint


def inspect(s):
    graph=bpy.context.evaluated_depsgraph_get()
    def pieces(code):
        group=next(c for c in bpy.data.collections if c.name.startswith(code+' · '))
        return [o for o in group.objects if o.type in ('MESH','CURVE')]
    def base(o):
        return o.name.split('.')[0]

    trees={}
    def triangles(o):
        if o not in trees:
            v=o.evaluated_get(graph)
            mesh=v.to_mesh()
            try:
                pts=transformed(coordinates(mesh),v.matrix_world)
                trees[o]=BVHTree.FromPolygons(pts,[list(p.vertices) for p in mesh.polygons])
            finally:
                v.to_mesh_clear()
        return trees[o]

    floor=triangles(s.objects['Floor'])
    group={'Small table':1,'Turned foot':4,'Library plinth':1,'Travel trunk':1,'Travelling case':1}
    feet=[o for o in s.objects if base(o) in group]
    assert Counter(map(base,feet))==group
    contacts={}
    for o in feet:
        v=o.evaluated_get(graph)
        mesh=v.to_mesh()
        try:
            xyz=transformed(coordinates(mesh),v.matrix_world)
            sole=xyz[xyz[:,1]<=np.min(xyz[:,1])+.001]
            offsets=[]
            for x,y,z in sole:
                hit=floor.ray_cast((x,y+40,z),(0,-1,0))[0]
                assert hit is not None,o.name
                offsets.append(abs(y-hit.y))
            error=max(offsets)
            assert error<.005,(o.name,error)
            contacts[o.name]={'points':len(offsets),'maxAbsGapMm':round(float(error),7)}
        finally:
            v.to_mesh_clear()

    objects={k:pieces(k) for k in ('02','13','14','16','17','18','21','22')}
    def bounds(o):
        corners=[o.matrix_world@Vector(p) for p in o.bound_box]
        return tuple((min(rows),max(rows)) for rows in zip(*corners))
    boxes={o:bounds(o) for sub in objects.values() for o in sub}

    def overlap(a,b):
        for (u,v),(x,y) in zip(boxes[a],boxes[b]):
            if u>=y or v<=x:return False
        return bool(triangles(a).overlap(triangles(b)))

    def between(a,others):
        for b in others:
            for one in objects[a]:
                for two in objects[b]:
                    if overlap(one,two):
                        yield one.name,two.name

    for a,b in [('17',['18','13','14','22']),('18',['13','14','22'])]:
        assert not (pairs:=list(between(a,b))),pairs
    cloth=s.objects['Woven indigo']
    supports=[o.name for o in objects['17'] if base(o) in
              {'Wing piping','Rolled wing','Armrest','Arm roll','Arm welting'} and overlap(o,cloth)]
    assert {name.split('.')[0] for name in supports}=={'Arm roll','Arm welting'},supports
    contact=list(between('21',['02','16']))
    # The meridian terminates in both bearings. No other runner or hoop
    # should meet it. The leather-lined crown seats on the crystal and yoke.
    def joined(prefix):
        return [b for a,b in contact if a.startswith(prefix)]
    meridian=joined('Meridian channel')
    assert len(meridian)==2 and all('bearing' in b for b in meridian),contact
    assert 'SG · globe.shell' in joined('Polar socket')
    assert any('yoke.' in b for b in joined('Polar socket'))
    assert all(any(k in b for k in ('bearing','globe.shell','yoke.')) for a,b in contact),contact
    return {'floor':contacts,'shawl':sorted(supports),'polar':sorted(contact)}


def run(name):
    if not re.fullmatch('[a-z][a-z0-9-]{0,40}',name):
        raise ValueError('Pass a local study name')
    root=Path(os.environ.get('STAR_GLASS_CACHE','.work/star-glass')).resolve()/'prints'/name
    data=json.loads((root/'Room.json').read_text(encoding='utf-8'))
    file=root/'Room.blend'
    assert data['stageSHA256']==fingerprint(file)
    s,_,_=stage.reopen(dict(stage=str(file),inputs=data['inputs']))
    assert data['fixed']==evidence.measure(s)
    stats=dict(geometry=data['fixed']['geometrySHA256'],**inspect(s))
    (root/'screens').mkdir(exist_ok=True)
    (root/'screens/supports.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(stats,ensure_ascii=False))


if __name__=='__main__':
    run(sys.argv[1])
