"""An isolated underside study of the physical prop, under the same day sky.
The frozen harbour camera and scene are never opened in this script.
"""
import argparse
from pathlib import Path
import math
import sys
import time

import bpy
import cycles_device
from mathutils import Vector
import numpy as np
from harbour import SCRATCH,MODEL,HERE,read,dump,digest
import aerostat
from paths import project
from screen import hull,interval,safe,test_solar


def validate(col):
    body=hull(150.,48.,.405)
    assert np.allclose(body['centre'],aerostat.CENTRE)
    assert np.allclose(body['radii'],aerostat.RADII)
    solar=test_solar(body)
    assert safe(body)
    lo,hi=interval(body)
    # Every triangle lies in the same open half-space above the inlet frustum.
    pts=[]
    nfaces=0
    materials=set()
    for o in col.objects:
        assert o.type=='MESH' and not o.hide_render
        assert all(getattr(o,'visible_'+key) for key in ('camera','glossy','transmission','shadow','diffuse','volume_scatter'))
        assert not o.data.validate()
        assert all(f.area>1.e-9 for f in o.data.polygons)
        nfaces+=len(o.data.polygons)
        pts.extend([tuple(o.matrix_world@v.co) for v in o.data.vertices])
        materials.update(o.data.materials)
    for m in materials:
        shader=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        assert len(m.node_tree.nodes)==2
        for key,value in (('Emission Strength',0.),('Alpha',1.),('Transmission Weight',0.)):
            assert shader.inputs[key].default_value==value and not shader.inputs[key].is_linked
    pts=np.asarray(pts)
    assert (pts>lo).all() and (pts<hi).all(),(pts.min(0),pts.max(0),lo,hi)
    u,v=project(pts)
    assert v.max()<-6.,v.max()
    return dict(vertices=len(pts),faces=nfaces,objects=len(col.objects),materials=len(materials),
                centre=aerostat.CENTRE,lo=pts.min(0),hi=pts.max(0),sun=solar,
                aperture=[[float(u.min()),float(u.max())],[float(v.min()),float(v.max())]],
                skyMargin_px=-v.max(),source=digest(HERE/'aerostat.py'))


def exercise(scene):
    snap=lambda:tuple(len(t) for t in (scene.objects,bpy.data.materials,bpy.data.meshes,bpy.data.collections))
    old=snap()
    token=aerostat.apply(scene)
    bpy.context.view_layer.update()
    record=validate(token)
    aerostat.restore(token)
    bpy.context.view_layer.update()
    assert snap()==old
    return record


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest',type=Path,default=SCRATCH)
    parser.add_argument('--check',action='store_true')
    a=parser.parse_args()
    a.dest.mkdir(exist_ok=True,parents=True)
    sys.path.insert(0,str(MODEL/'code'))
    from scenes.tide_gate import expose,vault
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    device=cycles_device.configure(scene)
    scene['tideMood']='day'
    natural=vault.build(scene,high=True,slivers=True,azure=True)
    stamp=exercise(scene)
    print("Physical proof",stamp['objects'],stamp['vertices'],stamp['faces'],stamp['skyMargin_px'],flush=True)
    if a.check:
        return
    token=aerostat.apply(scene)
    bpy.context.view_layer.update()
    assert validate(token)['faces']==stamp['faces']
    sky=read(MODEL/'day.json')
    assert device==sky['device'] and natural['energy']==sky['natural']['energy']
    assert np.allclose(natural['direction'],sky['natural']['direction'])
    assert len(bpy.data.lights)==1
    r,c=scene.render,scene.cycles
    r.resolution_x,r.resolution_y,r.resolution_percentage=720,320,100
    r.threads_mode,r.threads,r.compositor_device='FIXED',4,'CPU'
    r.image_settings.file_format,r.image_settings.color_mode,r.image_settings.color_depth='PNG','RGB','16'
    c.seed,c.samples,c.use_adaptive_sampling,c.use_denoising=1827,16,False,False
    c.denoiser,c.denoising_use_gpu='OPENIMAGEDENOISE',False
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look,scene.view_settings.exposure='AgX - Medium High Contrast',0.
    cam=bpy.data.cameras.new("Survey view")
    cam.lens,cam.sensor_width,cam.sensor_fit=40.,36.,'HORIZONTAL'
    eye=bpy.data.objects.new(cam.name,cam)
    scene.collection.objects.link(eye)
    origin=Vector(aerostat.CENTRE)
    eye.location=origin+Vector((-19.,-56.,-21.))
    target=origin+Vector((-.9,0.,-.7))
    eye.rotation_euler=(target-eye.location).to_track_quat('-Z','Y').to_euler()
    scene.camera=eye
    expose.compositor(scene,a.dest,"inspection",(),False)
    png=a.dest/'inspection.png'
    assert not png.exists()
    r.filepath=str(png)
    start=time.monotonic()
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    from paths import dump as write
    write(a.dest/'inspection.json',dict(prop=stamp,device=device,version=bpy.app.version_string,natural=natural,
         camera=[list(eye.location),list(target),40],size=[720,320],samples=c.samples,seed=c.seed,
         secondsWithQueue=time.monotonic()-start,files={f.name:digest(f) for f in (png,png.with_suffix('.exr'))}))
    print("Saved inspection",flush=True)


if __name__=="__main__":
    main()
