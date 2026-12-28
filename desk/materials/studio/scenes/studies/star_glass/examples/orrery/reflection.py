"""Where can the fixed room panels reflect in the smooth part of the crystal?

Only the ideal outer and internal front-wall reflection are traced. Panel
rays may be blocked or dimmed by the frame or overlap other light sources.
This does not change the lighting, write files or estimate radiant flux.
"""
import argparse
import json
from pathlib import Path
import subprocess
import numpy as np
from . import measure,rays,returns,speculum as optic


def get_panels(time='06:15'):
    source="""const E=require('./scenes/edition/runner.cjs'), M=require('./scenes/model.js');
    const job=E.planFor(M.create(process.argv[1]),{threads:2}); console.log(JSON.stringify(job.rig.panels));"""
    return json.loads(subprocess.check_output(['node','-e',source,time],cwd=measure.HERE.parents[4]))


def panel(p,d,g):
    pos=np.array(g['at'])
    n=optic.unit(pos-np.array(g['target']))
    x=optic.unit(np.cross(rays.Y if abs(n[1])<.99999 else [0.,0.,1.],n))
    y=np.cross(n,x)
    e=p+rays.O-pos
    facing=d@n
    travel=-(e@n)/facing
    hit=e+travel[...,None]*d
    return (facing>0)&(travel>0)&(np.abs(hit@x)<g['size'][0]*.5)&(np.abs(hit@y)<g['size'][1]*.5)


def reflect_curve(x,y):
    px=((x+.5)/6+288)*1672./1664.-836
    py=300.-((y+.5)/6+147)*1672./1664.
    d=optic.unit(np.stack([px,py,np.full_like(px,-1750)],axis=-1))
    first,glass=returns.toward(rays.EYE-rays.O,d,107.,1./rays.INDEX)
    n=first/107.
    reflected=d-2.*n*np.sum(n*d,axis=-1)[...,None]
    inside,_=returns.toward(first,glass,102.,rays.INDEX)
    m=inside/102.
    bounced=glass-2.*m*np.sum(m*glass,axis=-1)[...,None]
    k=-(inside*bounced).sum(-1)
    out=inside+bounced*(k+np.sqrt(107.**2-102.**2+k*k))[...,None]
    normal=out/107.
    tang=rays.INDEX*(bounced-normal*(normal*bounced).sum(-1)[...,None])
    final=tang+normal*np.sqrt(1.-(tang*tang).sum(-1))[...,None]
    return (first,reflected),(out,final)


def main(time):
    yy,xx=np.mgrid[0:1200:4,0:1356:4]
    probe=(xx-656)**2+(yy-600)**2<526**2
    x,y=xx[probe],yy[probe]
    lamps=get_panels(time)
    for origin,direction in reflect_curve(x,y):
        print('Shell')
        for g in lamps:
            hit=panel(origin,direction,g)
            if not hit.any():
                continue
            bounds=(x[hit].min(),y[hit].min(),x[hit].max(),y[hit].max())
            print(g['name'],hit.sum(),*bounds)


def edge(im,rec):
    assert rec['view']=='pair' and rec['angle']==0 and rec['rect']==[288,147,226,205]
    assert rec['factor']==6
    x=np.arange(503,724)
    xx,yy=np.meshgrid(x,np.arange(300,600))
    vault=next(g for g in get_panels('06:15' if rec['frame']=='0615-off' else '00:00') if g['name']=='Vault')
    edges=[]
    for p,d in reflect_curve(xx,yy):
        hit=panel(p,d,vault)
        assert np.all(hit.any(axis=0))
        edges.append(np.where(hit,yy,-1).max(axis=0))
    y=np.rint(np.mean(edges,axis=0)).astype(int)
    photo=np.asarray(im,dtype=float)@measure.LUMA
    lines=[(r,round(float(np.median(photo[y+r,x])),2)) for r in range(-32,33,4)]
    return dict(edges=[[int(a.min()),int(a.max())] for a in edges],medians=lines)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths',nargs='*',type=Path)
    args=parser.parse_args()
    main('06:15')
    for path in args.paths:
        im,q=measure.registered(path)
        print(path.name,edge(im,q))
