"""One sun. An untreated, excluded, replaced and intentionally doubled receiver.
The 3x4 chart measures direct light only. A second panel orientation and
three unequal spectral factors detect mirroring and silent colour management.
"""
from argparse import ArgumentParser
import json
from pathlib import Path
from math import sin,cos,pi,radians
import bpy
import numpy as np
from mathutils import Vector
import cycles_device
from .. import expose, incident
from ..paint import material

ALBEDO=(.7,.43,.27)
COLOUR=(1.,.68,.385)
TRANSFERS=((1.,1.,1.),(.64,.222,.08),(3.,.8,.24))


def run(dest,angle,device=None):
    dest.mkdir(parents=True,exist_ok=True)
    tag='standard-'+str(round(100*angle))
    out=dest/(tag+'.json')
    assert all(not (dest/(tag+e)).exists() for e in ('.json','.png','.exr','.blend'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.world=None
    s.render.engine='CYCLES'
    dev=cycles_device.configure(s,device)
    s.cycles.samples,s.cycles.seed=12,1827
    s.cycles.max_bounces,s.cycles.volume_bounces=4,0
    s.cycles.diffuse_bounces=0
    s.cycles.use_adaptive_sampling=s.cycles.use_denoising=False
    s.cycles.sample_clamp_direct=s.cycles.sample_clamp_indirect=0
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=384,288,100
    s.render.threads_mode,s.render.threads='FIXED',3
    s.view_layers[0].lightgroups.add(name='Natural')
    s.view_layers[0].lightgroups.add(name='Pilot')
    expose.camera(s,'inlet')
    s.camera.location=(0,0,3)
    s.camera.rotation_euler=(0,0,0)
    s.camera.data.type='ORTHO'
    s.camera.data.ortho_scale=4.
    source=bpy.data.lights.new('day','SUN')
    a=radians(angle)
    source.energy,source.angle,source.color=pi/sin(a),.00001,COLOUR
    obj=bpy.data.objects.new('day',source)
    obj.rotation_euler=Vector((0.,-cos(a),-sin(a))).to_track_quat('-Z','Y').to_euler()
    s.collection.objects.link(obj)
    obj.lightgroup='Natural'
    m,g=material('Ideal diffuse')
    f=g.add('BsdfDiffuse')
    f.inputs['Color'].default_value=(*ALBEDO,1.)
    f.inputs['Roughness'].default_value=0.
    g.finish(f)
    grid=np.repeat(np.asarray(TRANSFERS[::-1],'f'),32,axis=0)
    block=np.repeat(grid[:,None,:],128,axis=1)
    # Restrict the third row's high gain to its positive-X half.
    block[:32,:64,:]=(.45,1.3,.7)
    tex=incident.encode(block,'Spectrum check')
    key=dict(energy=source.energy,colour=COLOUR,elevation=angle)
    measured=incident.bind(m,tex,(-2.,-1.5,4.,3.),incident.horizontal(key))
    expected=[]
    omit=[]
    for i,name in enumerate(('Native','Blocked','Replacement','Both')):
        x=i-1.5
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([(x+.484*u,v*1.487,0.) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],[],[(0,1,2,3)])
        mesh.materials.append(m if i<2 else measured)
        mesh.update()
        body=bpy.data.objects.new(name,mesh)
        s.collection.objects.link(body)
        body.lightgroup='Natural'
        if i in (1,2):
            omit.append(body)
        predicted=[]
        for factor in TRANSFERS:
            predicted.append([c*rho*((1. if i in (0,3) else 0.)+(k if i>=2 else 0.))
                              for c,rho,k in zip(COLOUR,ALBEDO,factor)])
        expected.append(dict(name=name,rgb=predicted))
    incident.exclusion(obj,omit)
    bpy.context.view_layer.update()
    assert len([o for o in s.objects if o.type=='LIGHT'])==1
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/(tag+'.blend')),compress=True)
    expose.compositor(s,dest,tag,('Natural','Pilot'),False)
    s.render.filepath=str(dest/(tag+'.png'))
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    paths=[dest/(tag+ext) for ext in ('.exr','.png','.blend','-Natural.exr','-Pilot.exr')]
    proof=dict(tag=tag,degrees=angle,device=dev,version=bpy.app.version_string,size=[384,288],
               seed=s.cycles.seed,samples=s.cycles.samples,expected=expected,
               files={p.name:expose.digest(p) for p in paths})
    out.write_text(json.dumps(proof,indent=2)+'\n',encoding='utf8')
    return dev


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--angles',type=float,nargs='+',default=[8.2,37.])
    p.add_argument('--cpu',action='store_true',help='Use only for an independent backend check')
    a=p.parse_args()
    pinned='CPU' if a.cpu else None
    for degree in a.angles:
        assert 4.<=degree<=90.
        pinned=run(a.dest.resolve(),degree,pinned)['backend']
