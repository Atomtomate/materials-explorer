"""Which part of the window can the shoulder reflect?

Follow the actual evaluated smooth vertex normals. Unwrap the reflected
azimuth on a 120-degree portion of five measured parallels. This is a
directional diagnostic only. It has no material bump, roughness, emitter,
visibility, caustic, bounce-weight or brightness information.
"""
import argparse
import json
from scenes.studies.reading_lamp import render
OUT=render.SCRATCH/'reflector'/'sections'/'rays.json'
import bpy
import numpy as np
from scenes.studies.reading_lamp.examples.fitting import check
from scenes.trial.workshop import EYE
from . import models as study,turn,dome


def unit(a):
    return a/np.linalg.norm(a,axis=-1,keepdims=True)


def profile(mesh,eye,h):
    p=dome.coordinates(mesh).astype(float)
    normals=np.empty_like(p,dtype='f')
    mesh.vertices.foreach_get('normal',normals.ravel())
    row=abs(p[:,2]-h)<.00001
    p=p[row]
    n=unit(normals[row].astype(float))
    front=np.arctan2(eye[1],eye[0])
    theta=(np.arctan2(p[:,1],p[:,0])-front+np.pi)%(2*np.pi)-np.pi
    take=(abs(theta)<np.pi/3)&(((eye-p)*n).sum(1)>0)
    order=np.argsort(theta[take])
    xyz,normal=p[take][order],n[take][order]
    v=unit(xyz-eye)
    out=v-2*normal*np.sum(v*normal,axis=1,keepdims=True)
    az=np.unwrap(np.arctan2(out[:,1],out[:,0]))
    assert len(az)>150
    delta=np.diff(az)
    backwards=delta<0
    reversals=np.count_nonzero(backwards[:-1]!=backwards[1:])
    excursions=np.degrees(np.abs(delta[backwards]).sum())
    # Same reference meridian in every trial. Store start and increment
    # once because all the samples on any given ring are equiangular.
    angles=np.degrees(theta[take][order])
    step=(angles[-1]-angles[0])/(len(angles)-1)
    assert np.max(np.abs(np.diff(angles)-step))<.00005
    azimuth=np.degrees(az-front)
    azimuth-=np.round(azimuth[len(azimuth)//2]/360)*360
    return dict(height=h,samples=len(az),reversals=int(reversals),
                startDeg=round(float(angles[0]),6),stepDeg=round(float(step),6),
                azimuthDeg=np.round(azimuth,4).tolist(),
                backwardsDegrees=round(float(excursions),4),
                backwardsFraction=round(float(backwards.mean()),4),
                turnDegrees=round(float(np.degrees(az[-1]-az[0])),4))


def check_one(trial):
    root=study.experiment(check.setup(),version=trial)
    bpy.context.view_layer.update()
    calc=turn.parts(root)['shade'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    eye=np.array(calc.matrix_world.inverted()@EYE)
    result=[profile(calc.data,eye,h) for h in (7.5,11,15,19,22.5,25.5)]
    for item in result:
        print(trial,item['height'],item['samples'],item['reversals'],min(item['azimuthDeg']),max(item['azimuthDeg']))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jobs',nargs='*',default=['opal','dense','plain','reed'])
    args=parser.parse_args()
    print('Trial  station  samples  reversals  backtrack°  fraction  total°')
    series={test:check_one(test) for test in args.jobs}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(series,separators=(',',':'))+chr(10))
