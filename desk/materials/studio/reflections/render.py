"""Run from studio with .\run.ps1 reflections\render.py. No changes to the editor's renderer."""
import bpy,sys,math,json,os,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from mathutils import Vector
import studio as s, cabinet, chasing, hardware, dial
root=Path(__file__).resolve().parent
scratch=Path('.work/reflections').resolve()
scratch.mkdir(exist_ok=True,parents=True)
original=s.room
rigs=json.loads((root/'rooms.json').read_text(encoding='utf8'))
meterfile=scratch/'grey.json'
meter=json.loads(meterfile.read_text()) if meterfile.exists() else {}
def room(key,scale):
    cfg=rigs[key]
    original('day')
    scene=bpy.context.scene
    scene.cycles.seed=0
    scene.cycles.use_animated_seed=False
    world=scene.world
    tree=world.node_tree
    bg=tree.nodes['Background']
    if 'map' in cfg:
        for obj in list(scene.objects):
            if obj.type=='LIGHT':bpy.data.objects.remove(obj,do_unlink=True)
        sky=tree.nodes.new('ShaderNodeTexEnvironment')
        sky.image=bpy.data.images.load(str(root/'rigs'/cfg['map']),check_existing=True)
        sky.image.colorspace_settings.name='Linear Rec.709'
        coords=tree.nodes.new('ShaderNodeTexCoord')
        mapping=tree.nodes.new('ShaderNodeMapping')
        mapping.inputs['Rotation'].default_value=(math.pi/2,0,math.radians(cfg['spin']))
        tree.links.new(coords.outputs['Generated'],mapping.inputs['Vector'])
        tree.links.new(mapping.outputs[0],sky.inputs[0])
        tree.links.new(sky.outputs[0],bg.inputs['Color'])
        bg.inputs[1].default_value=1
    for name,p,size,angle,col in cfg.get('cards',[]):
        obj=s.box(name,p,size,s.solid(name,col,0,.89))
        obj.rotation_euler=tuple(map(math.radians,angle))
        obj.visible_camera=False
    for light in cfg.get('lights',[]):s.rig(*light)
    for obj in scene.objects:
        if obj.type=='LIGHT':
            obj.data.energy*=scale*cfg.get('power',{}).get(obj.name,1)
    bg.inputs[1].default_value*=scale

def draw(key,scale,filename,width,samples,center,size,slope,linear=False):
    # studio.render creates the camera first. Only the lighting callback varies.
    def prepare(mode):
        room(key,scale)
        if linear:
            scene=bpy.context.scene
            scene.render.image_settings.file_format='OPEN_EXR'
            scene.render.image_settings.color_depth='32'
            scene.cycles.use_denoising=False
    s.room=prepare
    try:
        s.render(str(filename),center=center,size=size,width=width,samples=samples,threads=8,slope=slope)
    finally:s.room=original

def measure(key,gain):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat=bpy.data.materials.new('18 percent neutral · Lambert')
    mat.use_nodes=True
    t=mat.node_tree
    d=t.nodes.new('ShaderNodeBsdfDiffuse')
    d.inputs['Color'].default_value=(.18,.18,.18,1.)
    t.links.new(d.outputs[0],t.nodes['Material Output'].inputs[0])
    s.box('Grey card',(600,103,7),(110,110,2),mat)
    file=scratch/f'{key}-grey.exr'
    draw(key,gain,file,72,48,(600,103,8),(96,96),(0,0),True)
    im=bpy.data.images.load(str(file),check_existing=False)
    pixels=np.empty(72*72*4,dtype=np.float32)
    im.pixels.foreach_get(pixels)
    mean=pixels.reshape(72,72,4)[4:-4,4:-4,:3].mean(axis=(0,1))
    value=float(mean@[.2126,.7152,.0722])
    if not .00001<value<100:raise ValueError((key,mean))
    return {'rgb':mean.tolist(),'Y':value,'gain':gain}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def panorama_hash(key):
    name=rigs[key].get('map')
    return digest(root/'rigs'/name) if name else None

def calibrate(key):
    source=panorama_hash(key)
    raw=measure(key,1)
    if key=='control':result=raw
    else:result=measure(key,meter['control']['Y']/raw['Y'])
    meter[key]=dict(result,rawY=raw['Y'],config=rigs[key],sourceHash=source)
    meterfile.write_text(json.dumps(meter,indent=2))
    print(key,meter[key])

def comparison(key,view,width,samples,tag):
    source=panorama_hash(key)
    expected=meter[key].get('sourceHash')
    if source and 'sourceHash' not in meter[key]:
        # Legacy grey cards stored the panorama digest only in the published measurements.
        published=root/'measurements.json'
        if published.exists():
            expected=json.loads(published.read_text(encoding='utf8'))['rooms'].get(key,{}).get('sourceHash')
    if meter[key]['config']!=rigs[key] or expected!=source:raise ValueError('Recalibrate '+key)
    if view=='balls':
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for i,(name,col,metal,r) in enumerate([('Mirror',(.8,.8,.8),1,.018),('Brass',(.910,.778,.423),1,.25),('Matte',(.18,.18,.18),0,.92)]):
            s.ball(name,(407+i*193,110,60),82,s.solid(name,col,metal,r),128)
    else:
        mats=s.start('touch')
        cabinet.cabinet(mats,'blend')
        hardware.build(mats,52 if view=='lift' else 0)
        chasing.build(mats)
        dial.build(mats)
    camera={
        'case':((600,360,0),(1200,720),(0,0)),
        'balls':((600,110,0),(594,202),(0,0)),
        'side':((431,102,17),(738,177),(-.24,.15)),
        'handle':((238,104,24),(366,219.6),(-.48,.24)),
        'face':((431,102,17),(738,177),(0,0)),
        'detail':((326,431,17),(560,336),(-.32,.16)),
        'angle':((600,360,0),(1168,700.8),(-.29,.10)),
    }
    cam=camera['handle' if view=='lift' else view]
    # Only a completed draw can supply the bytes for a new receipt.
    target=scratch/f'{tag}{key}-{view}.png'
    with TemporaryDirectory(dir=scratch) as stage:
        image=Path(stage)/target.name
        draw(key,meter[key]['gain'],image,width,samples,*cam)
        receipt=image.with_suffix('.png.json')
        receipt.write_text(json.dumps(dict(room=key,camera=view,width=width,samples=samples,
            meter=dict(meter[key],sourceHash=source),sha256=digest(image))),encoding='utf8')
        receipt.replace(target.with_suffix('.png.json'))
        image.replace(target)

if __name__=='__main__':
    args=sys.argv[1:]
    names=list(rigs) if args[0]=='all' else args[0].split(',')
    for view in args[1].split(','):
        for name in names:
            if view=='meter':calibrate(name)
            else:comparison(name,view,int(args[2]),int(args[3]),args[4] if len(args)>4 else '')
