"""Print isolated locker frames to a scratch directory with Studio's shared queue."""
import argparse
from hashlib import sha256
import json
from math import cos, sin, radians
from pathlib import Path
import time

import bpy
import cycles_device
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

from . import module as locker


ROOT = Path(__file__).parent
CACHE = Path("D:/Constellate-render-cache/TideGate/dust")
CLOSE = dict(eye=[.075,-1.052,1.116],aim=[.005,-.269,1.008],lens=80)
OVERVIEW = dict(eye=[.44,-1.96,1.378],aim=[0,-.094,1.006],lens=58)
SUN = dict(azimuth=25,elevation=8.2,energy=4.8,diameter=.65,rgb=[1,.68,.385])
SKY = [.17,.30,.56]
# medium, discrete clumps, opaque slide in path, sampling seed
CASES = {
    'field':(True,True,False,173), 'closed':(True,True,True,173),
    'air':(True,False,False,173), 'closed-air':(True,False,True,173),
    'control':(False,False,False,173), 'closed-clear':(False,False,True,173),
    'repeat':(True,True,False,881), 'repeat-air':(True,False,False,881),
    'drum':(True,True,False,173),
}


def digest(file):
    return sha256(Path(file).read_bytes()).hexdigest()


def camera_recipe(view):
    return dict(localUVZ=view,location=locker.world(view['eye']),lookAt=locker.world(view['aim']),
                lensMM=view['lens'],sensorWidthMM=36,sensorFit='HORIZONTAL',roll=0,
                shift=[0,0],up='Z',projection='PERSP',depthOfField=False)


def sun_direction():
    a,e = map(radians,(SUN['azimuth'], SUN['elevation']))
    return Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e)))


def stage(view,width,samples,seed,pin):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    device = cycles_device.configure(s,pin['backend'] if pin else None)
    if pin and pin != device:
        raise RuntimeError('Adapter changed')
    s['tideMood'] = 'dawn'
    s.world = bpy.data.worlds.new("Sky")
    s.world.color = SKY
    sky = s.world.node_tree.nodes.get('Background')
    sky.inputs['Color'].default_value = (*SKY,1)
    sky.inputs['Strength'].default_value = 1
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = 0
    c,r = s.cycles,s.render
    c.seed,c.samples,c.use_adaptive_sampling,c.use_denoising = seed,samples,False,False
    c.max_bounces,c.diffuse_bounces,c.glossy_bounces,c.volume_bounces = 6,2,3,2
    c.volume_biased = False
    c.sample_clamp_direct,c.sample_clamp_indirect = 0,0
    r.resolution_x,r.resolution_y,r.resolution_percentage = width,width*9//16,100
    r.threads_mode,r.threads = 'FIXED',4
    cam = bpy.data.cameras.new("Inspection")
    cam.lens,cam.sensor_width,cam.sensor_fit,cam.clip_start = view['lens'],36,'HORIZONTAL',.01
    s.camera = obj = bpy.data.objects.new(cam.name,cam)
    s.collection.objects.link(obj)
    obj.location = locker.world(view['eye'])
    obj.rotation_euler = (Vector(locker.world(view['aim']))-obj.location).to_track_quat('-Z','Y').to_euler()
    data = bpy.data.lights.new("Dawn","SUN")
    data.color,data.energy,data.angle = SUN['rgb'],SUN['energy'],radians(SUN['diameter'])
    sun = bpy.data.objects.new(data.name,data)
    s.collection.objects.link(sun)
    sun.rotation_euler = (-sun_direction()).to_track_quat('-Z','Y').to_euler()
    return s,device


def project(scene,p):
    x,y,d = world_to_camera_view(scene,scene.camera,Vector(locker.world(p)))
    assert d>0
    return (x*scene.render.resolution_x,(1-y)*scene.render.resolution_y)


def print_frame(dst,case,width,samples,pin):
    volume,motes,shut,seed = CASES[case]
    view = OVERVIEW if case=='drum' else CLOSE
    s,device = stage(view,width,samples,seed,pin)
    state = locker.build(s, 'control' if case=='control' else 'field')
    s.objects[locker.PREFIX+locker.AIR].hide_render = not volume
    s.objects[locker.PREFIX+locker.MOTES].hide_render = not motes
    if shut:
        s.objects[locker.PREFIX+locker.BLIND].location.z += .064
    bpy.context.view_layer.update()
    record = dict(case=case,blender=bpy.app.version_string,device=device,skyStrength=1,
                  width=width,height=s.render.resolution_y,samples=samples,seed=seed,
                  lens=camera_recipe(view),sun=SUN,sky=SKY,
                  sigma=locker.SIGMA if volume else 0,g=locker.G,
                  motes=state['motes'] if motes else 0,shut=shut,
                  module=digest(locker.__file__),runner=digest(__file__))
    print('Print',case,width,samples,flush=True)
    start = time.monotonic()
    r = s.render
    r.image_settings.file_format = 'OPEN_EXR'
    r.image_settings.color_mode,r.image_settings.color_depth = 'RGB','32'
    r.filepath = str(dst/(case+'.exr'))
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Render cancelled')
    record['elapsedWithQueue'] = round(time.monotonic()-start,2)
    raw = bpy.data.images.load(r.filepath)
    linear = np.empty((r.resolution_y,width,4),dtype=np.float32)
    raw.pixels.foreach_get(linear.ravel())
    np.save(dst/(case+'.npy'),linear[::-1,:,:3])
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode,r.image_settings.color_depth = 'RGB','8'
    png = dst/(case+'.png')
    bpy.data.images['Render Result'].save_render(str(png),scene=s)
    record['image'] = digest(png)
    record['linear'] = digest(dst/(case+'.npy'))
    (dst/(case+'.json')).write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
    print(case,record['elapsedWithQueue'],'s',float(linear[:,:,:3].mean()),flush=True)
    return device


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder')
    parser.add_argument('frames',nargs='+',choices=['all',*CASES])
    parser.add_argument('--width',type=int,default=720)
    parser.add_argument('--samples',type=int,default=128)
    args = parser.parse_args()
    dst = (CACHE/args.folder).resolve()
    assert CACHE.resolve() in dst.parents and args.width%16 == 0
    dst.mkdir(parents=True,exist_ok=True)
    pin = None
    for tag in (CASES if args.frames==['all'] else args.frames):
        pin = print_frame(dst,tag,args.width,args.samples,pin)


if __name__ == '__main__':
    main()
