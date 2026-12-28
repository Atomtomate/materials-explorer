"""Day interlock, actual mesh occlusion and independent close inspection of the fitting."""
from pathlib import Path
import argparse
import sys
import time
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import field as host
import module as lamp
from survey import roles,channel,beam,LENS,EXT,IOR,TINT,unit,dot,vec,transfer,evaluation,luminance


def candidates(scene,start,goal):
    lo=np.minimum(start.min(0),goal.min(0))-.002
    hi=np.maximum(start.max(0),goal.max(0))+.002
    graph=bpy.context.evaluated_depsgraph_get()
    for obj in scene.objects:
        if obj.name in (lamp.LIGHT,'Water · Open tide') or obj.type!='MESH' or obj.hide_render:
            continue
        ev=obj.evaluated_get(graph)
        corners=np.array([tuple(ev.matrix_world@Vector(p)) for p in ev.bound_box])
        if (lo>corners.max(0)).any() or (hi<corners.min(0)).any():
            continue
        # The only candidate meshes with no Surface output are volume boundaries.
        if not any(m and m.node_tree and any(node.type=='OUTPUT_MATERIAL' and
            node.inputs['Surface'].is_linked for node in m.node_tree.nodes) for m in ev.data.materials):
            continue
        yield obj.name,BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],
                  [list(f.vertices) for f in ev.data.polygons],all_triangles=False)


def optical_check(scene):
    records=roles(32)
    pts=records['p']
    lens=[np.array(lamp.point(((i+.5)/6-.5)*LENS[0],0.,((j+.5)/6-.5)*LENS[1]))
               for i in range(6) for j in range(6)]
    start=np.repeat(np.asarray(lens),len(pts),axis=0)
    target=np.tile(pts,(36,1))
    vecs=target-start
    lengths=np.linalg.norm(vecs,axis=1)
    directions=vecs/lengths[:,None]
    assert np.max(start[:,2])<-.060 and np.max(target[:,2])<-.060
    # Open segment to a nominal receiver. A shallow bevel or narrow joint may
    # move a true endpoint. Do not treat this as an energy or material pass.
    names=[]
    hit=np.full(len(target),-1)
    tmax=lengths-.00035
    ray=[(Vector(p+d*.000015),Vector(d)) for p,d in zip(start,directions)]
    for name,tree in candidates(scene,start,target):
        index=len(names)
        names.append(name)
        for i,(p,d) in enumerate(ray):
            _,_,_,t=tree.ray_cast(p,d,float(tmax[i]))
            if t is not None and t<tmax[i]:
                tmax[i]=t
                hit[i]=index
    group=hit.reshape(36,-1)
    share=channel(records,(group<0).mean(0))
    # Compare against an analytical angular distribution with no weeds,
    # separate tallies, protruding tesserae or shade from the fixture body.
    approx=transfer(lamp.ORIGIN,records,6)
    theory=evaluation(records,approx,lamp.AXIS,lamp.BUDGET)
    incoming=np.maximum(0.,dot(directions,np.array(lamp.F)))
    cosine=np.maximum(0.,-dot(directions,np.tile(records['n'],(36,1))))
    diffuse=np.tile(records['albedo'],(36,1))*TINT/np.pi
    measure=lamp.BUDGET*incoming*cosine*np.tile(records['exit'],36)/(lengths**2)
    trans=np.exp(-EXT*(lengths+np.tile(records['eyeLength'],36))[:,None])
    Y=luminance(diffuse*trans)*measure
    Y[hit>=0]=0
    check=channel(records,Y.reshape(36,-1).mean(0))
    hood=lamp.PREFIX+'Brass sector lamp'
    apertureOnly=channel(records,(group!=names.index(hood)).mean(0))
    return dict(order=['tread'+str(k) for k in range(1,5)]+['front'+str(k) for k in range(1,5)],
       rays=len(hit),clear=int((hit<0).sum()),firstHit={name:int((hit==k).sum()) for k,name in enumerate(names)},
       meshClearByRole=share,notStoppedByHousing=apertureOnly,flatEstimated=theory['levels'],
       meshLimitedDirect=check,targetTolerance_m=.00035,
       note='Thirty-six equally weighted origins, nominal sample points, opaque first hit including vegetation. Direct light only.')


def inspection(s,rec,expose,dest):
    # This additional lens shows the front of the hardware. It never replaces
    # the fixed inlet in the dark/lit pair. The source remains off throughout.
    old=s.camera
    data=bpy.data.cameras.new('Survey lens')
    data.lens,data.sensor_fit,data.sensor_width=14.5,'HORIZONTAL',36.
    data.clip_start=.008
    eye=bpy.data.objects.new('Underwater service view',data)
    s.collection.objects.link(eye)
    s.camera=eye
    loc=lamp.O+.545*lamp.F+.263*lamp.U-.111*lamp.Z
    target=lamp.O+.026*lamp.F-.035*lamp.Z
    eye.location=loc
    eye.rotation_euler=(target-loc).to_track_quat('-Z','Y').to_euler()
    clip=[320,176,704,400]
    s.render.border_min_x,s.render.border_max_x=clip[0]/1024,clip[2]/1024
    s.render.border_min_y,s.render.border_max_y=(576-clip[3])/576,(576-clip[1])/576
    s.render.use_crop_to_border=s.render.use_border=True
    assert not any(rec['lights'].values())
    assert rec['lamp']['strength']==0 and not rec['lamp']['lit']
    row=dict(rec,clip=clip,view='Independent day inspection',camera=[list(loc),list(target),data.lens],
             size=[384,224],inletCamera=rec['camera'])
    host.render(s,row,expose,dest,'inspection')
    s.camera=old
    bpy.data.objects.remove(eye,do_unlink=True)
    bpy.data.cameras.remove(data)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest',type=Path,default=host.SCRATCH)
    parser.add_argument('--inspection',action='store_true')
    a=parser.parse_args()
    s,rec,expose=host.assemble('day',samples=36)
    was=host.held(s,expose)
    daily=lamp.build(s)
    assert not daily['lit'] and daily['strength']==daily['budget']==0
    bpy.context.view_layer.update()
    group=bpy.data.collections[lamp.GROUP]
    checks=host.mesh_check(group,s)
    tests=host.switch_check(s,lamp.BUDGET)
    daily=lamp.set_state(s,'field')
    assert all(not o.data.energy for o in s.objects if o.type=='LIGHT' and o.name!=rec['natural']['source'])
    assert daily['strength']==0
    assert host.held(s,expose)==was
    print('Day inactive. Checking paths.',flush=True)
    evidence=optical_check(s)
    print(evidence,flush=True)
    rec.update(geometry=checks,lamp=daily,switches=tests,held=was,paths=evidence,
               addedSources={k:host.digest(host.HERE/k) for k in ('module.py','field.py','survey.py','check_mount.py')})
    host.write(a.dest/'day-check.json',rec)
    if a.inspection:
        inspection(s,rec,expose,a.dest)
    lamp.restore(s)
    bpy.context.view_layer.update()
    assert host.held(s,expose)==was and len(s.objects)==rec['objects']
    print('Day check completed. Original scene restored.',flush=True)


if __name__=='__main__':
    main()
