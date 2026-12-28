"""One service view from under water. The paired dock camera remains separate."""
from math import cos,sin,radians
import argparse
from pathlib import Path
import bpy
import field as host
import check_mount as rig
import visor
from visor import body
import stone


def run(dest):
    s,record,expose=host.assemble('day',samples=36)
    held=host.held(s,expose)
    def counts():
        return (len(s.objects),len(bpy.data.meshes),len(bpy.data.collections),len(bpy.data.materials))
    baseline=counts()
    status=visor.build(s)
    bpy.context.view_layer.update()
    assert not status['lit'] and status['strength']==status['budget']==0
    geometry=host.mesh_check(bpy.data.collections[body.GROUP],s)
    switches=host.switch_check(s,body.BUDGET)
    status=visor.set_state(s,'field')
    assert not any(record['lights'].values())
    assert all(not o.data.energy for o in s.objects if o.type=='LIGHT' and o.name!=record['natural']['source'])
    assert not status['lit'] and status['strength']==status['budget']==0
    assert host.held(s,expose)==held
    paths=rig.optical_check(s)
    for k in ('flatEstimated','meshLimitedDirect'):
        del paths[k]
    night=host.read(dest/'night-lit.json')
    assert {k:(v.tolist() if hasattr(v,'tolist') else v) for k,v in paths.items()}==night['paths']
    assert geometry['fingerprints']==night['geometry']['fingerprints']
    exposed=stone.audit(s)
    print('Exposed targets',exposed['accepted'],exposed['broad']['clearShare'],exposed['grille']['clearShare'],flush=True)
    files=('module.py','visor.py','field.py','service.py','check_mount.py','survey.py','stone.py')
    record.update(geometry=geometry,switches=switches,held=held,lamp=status,paths=paths,
                  exposed=exposed,addedSources={k:host.digest(host.HERE/k) for k in files})
    print('Day inactive. Hardware matches night.',flush=True)
    old=s.camera
    data=bpy.data.cameras.new('Service lens')
    data.lens,data.sensor_fit,data.sensor_width=23.,'HORIZONTAL',36.
    data.clip_start=.008
    lens=bpy.data.objects.new('In-water service camera',data)
    s.collection.objects.link(lens)
    s.camera=lens
    theta=radians(56.)
    origin=body.O+.60*(sin(theta)*body.U+cos(theta)*body.F)+.014*body.Z
    target=body.O+.027*body.F-.048*body.Z
    assert origin.z<-.080
    lens.location=origin
    lens.rotation_euler=(target-origin).to_track_quat('-Z','Y').to_euler()
    clip=[320,176,704,400]
    s.render.border_min_x,s.render.border_max_x=clip[0]/1024,clip[2]/1024
    s.render.border_min_y,s.render.border_max_y=(576-clip[3])/576,(576-clip[1])/576
    s.render.use_crop_to_border=s.render.use_border=True
    inspection=dict(record,clip=clip,view='Independent three-quarter day inspection',
        camera=[list(origin),list(target),data.lens],size=[384,224],inletCamera=record['camera'])
    host.render(s,inspection,expose,dest,'inspection')
    s.camera=old
    bpy.data.objects.remove(lens,do_unlink=True)
    bpy.data.cameras.remove(data)
    visor.restore(s)
    bpy.context.view_layer.update()
    assert counts()==baseline and host.held(s,expose)==held
    record.update(restored=baseline)
    host.write(dest/'day-check.json',record)
    print('Day host restored',baseline,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest',type=Path,default=host.SCRATCH/'visor')
    run(parser.parse_args().dest)
