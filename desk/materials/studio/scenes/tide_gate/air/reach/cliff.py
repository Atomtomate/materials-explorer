"""Dry daylight check of the short right-hand drift in the true camera.

Pass archived source files as --trial E=/path/drift.py F=/path/drift.py.
The only Blender scene is a non-rendered copy of the frozen day inlet.
"""
from argparse import ArgumentParser
from collections import Counter
import json
from math import cos,sin,degrees,hypot,sqrt
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from harbour import freeze,assemble,load_wind,HERE,LOCK
from pathcheck import surface,mesh_value,transmission

BOX = (1440,416,1504,488)


def clearance(scene,record,ymin):
    """Conservative separation from the complete nominal spotlight cone.

    All points in the edited support satisfy n.p > offset. Bound n.p over
    the cone up to the nearest Y of the hook, including an exit ball.
    """
    beam=record['parts']['port']['lights']['Beam']
    ob,=[o for o in scene.objects if o.type=='LIGHT' and o.get('tideCircuit')=='Beam']
    assert ob.data.type=='SPOT'
    assert ob.data.energy==0
    axis=ob.matrix_world.to_quaternion()@Vector((0.,0.,-1.))
    assert (axis-Vector(beam['axis'])).length<.00001
    assert (ob.location-Vector(beam['exit'])).length<.00001
    ax=np.array(axis.normalized())
    ax/=np.linalg.norm(ax)
    origin=np.array(ob.location)
    radius=float(ob.data.shadow_soft_size)
    half=.5*float(ob.data.spot_size)
    assert abs(2*degrees(half)-beam['degrees'])<.0001
    c=.45
    n=np.array([1.,c,0.])
    norm=hypot(1.,c)
    offset=22.85+c*49.4
    h=float(n@ax)
    gap=offset-float(n@origin)
    def bound(angle,r):
        rise=h*cos(angle)+sqrt(norm**2-h**2)*sin(angle)
        speed=-ax[1]*cos(angle)-sqrt(1-ax[1]**2)*sin(angle)
        assert rise>0 and speed>0
        travel=(origin[1]+r-ymin)/speed
        residual=gap-r*norm-travel*rise
        return dict(normalSpeedMax=float(rise),towardEyeMin=float(speed),
                    travelBound_m=float(travel),coordinateGap=float(residual),
                    separation_m=float(residual/norm))
    lo,hi=half,half+.1
    assert bound(lo,radius)['coordinateGap']>0 and bound(hi,radius)['coordinateGap']<0
    for _ in range(40):
        mid=.5*(lo+hi)
        if bound(mid,radius)['coordinateGap']>0:
            lo=mid
        else:
            hi=mid
    return dict(exit=origin.tolist(),axis=ax.tolist(),radius_m=radius,
                halfAngle=degrees(half),normal=n.tolist(),offset=offset,
                initialGap=gap,point=bound(half,0.),ball=bound(half,radius),
                limitHalfAngle=degrees(lo))


def section(samples):
    """Mean of the 16 pixel-centre opacities in each 4 by 4 cell."""
    left,top,right,bottom=BOX
    a = np.array([1-samples[x,y]['T'] for y in range(top,bottom) for x in range(left,right)])
    grid=a.reshape(18,4,16,4).mean(axis=(1,3))
    def region(s):
        floor=s[14:].sum(axis=0)
        return dict(lower=float(floor.sum()/s.sum()),upper=float(s[:9].sum()/s.sum()),
                    lowerMean=float(s[14:].mean()),upperMean=float(s[:9].mean()),
                    peak=float(s.max(axis=0).mean()),average=float(s.mean()))
    return dict(whole=region(grid),tail=region(grid[:,6:]),grid=grid.round(8).tolist())


def check(args):
    host,baseline=freeze(args.root)
    wall=HERE.parent/'wall.py'
    s,record=assemble(host,baseline,'day','wind','inlet',False,1827,24,wind=wall)
    from scenes.tide_gate.bench import paths
    eye=s.camera.location.copy()
    rotation=s.camera.matrix_world.to_quaternion()
    shells=list(paths.visible_shells(s,bpy.context.evaluated_depsgraph_get()))
    obj=s.objects['T1 · Windward hook']
    base=obj.active_material
    bounds=[obj.location.y-obj.dimensions.y/2,obj.location.y+obj.dimensions.y/2]
    rays={}
    contacts=Counter()
    first=Counter()
    depths=[]
    left,top,right,bottom=BOX
    for y in range(top,bottom):
        for x in range(left,right):
            d=(rotation@Vector((x+.5-768,432-y-.5,-1536*32/36))).normalized()
            name,face,t=surface(shells,eye,d)
            p=eye+t*d
            depths.append(p.y)
            rays[x,y]=(tuple(eye),tuple(p))
            key=mesh_value(s.objects[name],face) if name else 'clear'
            contacts[key]+=1
            if x<left+4:
                first[key]+=1
    print('Camera',len(rays),contacts,min(depths),'first four columns',first,flush=True)
    inputs={p.name:host.digest(p) for p in (wall,HERE.parent/'wind.py',HERE/'pathcheck.py',
                                            HERE/'harbour.py',HERE/'lock.json',Path(__file__))}
    guard=clearance(s,record,bounds[0])
    print('Gate cone',guard,flush=True)
    result=dict(inputs=inputs,device=record['device'],version=record['version'],spot=guard,
                camera=record['camera'],lamps=record['lights'],box=BOX,depthBounds=bounds,
                minimumSurfaceY=min(depths),hits=contacts,firstColumn=first,fields={})
    assert not any(record['lights'].values())
    modules={'D':wall}
    for spec in args.trial:
        label,source=spec.split('=',1)
        assert label in ('E','F','G') and label not in modules
        modules[label]=Path(source)
    for label,origin in modules.items():
        if label!='D':
            mod=load_wind(origin)
            assert mod.BANK=='Windward hook'
            assert mod.BASE==(23.55,49.4,0.) and mod.CROSS==.45 and mod.GUARDS[1][0]==-.70
            obj.active_material=base.copy()
            mod._redistribute(obj.active_material)
        coarse=transmission(s,[obj],rays,.025)
        fine=transmission(s,[obj],rays,.0125)
        err=max(abs(p['T']-fine[k]['T']) for k,p in coarse.items())
        data=section(fine)
        result['fields'][label]=dict(data,source=host.digest(origin),maxError=err)
        print(label,'whole',data['whole'],'tail',data['tail'],'max delta T',err,flush=True)
        assert err<.005
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--root',type=Path,default=LOCK)
    p.add_argument('--trial',nargs='+',required=True)
    check(p.parse_args())
