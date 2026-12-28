"""A flat-mirror diagnostic between the clock above the cliff and the wet oak."""
from collections import Counter
import json
from argparse import ArgumentParser,Namespace
from pathlib import Path
from math import tau,pi,sqrt,sin,cos
import bpy
import numpy as np
from mathutils import Vector
from .. import expose,horology as H
from ..quay import HEAD,A,B,Z
from .occult import visibility


def rayset(n):
    # Equal areas in each triangle of the actual 40-gon.
    for j in range(40):
        a,b=[H.R*(cos(v*tau/40)*H.U+sin(v*tau/40)*Z) for v in (j,j+1)]
        for x in range(n):
            for y in range(n):
                u=(x+.5)/n
                yield H.C+sqrt((y+.5)/n)*((1.-u)*a+u*b)


def trace(s,rec,n):
    cast,_=visibility(s,rec)
    eye=s.camera.matrix_world.translation.copy()
    reverse=eye.copy()
    flat=.80446
    reverse.z=2*flat-eye.z
    q=s.camera.matrix_world.to_3x3().inverted()
    def xy(p):
        a,b,z=q@(p-eye)
        return (.5-a*32/(36*z))*1024,(.5+b*32/(36*z)*16/9)*576
    def line(p,t):
        d=t-p
        return cast(p+d.normalized()*.000065,d.normalized(),d.length-.00012)[0]
    direct,face,reflect=Counter(),Counter(),Counter()
    deck=[]
    images=[]
    missed=[]
    for p in rayset(n):
        visible=line(p,eye)
        direct[visible or 'clear']+=1
        if not visible:images.append(xy(p))
        d=(p-reverse).normalized()
        m=reverse+d*((flat-reverse.z)/d.z)
        obj,pos,normal=cast(eye,(m-eye).normalized(),7.)
        if obj!='T0 · Slippery running boards' or normal.z<.995:
            face[obj or 'empty']+=1
            continue
        face['oak']+=1
        block=line(p,pos)
        reflect[block or 'clear']+=1
        if block:
            missed.append(xy(pos))
            continue
        deck.append([*xy(pos),(pos-HEAD).dot(A),(pos-HEAD).dot(B),pos.z])
    count=40*n*n
    assert sum(direct.values())==sum(face.values())==count
    assert sum(reflect.values())==face['oak']
    def range2(a):
        if not a:return None
        b=np.array(a)
        return dict(n=len(a),lo=b.min(axis=0).tolist(),hi=b.max(axis=0).tolist())
    return dict(n=n,sites=count,originalSky=rec['natural'],camera=rec['camera'],source=rec['source'],
                dial=rec['parts']['dial'],direct=direct,face=face,reflect=reflect,visible=range2(images),
                footprint=range2(deck),paths=deck,missed=range2(missed))


def run(a):
    spec=json.loads(a.source.read_text(encoding='utf-8'))
    options=Namespace(view='inlet',width=1024,seed=1827,samples=1,bounces=5,ev=0.,lamps=['all'],groups=True,
                    without=[],control=[],fit=list(spec['fit'].values()),fittings=spec['fittings'],
                    craft=spec['craft']+['firstwatch'],dawn_key=(21.,8.2))
    s,rec=expose.assemble(options,'night')
    result=trace(s,rec,a.n)
    print(result['direct'],result['visible'])
    print(result['face'],result['reflect'],result['footprint'])
    a.dest.parent.mkdir(exist_ok=True,parents=True)
    with a.dest.open('x',encoding='utf8') as f:json.dump(result,f,indent=2,ensure_ascii=False)


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('dest',type=Path)
    p.add_argument('--n',type=int,default=5)
    run(p.parse_args())
