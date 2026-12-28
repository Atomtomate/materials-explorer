"""Dry dawn check. Sample sunlight on the drift visible behind the amber buoy.

Use the frozen setup once. Neither proposed sun direction changes the scene.
All tests treat the first surface, including glass, as an obstruction.
"""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from harbour import freeze,assemble,load_wind,HERE,LOCK
from pathcheck import surface,values

PATCHES={'inner':(1332,416,1368,488),'outer':(1440,416,1504,488)}
SUNS=((22.5,8.2),(21.,8.2),(21.,6.8))
PROBES=('eye','firstStrand','stripeInner','stripeOuter','rightCrest',
        'windwardHook','lowHook','shaft','water','firstLampAir')
RADIUS=800.


def column_set(scene,hook,shells,skip,steps):
    """Equal-area camera samples. Clip the integration to the first surface."""
    eye=scene.camera.location.copy()
    rotation=scene.camera.matrix_world.to_quaternion()
    lo=hook.location.y-hook.dimensions.y/2
    hi=hook.location.y+hook.dimensions.y/2
    p,t,xs,ys,stops=[],[],[],[],Counter()
    for left,top,right,bottom in PATCHES.values():
        for y in range(top,bottom,skip):
            for x in range(left,right,skip):
                u,v=x+skip/2,y+skip/2
                d=(rotation@Vector((u-768,432-v,-1536*32/36))).normalized()
                name,_,distance=surface(shells,eye,d)
                stops[name or 'clear']+=1
                a=(lo-eye.y)/d.y
                b=min((hi-eye.y)/d.y,distance)
                step=max(b-a,0.)/steps
                p.append(np.array(eye)+np.array(d)*(a+step*(.5+np.arange(steps)))[:,None])
                t.append(step)
                xs.append(u)
                ys.append(v)
    return dict(p=np.array(p),ds=np.array(t)[:,None],x=np.array(xs),y=np.array(ys),stops=stops)


def candidate_shells(scene,shells,points,dirs):
    """Conservative cull, valid only for this set of positive-octant rays.

    World AABBs of evaluated bodies, padded by 2 cm. For a nonnegative ray
    parameter common to all coordinates, the largest component gives the
    earliest possible approach to each slab and the smallest, the latest exit.
    """
    deps=bpy.context.evaluated_depsgraph_get()
    directions=np.array(dirs)
    low=directions.min(axis=0)
    high=directions.max(axis=0)
    assert np.min(low)>.05
    candidates=[[] for _ in points]
    for item in shells:
        ob=scene.objects[item[0]].evaluated_get(deps)
        corners=np.array([ob.matrix_world@Vector(v) for v in ob.bound_box])
        near=np.maximum(0.,((corners.min(axis=0)-.02-points)/high).max(axis=1))
        far=np.minimum(RADIUS,((corners.max(axis=0)+.02-points)/low).min(axis=1))
        for i in np.flatnonzero(far>=near):
            candidates[i].append(item)
    return candidates


def sunlight(scene,paths,solar,shells,data,fields,step_deg,indices,source_count):
    points=data['p'].reshape(-1,3)[indices]
    dirs=list(solar.disc(paths.axis(*step_deg),.65,source_count))
    bank=candidate_shells(scene,shells,points,dirs)
    fractions={}
    checked=0
    for i,xyz in enumerate(points):
        pos=Vector(xyz)
        for j,d in enumerate(dirs):
            k=paths.trace(bank[i],pos,d,RADIUS)[0] or 'clear'
            if (i*source_count+j)%229==0:
                assert k==(paths.trace(shells,pos,d,RADIUS)[0] or 'clear')
                checked+=1
            if k not in fractions:
                fractions[k]=np.zeros(len(points))
            fractions[k][i]+=1./source_count
    assert np.allclose(sum(fractions.values()),1.)
    result=dict(hits={k:int(round(v.sum()*source_count)) for k,v in fractions.items()},
                samples=len(points),directions=source_count,unculledChecks=checked,
                candidateCount=float(np.mean([len(c) for c in bank])),fields={})
    for label,tau in fields.items():
        out={}
        for band,where in [('inner',data['x']<1440),('outer',data['x']>=1440),
                           ('tail',data['x']>=1464),
                           ('foot',(data['x']>=1464)&(data['y']>=472)),
                           ('crest',(data['x']>=1464)&(data['y']<452))]:
            weights=(tau*where[:,None]).ravel()[indices]
            mass=weights.sum()
            assert mass>0
            bins={k:float(v@weights/mass) for k,v in fractions.items()}
            assert abs(sum(bins.values())-1)<1.e-6
            out[band]=dict(pixels=int(where.sum()),meanTau=float(mass/where.sum()),
                meanOpacity=float((1.-np.exp(-tau[where].sum(axis=1))).mean()),
                clear=bins.get('clear',0.),blockers={k:v for k,v in bins.items() if k!='clear' and v>0})
        result['fields'][label]=out
    print(step_deg,'active',len(points),'candidates',result['candidateCount'],
          'open',[(k,v['outer']['clear'],v['tail']['clear']) for k,v in result['fields'].items()],
          flush=True)
    return result


def check(args):
    host,baseline=freeze(args.root)
    wall=HERE.parent/'wall.py'
    drift=HERE.parent/'drift.py'
    s,record=assemble(host,baseline,'dawn','wind','inlet',True,1827,24,wind=wall)
    from scenes.tide_gate.bench import paths,solar
    prior=json.loads(args.paths.read_text(encoding='utf-8'))
    assert record['natural']['angle']==.65 and prior['samples']==997
    inputs={p.name:host.digest(p) for p in (wall,drift,HERE.parent/'wind.py',HERE/'pathcheck.py',
                                            HERE/'harbour.py',HERE/'lock.json',Path(__file__))}
    result=dict(inputs=inputs,device=record['device'],version=record['version'],camera=record['camera'],
                helpers={k:host.digest(args.root/k) for k in prior['helpers']},
                key=record['natural'],patches=PATCHES,solarDiameter_deg=.65,probes=PROBES,
                tests=[],surveys={})
    assert result['helpers']==prior['helpers']
    shell=list(paths.visible_shells(s,bpy.context.evaluated_depsgraph_get()))
    obj=s.objects['T1 · Windward hook']
    base=obj.active_material
    altered=base.copy()
    load_wind(drift)._redistribute(altered)
    for a,e in SUNS:
        axis=paths.axis(a,e)
        data=dict(degrees=[a,e],chamber=paths.sun(s,shell,a,e),rays=997,points={})
        for name in PROBES:
            pos=Vector(prior['solar'][name]['start'])
            hits=Counter(paths.trace(shell,pos,d)[0] or 'clear' for d in solar.disc(axis,.65,data['rays']))
            if a==22.5:
                assert hits==prior['solar'][name]['tests']['22.5']['counts'],(name,hits)
            data['points'][name]=dict(hits)
        print((a,e),'probes',[(k,v.get('clear',0)) for k,v in data['points'].items()],
              'chamber',data['chamber'],flush=True)
        result['tests'].append(data)
    for tag,skip,n,disc in [('coarse',4,48,13),('fine',2,96,23)]:
        data=column_set(s,obj,shell,skip,n)
        fields={}
        for label,material in [('D',base),('F',altered)]:
            p=data['p']
            field=values(s,material,p.reshape(-1,3)).reshape(p.shape[:2])*data['ds']
            fields[label]=field
        where=np.flatnonzero((fields['D']+fields['F']).ravel()>0.)
        survey=dict(stride=skip,steps=n,bodies=data['stops'],directions=disc,records=[])
        print(tag,p.shape,'active',len(where),flush=True)
        for ae in SUNS:
            item=sunlight(s,paths,solar,shell,data,fields,ae,where,disc)
            survey['records'].append(dict(degrees=ae,**item))
        result['surveys'][tag]=survey
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--paths',type=Path,required=True)
    p.add_argument('--root',type=Path,default=LOCK)
    check(p.parse_args())
