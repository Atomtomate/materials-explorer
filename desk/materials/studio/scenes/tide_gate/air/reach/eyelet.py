"""Classify the small raw cap window by actual foreground coverage.

This auxiliary witness is only a geometry survey. It reuses the daylight
camera and the real near buoy, with no T1 and no rendering.
"""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import bpy
from mathutils import Vector
from harbour import freeze,assemble,HERE,LOCK
from pathcheck import surface,mesh_value


def check(args):
    host,baseline=freeze(args.root)
    s,record=assemble(host,baseline,'day','open','inlet',False,1827,24)
    assert not any(record['lights'].values())
    from scenes.tide_gate.bench import paths
    eye=s.camera.location.copy()
    rotation=s.camera.matrix_world.to_quaternion()
    shells=list(paths.visible_shells(s,bpy.context.evaluated_depsgraph_get()))
    obj='T0 · Mooring lights'
    near=[q for q in shells if q[0]==obj]
    assert len(near)==1
    rect=(1400,432,1413,448)
    left,top,right,bottom=rect
    pixels=[]
    names=Counter()
    for y in range(top,bottom):
        for x in range(left,right):
            def ray(dx,dy):
                return (rotation@Vector((x+dx-768,432-y-dy,-1536*32/36))).normalized()
            direction=ray(.5,.5)
            name,face,t=surface(shells,eye,direction)
            end=eye+t*direction
            material=mesh_value(s.objects[name],face) if name else 'clear'
            names[material]+=1
            if name==obj:
                assert end.y<13
            else:
                assert end.y>44.57
            seen=0
            for i in range(4):
                for j in range(4):
                    who,_,distance=surface(near,eye,ray((i+.5)/4,(j+.5)/4),25.)
                    seen+=int(who==obj)
            pixels.append(dict(x=x,y=y,front=name==obj,material=material,
                               samples=seen,depth=round(end.y,6)))
    summary=Counter('metal' if p['front'] and p['samples']==16 else
                    'background' if not p['front'] and p['samples']==0 else
                    'mixed' for p in pixels)
    print(summary,names)
    inputs={p.name:host.digest(p) for p in (Path(__file__),HERE/'lock.json',
                                             HERE/'pathcheck.py',HERE/'harbour.py')}
    result=dict(camera=record['camera'],device=record['device'],version=record['version'],
                inputs=inputs,rect=rect,centreMaterials=names,count=summary,pixels=pixels)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--root',type=Path,default=LOCK)
    check(p.parse_args())
