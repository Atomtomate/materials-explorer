"""Check the material beneath every 6x reading. Do not rely on apparent
shape or a shape inferred from a dark or overexposed colour.
"""
import argparse
from collections import Counter
import json
import bpy
import numpy as np
from mathutils import Vector
from scenes.studies.reading_lamp.examples.fitting import check
from scenes.studies.reading_lamp import render
from scenes.trial.workshop import EYE,FOCAL,HORIZON,WIDTH
from . import turning as study, meter

DEST=render.SCRATCH/'reflector'/'spots'


def rectangles():
    items=meter.patches(dict(rect=[1336,266,268,190],factor=6))
    # Use the same native cells as the independent room reader. Include
    # a second, wider body patch so we can detect slips at a lip.
    for i,(x,y) in enumerate([(544,y) for y in (859,873,887,901,915,929)]):
        items['row'+str(i+1)]=[x-12,y-4,24,8]
    # Move the first row three pixels farther inside the opal. The earlier
    # row remains in the output so the two marginal pixels stay auditable.
    items['row1in']=[532,858,24,8]
    for i,y in enumerate((822,850,878)):
        items['liner330-'+str(i+1)]=[330,y,20,10]
    for i,x in enumerate((487,517,547,577,607)):
        items['col'+str(i+1)]=[x-8,880,16,10]
    items['body']=[496,870,102,36]
    return items


def bearings(scene,graph,rect):
    x,y,w,h=rect
    f=FOCAL*1664*6/WIDTH
    cx=(1664/2-1336)*6
    cy=(HORIZON*1664/WIDTH-266)*6
    sides=Counter()
    for i in range(y,y+h):
        for j in range(x,x+w):
            ray=Vector(((j+.5-cx)/f,(cy-i-.5)/f,-1))
            ok,hit,normal,face,obj,_=scene.ray_cast(graph,EYE+ray*900,ray)
            if ok:
                key=obj.get('partId',obj.name)
                sides[key]+=1
            else:
                sides['air']+=1
    return dict(sides)


def body(scene,graph):
    axis=Vector((.28,.95,-.14)).normalized()
    shoulder=Vector((440,230,-70))
    view=EYE-shoulder
    front=(view-axis*view.dot(axis)).normalized()
    across=axis.cross(front)
    sides=Counter()
    for z,r in ((7.5,46.6),(11,45.21),(15,43.98),(19,42.38),(22.5,40.44),(25.5,38.04)):
        for t in ((np.arange(600)+.5)/600*120-60)*np.pi/180:
            for k in (-2,0,2):
                aim=shoulder+axis*(z+k*.003*r)+r*(front*np.cos(t)+across*np.sin(t))
                ray=(aim-EYE).normalized()
                ok,point,normal,face,obj,_=scene.ray_cast(graph,EYE+ray*900,ray)
                ident=obj.get('partId') if ok else 'none'
                if ident=='shade':
                    ident+='.'+str(obj.data.polygons[face].material_index)
                sides[ident]+=1
    return dict(sides)


def check_one(version,facing=True):
    study.experiment(check.setup(),version=version)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    scene=bpy.context.scene
    result={}
    print(version,flush=True)
    for k,rect in rectangles().items():
        result[k]=dict(xywh=rect,hits=bearings(scene,deps,rect))
        print(k,result[k]['hits'],flush=True)
    if facing:
        result['brass']=dict(hits=body(scene,deps))
        print('brass',result['brass']['hits'],flush=True)
    DEST.mkdir(parents=True,exist_ok=True)
    (DEST/(version+'.json')).write_text(json.dumps(result,indent=2)+chr(10))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--glass',action='store_true',help='Only the optical cells')
    parser.add_argument('trials',nargs='+',choices=study.TRIALS)
    args=parser.parse_args()
    for name in args.trials:
        check_one(name,not args.glass)
