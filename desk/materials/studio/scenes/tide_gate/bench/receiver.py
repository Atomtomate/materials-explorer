"""Calibrate the receiver coordinate recovered from a transparent shadow ray."""
import argparse
import json
import bpy
import cycles_device
from mathutils import Vector
from pathlib import Path
from ..paint import material
from ..joinery import Hull
from ..expose import camera,compositor,digest


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    if (out/'receiver.exr').exists():
        raise FileExistsError(out/'receiver.exr')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    device=cycles_device.configure(s)
    s.cycles.samples=6
    s.cycles.max_bounces=4
    s.cycles.use_adaptive_sampling=s.cycles.use_denoising=False
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=384,216,100
    s.render.threads_mode,s.render.threads='FIXED',3
    camera(s,'inlet')
    s.camera.location=(0,0,3)
    s.camera.rotation_euler=(0,0,0)
    s.camera.data.type='ORTHO'
    s.camera.data.ortho_scale=2.
    source=bpy.data.lights.new('day','SUN')
    source.energy,source.angle=3.141593/.8/.8,.0001
    obj=bpy.data.objects.new('day',source)
    obj.rotation_euler=Vector((-.36,-.48,-.8)).to_track_quat('-Z','Y').to_euler()
    s.collection.objects.link(obj)
    m,g=material('flat')
    f=g.add('BsdfDiffuse')
    f.inputs['Color'].default_value=(.8,.8,.8,1.)
    g.finish(f)
    glass,n=material('position')
    geo,path=n.add('NewGeometry','',0),n.add('LightPath','',0)
    u=n.vec('ADD',geo.outputs['Position'],n.vec('SCALE',geo.outputs['Incoming'],path.outputs['Ray Length']))
    z=n.vec('ADD',u,(1,1,1))
    z=n.vec('MULTIPLY',z,(1.,1.,.5))
    test=n.vec('DOT_PRODUCT',geo.outputs['Incoming'],(-.36,-.48,-.8))
    z=n.mix(n.op('GREATER_THAN',test,.999),(.02,.031,.047),z)
    colour=n.mix(path.outputs['Is Shadow Ray'],(1,1,1),z)
    passer=n.add('BsdfTransparent')
    n.link(colour,passer.inputs['Color'])
    n.finish(n.place(passer))
    h=Hull(s.collection,{'bed':m},'target')
    h.box('bed',(0,0,-.441),(5,5,.02))
    h.finish()
    w=Hull(s.collection,{'top':glass},'window')
    w.mesh('top',[(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[(0,1,2,3)])
    w.finish()
    compositor(s,out,'receiver',(),False)
    s.render.filepath=str(out/'receiver.png')
    bpy.ops.render.render(write_still=True)
    record=dict(probe="one plane",device=device,version=bpy.app.version_string,size=[384,216],samples=6,
                files={p.name:digest(p) for p in (out/'receiver.exr',out/'receiver.png')})
    (out/'receiver.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    run(p.parse_args().dest.resolve())
