"""Run via cycles_device. Fast geometry checks plus the frozen-crop meter audit."""
import hashlib
import json
from pathlib import Path
import sys
import bpy
import cycles_device
from . import module as base, shoal

ROOT = Path(__file__).parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(mode):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    cycles_device.configure(s)
    s['tideMood']='day'
    if mode=='both':
        info = shoal.build(s)
    else:
        info = base.build(s)
        info.update(shoal.apply(s,mode))
    assert not bpy.data.lights and not info['lights']
    assert info['treads_m']==[.14,.35,.61,.93]
    assert info['spring'] and info['plumeVia_m']==(-3.9,19.,0.)
    assert info['changedLayout']==(mode!='finish')
    assert info['changedFinish']==(mode!='layout')
    assert base.STAIRS[-1] == (6.10,.93) and base.SKEW==.34
    assert info['stairs'][-1][0]+4.1*info['skew']<=7.5
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    name = lambda key: s.objects[base.PREFIX+key]
    slabs=name("Limestone").evaluated_get(deps)
    for (q,d) in info['stairs']:
        for x in (1.3,2.4,3.8,4.7):
            y=q+info['skew']*(x-.9)-.48
            h,pt,_,_=slabs.ray_cast((x,y,.18),(0,0,-1))
            assert h and abs(pt.z+d)<.001, (x,y,pt.z,d)
    assert abs(slabs.ray_cast((2.12,3.98,.5),(0,0,-1))[1].z+.35)<1e-5
    for o in s.objects:
        assert not o.data.validate()
        if o.name.endswith(("Cobalt rim","Star rule","Dark edge","Shingle","Kelp","Long eelgrass")):
            for v in o.data.vertices:
                x,y,z = v.co
                assert z<-.056, (o.name,v.co[:])
                if z>-.36:
                    assert (x-2.12)**2+(y-3.98)**2>.17**2,(o.name,v.co[:])
    assert len([o for o in s.objects if o.name.startswith(base.PREFIX+'Spring ')])==6
    print("Verified",mode,len(s.objects),"objects, nominal stone heights, rod footprint and free surface")


def archive():
    folder=ROOT/'assembly'
    data=json.loads((folder/'meter.json').read_text(encoding="utf-8"))
    for tag in ('day-base','day-clear','day-finish','day-layout','day-both',
                'dawn-base','dawn-both','shelf-base','shelf-both'):
        row=data[tag]
        assert row['water']==digest(ROOT/'module.py')
        assert row['image']==digest(folder/(tag+'.webp'))
        assert row['runner']==digest(ROOT/'legacy'/'assembly.py')
        if row['variantSource']:
            assert row['variantSource']==digest(ROOT/'shoal.py')
        assert row['seed']==1827 and len(row['bands'])==4
        if row['mood']=='day':
            assert not any(row['lights'].values())
    print("Verified",len(data),"historic crop hashes, including four superseded fixtures")


if __name__=='__main__':
    for m in ('finish','layout','both'):
        inspect(m)
    if '--archive' in sys.argv:
        archive()
