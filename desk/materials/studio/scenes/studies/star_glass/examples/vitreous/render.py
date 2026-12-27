"""Render the real assembly against the unmodified observatory at 06:15.

Run from Studio. Every render and measurement stays in the study scratch area.
A multi-view command constructs one instrument and resets the camera between views.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import time

import bpy
from mathutils import Matrix
from PIL import Image

import cycles_device
from scenes.studies.star_glass import study as transit
from scenes.studies.star_glass.render import register_crop
from scenes.trial import workshop, build as room, lighting
from . import study

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[4] / '.work/study-star_glass/vitreous/live'
SAMPLES = {'patch':32, 'rule':32, 'dial':64, 'joint':32, 'room':28, 'whole':40, 'rake':64, 'glance':64, 'intact':64, 'section':64, 'macro':64}


def prepare(trial, at, lamp):
    js = ("const M=require('./scenes/model'); "
          "console.log(JSON.stringify(M.resolve(M.create(process.argv[1],process.argv[2]))))")
    job = json.loads(subprocess.check_output(['node','-e',js,at,lamp]))
    job.update(width=1664, samples=32, proof=False)
    scene, materials = room.prepare(job)
    # This entire scene is disposable. Leave the stock lower machine intact.
    old = bpy.data.collections['02 · Star glass']
    bpy.data.batch_remove(ids=[*old.objects,old])
    with workshop.section('02 · Star glass'):
        if trial == study.SELECTED:
            root = study.build(materials)
        else:
            root = study.apply(transit.build(materials),trial)
    lighting.build(materials,job)
    bpy.context.view_layer.update()
    choice = cycles_device.configure(scene)
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 2
    scene.render.use_persistent_data = False
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    evaluated = bpy.context.evaluated_depsgraph_get()
    parts = {}
    for obj in root.children_recursive:
        if obj.get('partId') != 'equator':
            continue
        model = obj.evaluated_get(evaluated)
        body = model.to_mesh()
        parts[obj['pieceId']] = len(body.loop_triangles)
        model.to_mesh_clear()
    return scene, root, job, choice, parts


def view_camera(scene, root, view):
    """These gates contain the same room and daylight. Only the section removes stock."""
    if view in ('patch','dial','joint'):
        register_crop(scene, view=='patch', view=='joint')
        return 32
    if view == 'rule':
        # The same projection and sampling around the right hand fastener.
        register_crop(scene)
        u,v=scene.render.resolution_x,scene.render.resolution_y
        a,b=896+64,640+64
        d=scene.camera.data
        d.shift_x=(d.shift_x*u+654+(a-u)/2)/a
        d.shift_y=(d.shift_y*u-392+(v-b)/2)/a
        d.sensor_width*=a/u
        scene.render.resolution_x,scene.render.resolution_y=a,b
        return 32
    if view == 'whole':
        # Extend the top of the original gate by 18 room pixels for headroom.
        w,h=1664,936
        x,y,a,b=34,-18,640,600
        zoom=2
        u,v=a*zoom+64,b*zoom+64
        d=scene.camera.data
        d.shift_x=(x+a/2-w/2)*zoom/u
        d.shift_y=(h/2-y-b/2+d.shift_y*w)*zoom/u
        d.sensor_width*=u/(w*zoom)
        scene.render.resolution_x,scene.render.resolution_y=u,v
        return 32
    if view == 'room':
        return 0
    axis, zero, c = transit.AXIS, transit.ZERO, transit.CENTER
    normal = Matrix.Rotation(.244346,3,axis) @ zero
    tangent = axis.cross(normal)
    span, distance = 25,185
    target = c + 166*normal + .2*axis + 4.45*tangent
    eye = (normal + .28*axis + .72*tangent).normalized()
    if view == 'section':
        from .section import show
        show(root)
    if view in ('rake','glance'):
        # Look up to catch an existing warm, narrow reflection in the polish.
        span,distance=21,175
        target=c+normal*166+axis*1.52+tangent*1.5
        eye=(normal-.637*axis-.761*tangent).normalized()
        if view=='glance':
            eye=(normal-.252*axis-.654*tangent).normalized()
    if view == 'macro':
        span, distance = 11.8,130
        target = c + normal*166 + axis*1.72
        eye = (normal + .40*axis + .63*tangent).normalized()
    camera = scene.camera
    camera.data.shift_y = 0
    camera.data.lens = 36*distance/span
    camera.location = target + eye*distance
    right = axis.cross(eye).normalized()
    camera.rotation_euler = Matrix((right,eye.cross(right),eye)).transposed().to_euler()
    scene.render.resolution_x,scene.render.resolution_y = 1188,792
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trial', choices=tuple(study.TRIALS)+('selected',))
    parser.add_argument('views', nargs='+', choices=tuple(SAMPLES))
    parser.add_argument('--time', default='06:15')
    parser.add_argument('--lamp', default='off', choices=('on','off'))
    parser.add_argument('--samples', type=int)
    args = parser.parse_args()
    if len(set(args.views)) != len(args.views) or 'section' in args.views[:-1]:
        parser.error('Choose distinct views and put the destructive section last.')
    if args.samples is not None and args.samples < 1:
        parser.error('At least one sample is required.')
    trial = study.SELECTED if args.trial=='selected' else args.trial
    if trial=='coat' and 'section' in args.views:
        parser.error('The reference has no separate layer to remove.')
    WORK.mkdir(exist_ok=True,parents=True)
    t = time.monotonic()
    scene, root, job, choice, parts = prepare(trial,args.time,args.lamp)
    prefs = bpy.context.preferences.addons['cycles'].preferences
    active = [(d.type,d.name) for d in prefs.devices if d.use and d.type==choice['backend']]
    print('Active device',scene.cycles.device,active,flush=True)
    if scene.cycles.device=='GPU' and not active:
        raise RuntimeError('No matching GPU enabled in Cycles')
    print('Built',trial,len(parts),'fixed equator pieces,',sum(parts.values()),'triangles in',
          round(time.monotonic()-t,1),'s',flush=True)
    camera = scene.camera
    original = camera.matrix_world.copy()
    lens = {k:getattr(camera.data,k) for k in ('shift_x','shift_y','sensor_width','lens')}
    rig = sha256(json.dumps(job['rig'],sort_keys=True).encode()).hexdigest()
    for view in args.views:
        t = time.monotonic()
        camera.matrix_world = original
        for key,value in lens.items():
            setattr(camera.data,key,value)
        scene.render.resolution_x,scene.render.resolution_y = 1664,936
        samples = scene.cycles.samples = args.samples or SAMPLES[view]
        guard = view_camera(scene,root,view)
        stamp = '' if (args.time,args.lamp)==('06:15','off') else '-'+args.time.replace(':','')+args.lamp
        path = str(WORK/(f'{trial}-{view}-{samples}'+stamp))
        scene.render.filepath = path+'-guard.png'
        bpy.context.view_layer.update()
        report = dict(stage=trial,settings=study.TRIALS[trial],view=view,clock=args.time,lamp=args.lamp,
                      device=scene.cycles.device,backend=choice['backend'],active=active,
                      rig=rig,renderer=bpy.app.version_string,choice=choice,seed=scene.cycles.seed,
                      samples=samples,denoise=scene.cycles.use_denoising,exposure=scene.view_settings.exposure,
                      look=scene.view_settings.look,transform=scene.view_settings.view_transform,
                      transmission=scene.cycles.transmission_bounces,glossy=scene.cycles.glossy_bounces,
                      bounces=scene.cycles.max_bounces,clamp=scene.cycles.sample_clamp_indirect,
                      resolution=[scene.render.resolution_x,scene.render.resolution_y],
                      sensor=camera.data.sensor_width,shift=[camera.data.shift_x,camera.data.shift_y],
                      focal=camera.data.lens,matrix=[list(x) for x in camera.matrix_world],
                      guard=guard,intactEquator=parts)
        bpy.ops.render.render(write_still=True)
        with Image.open(scene.render.filepath) as raw:
            frame = raw.crop((guard,guard,raw.width-guard,raw.height-guard))
            frame.save(path+'.png')
            frame.save(path+'.webp',quality=97,method=6,lossless=view in ('dial','patch','rule','intact','macro','section','rake','glance'))
            report['rgb'] = sha256(frame.tobytes()).hexdigest()
            if view=='dial':
                thumb = frame.resize((390,284),Image.Resampling.LANCZOS)
                thumb.save(path+'-phone.png')
                thumb.save(path+'-phone.webp',lossless=True,method=6)
        Path(path+'.json').write_text(json.dumps(report,indent=2,sort_keys=True))
        print('Saved',view,samples,'samples in',round(time.monotonic()-t,1),'s',flush=True)


if __name__ == '__main__':
    main()

