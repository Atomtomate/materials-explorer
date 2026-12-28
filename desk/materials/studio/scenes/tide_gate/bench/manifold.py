"""A flat water roof, four diffuse cards and a sun. Eye just inside the water."""
from argparse import ArgumentParser
import json
from pathlib import Path
from math import sin,cos,radians,sqrt,exp,pi
import bpy
import cycles_device
from mathutils import Vector
from ..joinery import Hull
from ..paint import material
from ..expose import camera,compositor,digest
from ..water import module as water
from ..water import shoal

DEPTHS=(.14,.35,.61,.93)
EYE=.022
MODES=('open','straight','clear','absorbing','native','bounce','openroof','split','separate','thin','outside')


def ratios(angle):
    """Unpolarized power transmitted across the flat water surface."""
    ci=sin(radians(angle))
    ct=sqrt(1-(1-ci*ci)/water.IOR**2)
    a=water.IOR*ct
    b=water.IOR*ci
    rs=((ci-a)/(ci+a))**2
    rp=((ct-b)/(ct+b))**2
    return ci,ct,1-.5*(rs+rp)


def run(folder,angle,mode,args):
    tag=mode+'-'+str(round(angle*100))+'-'+str(args.samples)+'-'+str(args.seed)
    if any(folder.glob(tag+'.*')):
        raise FileExistsError(tag)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.world=None
    s.render.engine='CYCLES'
    device=cycles_device.configure(s,'CPU' if args.cpu else None)
    c,r=s.cycles,s.render
    c.samples,c.seed=args.samples,args.seed
    c.use_denoising=c.use_adaptive_sampling=False
    c.max_bounces,c.diffuse_bounces,c.volume_bounces=10,int(mode in ('native','bounce')),0
    if args.diffuse is not None:
        c.diffuse_bounces=args.diffuse
    c.volume_bounces=args.vol
    c.sample_clamp_direct=c.sample_clamp_indirect=c.blur_glossy=0
    c.caustics_refractive=True
    r.threads_mode,r.threads='FIXED',3
    r.resolution_x,r.resolution_y,r.resolution_percentage=192,64,100
    camera(s,'inlet')
    s.camera.location=(0,0,1. if args.air else -EYE)
    s.camera.rotation_euler=(0,0,0)
    s.camera.data.type='ORTHO'
    s.camera.data.ortho_scale=4.
    s.camera.data.clip_start=.001
    caustic=mode in ('clear','absorbing','bounce','openroof','split','separate','thin','outside')
    absorption=mode not in ('open','clear','openroof')
    separated=mode in ('split','separate','outside')
    lid=mode in ('openroof','split','outside')
    gap=(-.001 if mode=='outside' else .001) if separated else 0.
    transparent=mode=='straight'
    ci,ct,t=ratios(angle)
    # A finite point provides a controlled length outside the medium.
    # Only the distant source is normalized for the flat-sun calculation.
    source=bpy.data.lights.new('day','POINT' if args.distance else 'SUN')
    power=pi/(.8*ci)
    if args.distance:
        assert args.distance>2. and args.distance*ci>1.
        power*=4*pi*args.distance**2
        source.energy=power
        source.shadow_soft_size=args.distance*radians(args.diameter)*.5
    else:
        source.energy,source.angle=power,radians(args.diameter)
    obj=bpy.data.objects.new('day',source)
    obj.rotation_euler=Vector((0.,-cos(radians(angle)),-ci)).to_track_quat('-Z','Y').to_euler()
    if args.distance:
        obj.location=(0,args.distance*cos(radians(angle)),args.distance*ci)
    s.collection.objects.link(obj)
    source.cycles.is_caustics_light=caustic
    m,g=material('matte')
    f=g.add('BsdfDiffuse')
    f.inputs['Color'].default_value=(.8,.8,.8,1.)
    f.inputs['Roughness'].default_value=0.
    g.finish(f)
    h=Hull(s.collection,{'bed':m},'cards')
    # Side-free cards. A second diffuse bounce could add internally reflected light.
    for j,d in enumerate(DEPTHS):
        x=j-1.5
        h.mesh('bed',[(x-.48,-12,-d),(x+.48,-12,-d),(x+.48,12,-d),(x-.48,12,-d)],[(0,1,2,3)])
    cards=h.finish()
    cards.cycles.is_caustics_receiver=caustic
    coeff=tuple(q*(args.dilution if mode=='thin' else 1.) for q in shoal.ABSORB)
    if mode!='open':
        glass,n=material('body')
        if transparent:
            top=n.add('BsdfTransparent')
        else:
            top=n.add('BsdfGlass')
            top.inputs['IOR'].default_value=water.IOR
            top.inputs['Roughness'].default_value=args.rough
            top.distribution='GGX'
        n.finish(top)
        if absorption:
            if separated:
                brine,n=material('absorber')
                out=n.add('OutputMaterial')
            else:
                out=next(q for q in n.graph.nodes if q.type=='OUTPUT_MATERIAL')
            vol=n.add('VolumeCoefficients','Absorption only')
            vol.inputs['Absorption Coefficients'].default_value=coeff
            vol.inputs['Scatter Coefficients'].default_value=(0.,0.,0.)
            n.link(n.place(vol).outputs[0],out.inputs['Volume'])
        if separated:
            body=Hull(s.collection,{'bulk':brine},'absorber')
            body.box('bulk',(0.,0.,-1.-gap/2),(20.-gap,50.-gap,2.-gap))
            body.finish()
        w=Hull(s.collection,{'sea':glass},'window')
        if not lid:
            w.box('sea',(0.,0.,-1.),(20.,50.,2.))
        else:
            w.mesh('sea',[(-10,-25,0),(10,-25,0),(10,25,0),(-10,25,0)],[(0,1,2,3)],soft=True)
        sea=w.finish()
        if args.subdivide and not lid:
            import bmesh
            mesh=bmesh.new()
            mesh.from_mesh(sea.data)
            bmesh.ops.subdivide_edges(mesh,edges=list(mesh.edges),cuts=args.subdivide,use_grid_fill=True)
            mesh.to_mesh(sea.data)
            mesh.free()
        for edge in sea.data.edges:
            edge.use_edge_sharp=True
        for face in sea.data.polygons:
            face.use_smooth=True
        sea.data.update()
        assert sum(q.vector.z>.999 for q in sea.data.corner_normals)>=4
        sea.cycles.is_caustics_caster=caustic
    compositor(s,folder,tag,(),False)
    r.filepath=str(folder/(tag+'.png'))
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    rows=[]
    for depth in DEPTHS:
        down=(depth-max(gap,0.))/(ci if transparent else ct)+max(-gap,0.)/ci
        k=1. if transparent or mode=='open' else t
        if args.air and not transparent and mode!='open':
            k*=ratios(90.)[2]
        eye_path=depth-(gap if args.air else EYE+s.camera.data.clip_start)
        def at(length):
            return [k*exp(-a*(length+eye_path)) if absorption else k for a in coeff]
        rows.append(dict(depth=depth,down=down,eyePath=eye_path,exact=None if args.distance else at(down),eyeOnly=None if args.distance else at(0.)))
    record=dict(tag=tag,degrees=angle,device=device,version=bpy.app.version_string,size=[192,64],
                samples=c.samples,seed=c.seed,mode=mode,energy=power,diameter=args.diameter,
                distance=args.distance,location=list(obj.location),dilution=args.dilution,
                volumeBounces=c.volume_bounces,eyeInAir=args.air,subdivisions=args.subdivide,
                diffuseBounces=c.diffuse_bounces,rows=rows,coefficient=coeff,ior=water.IOR,
                transmittance=t,gap=gap,mnee=caustic,eye=EYE,clip=s.camera.data.clip_start,rough=args.rough,
                files={fn.name:digest(fn) for fn in (folder/(tag+'.exr'),folder/(tag+'.png'))},
                runner=digest(Path(__file__)))
    (folder/(tag+'.json')).write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
    print(tag,round(t,6),device['backend'],flush=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--angles',type=float,nargs='+',default=[8.2,37.])
    p.add_argument('--samples',type=int,default=12)
    p.add_argument('--seed',type=int,default=1827)
    p.add_argument('--mode',choices=MODES,nargs='+',default=MODES)
    p.add_argument('--diameter',type=float,default=.035)
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--diffuse',type=int)
    p.add_argument('--vol',type=int,default=0)
    p.add_argument('--distance',type=float,default=0.)
    p.add_argument('--dilution',type=float,default=.0001)
    p.add_argument('--air',action='store_true')
    p.add_argument('--subdivide',type=int,default=0)
    p.add_argument('--rough',type=float,default=0.)
    a=p.parse_args()
    a.dest.mkdir(parents=True,exist_ok=True)
    for elevation in a.angles:
        assert 1.<=elevation<=90.
        for which in a.mode:
            run(a.dest.resolve(),elevation,which,a)
