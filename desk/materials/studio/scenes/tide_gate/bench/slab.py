"""One calibrated exposure compares flat-water shadow path lengths at four depths."""
from argparse import ArgumentParser
import json
from pathlib import Path
from math import sin,cos,radians,pi,exp
import bpy
import cycles_device
from mathutils import Vector
from ..joinery import Hull
from ..paint import material
from ..expose import camera, compositor, digest
from ..chord import factor,paths
from ..water import module as water
from ..water import shoal

DEPTHS = [.14,.35,.61,.93]


def run(dest,elevation,samples,pinned=None,bounce=False):
    tag='slab-'+str(elevation).replace('.','p')+('-indirect' if bounce else '')
    out=dest/(tag+'.json')
    if out.exists() or (dest/(tag+'.exr')).exists():
        raise FileExistsError(out)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.world=None
    s.render.engine='CYCLES'
    device=cycles_device.configure(s,pinned['backend'] if pinned else None)
    if pinned:
        assert device==pinned
    s.cycles.samples,s.cycles.seed=samples,1827
    s.cycles.max_bounces,s.cycles.volume_bounces=4,0
    # The sides of the raised blocks illuminate the deeper target, even
    # with a black world. The analytic expectation covers direct light only.
    s.cycles.diffuse_bounces=4 if bounce else 0
    s.cycles.use_adaptive_sampling=s.cycles.use_denoising=False
    s.cycles.sample_clamp_direct=s.cycles.sample_clamp_indirect=0
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=384,216,100
    s.render.threads_mode,s.render.threads='FIXED',3
    camera(s,'inlet')
    s.camera.location=(0,0,3)
    s.camera.rotation_euler=(0,0,0)
    s.camera.data.type='ORTHO'
    s.camera.data.ortho_scale=4.
    source=bpy.data.lights.new('day','SUN')
    a=radians(elevation)
    source.energy,source.angle=pi/(.8*sin(a)),.00001
    obj=bpy.data.objects.new('day',source)
    obj.rotation_euler=Vector((0.,-cos(a),-sin(a))).to_track_quat('-Z','Y').to_euler()
    s.collection.objects.link(obj)
    m,g=material('flat')
    f=g.add('BsdfDiffuse')
    f.inputs['Color'].default_value=(.8,.8,.8,1.)
    f.inputs['Roughness'].default_value=0.
    g.finish(f)
    h=Hull(s.collection,{'bed':m},'target')
    for j,d in enumerate(DEPTHS):
        h.box('bed',(j-1.5,0,-d-.01),(.974,27,.02))
    h.finish()
    glass,n=material('slab')
    geo,path=n.add('NewGeometry','',0),n.add('LightPath','',0)
    d,ray=geo.outputs['Incoming'],path.outputs['Ray Length']
    receiver=n.vec('ADD',geo.outputs['Position'],n.vec('SCALE',d,ray))
    # Direction of propagation at the shadow exit points down into the liquid.
    vertical=n.vec('DOT_PRODUCT',d,(0.,0.,-1.))
    y=n.vec('DOT_PRODUCT',receiver,(0.,1.,0.))
    coeff=shoal.ABSORB
    ratio=factor(n,ray,vertical,coeff,water.IOR)
    target=n.mix(n.op('GREATER_THAN',y,0.),(1.,1.,1.),ratio)
    gain=n.vec('SCALE',target,.81)
    colour=n.mix(path.outputs['Is Shadow Ray'],(1.,1.,1.),gain)
    passer=n.add('BsdfTransparent')
    n.link(colour,passer.inputs['Color'])
    n.finish(n.place(passer))
    outNode=next(q for q in n.graph.nodes if q.type=='OUTPUT_MATERIAL')
    vol=n.add('VolumeCoefficients','Absorption only')
    vol.inputs['Absorption Coefficients'].default_value=coeff
    vol.inputs['Scatter Coefficients'].default_value=(0.,0.,0.)
    n.link(n.place(vol).outputs[0],outNode.inputs['Volume'])
    w=Hull(s.collection,{'top':glass},'window')
    w.box('top',(0.,0.,-1.),(8.,40.,2.))
    w.finish()
    compositor(s,dest,tag,(),False)
    s.render.filepath=str(dest/(tag+'.png'))
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    rows=[]
    for depth in DEPTHS:
        straight,bent=paths(depth,sin(a),water.IOR)
        def expect(travel):
            return [.81*exp(-k*(depth+travel)) for k in coeff]
        rows.append(dict(depth=depth,straight=straight,snell=bent,control=expect(straight),test=expect(bent)))
    record=dict(tag=tag,degrees=elevation,device=device,version=bpy.app.version_string,size=[384,216],
                samples=samples,diffuseBounces=s.cycles.diffuse_bounces,rows=rows,coefficient=coeff,ior=water.IOR,
                files={p.name:digest(p) for p in (dest/(tag+'.exr'),dest/(tag+'.png'))})
    out.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
    return device


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--angles',type=float,nargs='+',default=[8.2,37.])
    p.add_argument('--samples',type=int,default=16)
    p.add_argument('--bounce',action='store_true',help='Admit indirect light for the failure control')
    a=p.parse_args()
    a.dest.mkdir(parents=True,exist_ok=True)
    pinned=None
    for degree in a.angles:
        assert 8.2<=degree<=90.
        pinned=run(a.dest.resolve(),degree,a.samples,pinned,a.bounce)
