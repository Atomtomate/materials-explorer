"""Direct paths inside the globe for Kite's three emission patterns. No renders."""
import argparse
import json
from pathlib import Path
import bpy
import cycles_device

from .. import module
from ..edge import run as field
from ..size import fit, routes
from ..globe import rig, trace
from . import option, facets, run


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest',type=Path,default=field.BASE/'signal'/'lantern-9')
    args=parser.parse_args()
    audit=args.dest/'audit.json'
    data=json.loads(audit.read_text(encoding='utf-8'))
    file=args.dest/'direct.json'
    if file.exists():
        raise FileExistsError(file)
    sources=[Path(p).resolve() for p in (routes.__file__,option.__file__,facets.__file__,fit.__file__,trace.__file__,__file__)]
    source={p.relative_to(Path(module.__file__).resolve().parent).as_posix():rig.digest(p) for p in sources}
    record=dict(worker=source,audit=rig.digest(audit),device=data['device'],patterns={})
    for pattern in ('plain','pin','soft','facets'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s=bpy.context.scene
        assert cycles_device.configure(s,record['device']['backend'])==record['device']
        s['tideMood'],s['tideStar']='night',True
        if pattern=='facets':
            info=facets.build(s,bevel=data['bevel'])
        else:
            info=option.build(s,bevel=data['bevel'],pattern=pattern)
        bpy.context.view_layer.update()
        ob=s.objects[trace.ROSE]
        if pattern=='facets':
            record['alternative']=dict(energy=run.power(ob,data['ref']['budget'],True),settings=info,guards=[])
        else:
            assert fit.budget(ob)==data['energy'][pattern]
        assert run.passive(ob)==data['shape']['passive']
        assert fit.hardware(s)==data['shape']['hardware']
        assert len(s.objects)==5 and not bpy.data.lights
        result=record['patterns'][pattern]={}
        for site,q in trace.POINTS.items():
            samples={}
            for n in (40,80):
                shot=routes.direct(s,n,q)
                parts=shot['byMaterial']
                accents=sum(row['direct'] for name,row in parts.items()
                            if name.split(' ')[-1] in option.ACCENTS)
                shot['accents']=accents
                shot['front']=shot['total']['direct']-shot['rear']
                samples[n]=shot
                print(pattern,site,n*n,'rear',shot['rear'],'front',shot['front'],'accents',accents)
            result[site]=dict(target=q,passes=samples)
    for mood,switch,state in (('day',True,'field'),('night',False,'field'),('dawn',True,'control')):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s=bpy.context.scene
        assert cycles_device.configure(s,record['device']['backend'])==record['device']
        s['tideMood'],s['tideStar']=mood,switch
        info=facets.build(s,state,bevel=data['bevel'])
        bpy.context.view_layer.update()
        ob=s.objects[trace.ROSE]
        assert not info['active'] and len(s.objects)==5 and not bpy.data.lights
        assert run.passive(ob)==data['shape']['passive'] and fit.hardware(s)==data['shape']['hardware']
        gains=[v['radiance'] for v in fit.budget(ob)['faces'].values()]
        assert all(g==0 for g in gains)
        record['alternative']['guards'].append(dict(mood=mood,switch=switch,state=state,gains=gains))
    file.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
