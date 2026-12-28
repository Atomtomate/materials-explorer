"""An invariant sky on two coplanar ideal diffuse cards.

The left one sees a finite solar disk. The right shares the same rays
except for an explicit link exclusion. Separating the source from the
uniform sky makes changes in multiple importance sampling measurable.
"""
from argparse import ArgumentParser
from pathlib import Path
from math import cos,sin,pi,radians
import json
import bpy
import cycles_device
from mathutils import Vector
from .. import expose, incident
from . import sunprobe
from ..paint import Nodes, material
from ..joinery import Hull
from ..water import module as water
CASES=tuple('unlit ordinary linked strong path flat water clamp dark direct nodiff sealed nocaust physical inlet insea inoff'.split())

FIELD=(.29,.43,.69)
RHO=(.57,.58,.64)
TINT=(1.,.68,.385)


def run(folder,args,kind):
    folder.mkdir(exist_ok=True,parents=True)
    tag=kind+'-'+str(args.seed)+'-'+str(args.samples)
    assert not (folder/(tag+'.json')).exists()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    dev=cycles_device.configure(s,'CPU' if args.cpu else None)
    c,r=s.cycles,s.render
    c.samples,c.seed=args.samples,args.seed
    c.use_denoising=c.use_adaptive_sampling=False
    c.max_bounces,c.diffuse_bounces,c.volume_bounces=12,3,0
    if kind in ('direct','nodiff'):
        c.diffuse_bounces=0
    if kind in ('nocaust','physical','inoff'):
        c.caustics_refractive=False
    if kind in ('inlet','insea','inoff'):
        c.volume_bounces=5
        c.volume_biased=False
    c.sample_clamp_direct=0.
    c.sample_clamp_indirect=36. if kind=='clamp' else 0.
    c.use_light_tree=kind!='flat' and not args.flat
    if args.blur is not None:
        c.blur_glossy=args.blur
    r.threads_mode,r.threads='FIXED',2
    r.resolution_x,r.resolution_y,r.resolution_percentage=128,64,100
    layer=s.view_layers[0]
    for group in ('Natural','Source'):
        layer.lightgroups.add(name=group)
    expose.camera(s,'inlet')
    s.camera.location=(0,0,3)
    s.camera.rotation_euler=(0,0,0)
    s.camera.data.type='ORTHO'
    s.camera.data.ortho_scale=2.
    s.world=bpy.data.worlds.new('Independent constant sky')
    s.world.lightgroup='Natural'
    g=Nodes(s.world)
    n=g.add('Background')
    n.inputs['Color'].default_value=(*FIELD,1.)
    out=g.add('OutputWorld')
    g.link(g.place(n).outputs[0],out.inputs[0])
    g.place(out)
    if args.port:
        from .. import vault
        a=radians(6.8)
        vault.sky(s,'dawn',Vector((0.,cos(a),sin(a))),high=True,slivers=True,azure=True)
        s.world.lightgroup='Natural'
    wc=s.world.cycles
    wc.sampling_method='NONE' if kind=='path' else 'MANUAL'
    wc.sample_map_resolution=256 if args.port else 64
    if args.objects:
        layer.lightgroups.add(name='Spare')
        pane,g=material('Independent amber')
        block=g.add('Emission')
        block.inputs['Color'].default_value=(1.,.51,.196,1.)
        block.inputs['Strength'].default_value=1.2
        g.finish(block)
        for k in range(6):
            fixture=Hull(s.collection,{'opal':pane},'Paired fan '+str(k))
            for side in (-1,1):
                fixture.box('opal',(side*2.,k*.45-1.125,1.8),(.165,.23,.031))
            test=fixture.finish()
            test.lightgroup='Spare'
    key=bpy.data.lights.new('day','SUN')
    a=radians(6.8)
    key.color=TINT
    key.energy=0. if kind in ('unlit','dark') else 48. if kind=='strong' else 6.35
    key.angle=radians(.65)
    obj=bpy.data.objects.new('day',key)
    obj.rotation_euler=Vector((0.,-cos(a),-sin(a))).to_track_quat('-Z','Y').to_euler()
    s.collection.objects.link(obj)
    obj.lightgroup='Source'
    if args.unseen:
        obj.visible_transmission=False
    if args.noglint:
        obj.visible_glossy=False
    if args.attenuate:
        getattr(key,args.attenuate+'_factor')
        setattr(key,args.attenuate+'_factor',0.)
    if args.probe:
        sunprobe.install(key,args.probe)
    m,g=material('Ideal receiver')
    f=g.add('BsdfDiffuse')
    f.inputs['Color'].default_value=(*RHO,1.)
    f.inputs['Roughness'].default_value=0.
    g.finish(f)
    right=None
    for i in (-1,1):
        holder=Hull(s.collection,{'deck':m},'West' if i<0 else 'East')
        holder.box('deck',(i*6.,0.,-.25),(12.,28.,.5))
        right=holder.finish()
    if kind not in ('unlit','ordinary') and not args.both:
        incident.exclusion(obj,[right])
    wet=kind in CASES[CASES.index('water'):]
    straight=kind not in ('sealed','nodiff','physical','insea')
    if wet:
        glass,g=material('Water')
        d=g.add('BsdfGlass')
        d.inputs['IOR'].default_value=1.333
        d.inputs['Roughness'].default_value=args.roughness
        passthrough=g.add('BsdfTransparent')
        passthrough.inputs['Color'].default_value=(.81,.81,.81,1.)
        select=g.add('MixShader')
        g.link(g.add('LightPath',depth=0).outputs['Is Shadow Ray'],select.inputs[0])
        g.link(g.place(d).outputs[0],select.inputs[1])
        g.link(g.place(passthrough).outputs[0],select.inputs[2])
        output=g.add('OutputMaterial')
        g.link(g.place(select).outputs[0] if straight else d.outputs[0],output.inputs['Surface'])
        if c.volume_bounces:
            water._volume(g.graph.nodes.new,g.link,output,water.INLET_A,water.INLET_B,water.G)
        g.place(output)
        hull=Hull(s.collection,{'sea':glass},'Slab')
        hull.box('sea',(0,0,-.32),(32.,32.,1.24))
        hull.finish()
    bpy.context.view_layer.update()
    extra=('Spare',) if args.objects else ()
    expose.compositor(s,folder,tag,('Source','Natural',*extra),False)
    r.filepath=str(folder/(tag+'.png'))
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    paths=[folder/(tag+e) for e in ('.png','.exr','-Natural.exr','-Source.exr')]
    if args.objects:
        paths.append(folder/(tag+'-Spare.exr'))
    output=dict(skyKind='port' if args.port else 'flat',objects=args.objects,both=args.both,
                roughness=args.roughness,sha=expose.digest(Path(__file__)),device=dev,case=kind,samples=c.samples,
                seed=c.seed,size=[128,64],tree=c.use_light_tree,
                clamp=c.sample_clamp_indirect,version=bpy.app.version_string,
                wet=wet,straight=wet and straight,volume=c.volume_bounces,diffuse=c.diffuse_bounces,
                refract=c.caustics_refractive,blur=c.blur_glossy,
                sky=[x*y for x,y in zip(FIELD,RHO)],
                sun=[x*y*key.energy*sin(a)/pi for x,y in zip(TINT,RHO)],
                files={x.name:expose.digest(x) for x in paths})
    output.update(probe=args.probe,sourceTransmission=obj.visible_transmission,sourceGlossy=obj.visible_glossy,
                  factor={k:getattr(key,k+'_factor') for k in ('diffuse','specular','transmission','volume')})
    (folder/(tag+'.json')).write_text(json.dumps(output,indent=2)+'\n',encoding='utf8')
    return dev


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--samples',type=int,default=80)
    p.add_argument('--seed',type=int,default=1827)
    p.add_argument('--cpu',action='store_true',help='Cross-backend reference')
    p.add_argument('--port',action='store_true',help='Use the analytical eastern sky. The constant-field prediction no longer applies.')
    p.add_argument('--objects',action='store_true',help='Twelve remote amber sources on six pairs of solid panes')
    p.add_argument('--flat',action='store_true',help='Disable the spatial light tree')
    p.add_argument('--both',action='store_true',help='Both cards receive the key')
    p.add_argument('--probe',choices=sunprobe.TESTS)
    p.add_argument('--attenuate',choices=('diffuse','transmission','specular','volume'),
                   help='Set exactly one light influence to zero on the directional key')
    p.add_argument('--unseen',action='store_true',help='Test source visibility for transmission rays')
    p.add_argument('--noglint',action='store_true',help='Test source visibility for glossy rays')
    p.add_argument('--blur',type=float)
    p.add_argument('--roughness',type=float,default=.032)
    tests=CASES
    p.add_argument('--cases',nargs='+',choices=tests,default=tests)
    cfg=p.parse_args()
    for name in cfg.cases:
        run(cfg.folder.resolve(),cfg,name)
