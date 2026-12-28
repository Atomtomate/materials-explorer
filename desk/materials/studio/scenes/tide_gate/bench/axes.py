"""Crossed-axis check at a tilted air/water interface.

Red records a reflected ray. Blue records a refracted ray. A black void
everywhere else and a single interaction make the fractions measurable.
"""
from argparse import ArgumentParser
import json
from pathlib import Path
from math import tan,atan,radians,degrees
import bpy
import cycles_device
from ..joinery import Hull
from ..paint import material,Nodes
from ..expose import camera,compositor,digest
from ..analyser import crossing,split
from ..water.module import IOR

ANGLES=(0.,36.,degrees(atan(IOR)),68.,77.,83.)
AXES=(None,'neutral','up','right','partial')


def run(dest,samples,roughness):
    tag='axes-'+str(round(1000*roughness))
    if (dest/(tag+'.json')).exists():
        raise FileExistsError(tag)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    device=cycles_device.configure(s)
    s.cycles.samples,s.cycles.seed=samples,1827
    s.cycles.max_bounces,s.cycles.volume_bounces=4,0
    s.cycles.use_adaptive_sampling=s.cycles.use_denoising=False
    s.cycles.sample_clamp_direct=s.cycles.sample_clamp_indirect=0
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=960,96,100
    s.render.threads_mode,s.render.threads='FIXED',3
    camera(s,'inlet')
    s.camera.location=(0,0,9)
    s.camera.rotation_euler=(0,0,0)
    s.camera.data.type='ORTHO'
    s.camera.data.ortho_scale=10.
    world=s.world=bpy.data.worlds.new('Crossing counter')
    w=Nodes(world)
    p=w.add('LightPath','',0)
    rgb=w.add('CombineXYZ')
    w.link(p.outputs['Is Reflection Ray'],rgb.inputs['X'])
    w.link(p.outputs['Is Transmission Ray'],rgb.inputs['Z'])
    background=w.add('Background')
    w.link(w.place(rgb).outputs[0],background.inputs['Color'])
    out=w.add('OutputWorld')
    w.link(w.place(background).outputs[0],out.inputs['Surface'])
    w.place(out)
    mats={}
    h=Hull(s.collection,mats,'Tilted interfaces')
    for axis in AXES:
        eye,g=material(str(axis))
        mats[str(axis)]=eye
        base=g.add('BsdfGlass')
        base.inputs['Color'].default_value=(1,1,1,1)
        base.inputs['Roughness'].default_value=roughness
        base.inputs['IOR'].default_value=IOR
        g.finish(g.place(base))
        if axis:
            crossing(g,base,g.add('NewGeometry','',0),g.add('LightPath','',0),(0.,1.,0.),axis)
    levels=[]
    for j,angle in enumerate(ANGLES):
        # Each slanted face spans a column. The observer sits above the
        # centre looking down. Its up vector is the projected s complement.
        slope=tan(radians(angle))
        for i,k in enumerate(AXES):
            x=-5+(5*j+i+.5)/3.
            h.mesh(str(k),[(x+dx,y,y*slope) for dx,y in
                           ((-.165,-.505),(.165,-.505),(.165,.505),(-.165,.505))],[(0,1,2,3)])
        rs,rp,_=split(angle,IOR,.5)
        avg=.5*(rs+rp)
        levels.append(dict(angle=angle,s=rs,p=rp,expected=[avg,avg,rp,rs,.5*(avg+rp)]))
        assert abs(.5*(split(angle,IOR,.117)[2]+split(angle,IOR,.883)[2])-avg)<1.e-12
    h.finish()
    compositor(s,dest,tag,(),False)
    s.render.filepath=str(dest/(tag+'.png'))
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    rec=dict(tag=tag,axes=AXES,levels=levels,device=device,version=bpy.app.version_string,size=[960,96],
             samples=samples,roughness=roughness,ior=IOR,
             files={p.name:digest(p) for p in (dest/(tag+'.exr'),dest/(tag+'.png'))})
    (dest/(tag+'.json')).write_text(json.dumps(rec,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--samples',type=int,default=128)
    p.add_argument('--roughness',type=float,default=0.)
    a=p.parse_args()
    a.dest.mkdir(parents=True,exist_ok=True)
    assert 0.<=a.roughness<.05
    run(a.dest.resolve(),a.samples,a.roughness)
