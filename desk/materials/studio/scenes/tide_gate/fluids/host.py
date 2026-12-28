"""Run tight pairs from the frozen host via python -B -u -m cycles_device scenes/tide_gate/fluids/host.py DIR all"""
from argparse import ArgumentParser, Namespace
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from math import cos, radians, sin
from pathlib import Path
import sys
import time

import bpy
import bmesh
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

HERE=Path(__file__).resolve().parent
FROZEN=Path('D:/Constellate-render-cache/TideGate/joint/hatch-3/code')
sys.path.insert(0,str(FROZEN))
from scenes.tide_gate import expose
from scenes.tide_gate.fluids import module as m

assert all(Path(x.__file__).resolve().is_relative_to(FROZEN) for x in (expose,m))
spec=spec_from_file_location('scenes.tide_gate.fluids.candidate',HERE/'candidate.py')
cartridge=module_from_spec(spec)
spec.loader.exec_module(cartridge)
digest=lambda path:sha256(Path(path).read_bytes()).hexdigest()
SOURCE={p.name:digest(p) for p in (Path(__file__),HERE/'candidate.py')}
assert digest(m.__file__)==digest(HERE/'module.py')=='bb4fed47593c28b0f237986d2cceb39b09a951f60208a087ed097cb613d01c0a'

OMIT=['air','sky','water','city','ferry','cascade','port','gardens']
SHOTS=('night-left','night-front','night-right','day-front','dawn-front',
       'dawn-left','dawn-right','day-left','day-right')
TICKS=(7,9,10,13,15,16)


def point(x,y,z):
    return m.FRAME @ Vector((x*.001,y*.001,z*.001))


def look(scene,view):
    cam=scene.camera
    centre=point(178,-275,1385)
    if view!='front':
        a=radians({'left':-30,'right':30}[view])
        cam.location=point(178+3020*sin(a),-275-3020*cos(a),1640)
        cam.rotation_euler=(centre-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    r=scene.render
    W,H=r.resolution_x,r.resolution_y
    def gate(p):
        u,v,_=world_to_camera_view(scene,cam,p)
        return u*W,v*H
    x,y=gate(centre)
    w,h=480,608
    l,b=round(x)-w//2,round(y)-h//2
    r.use_border=r.use_crop_to_border=True
    r.border_min_x,r.border_max_x=(l+.01)/W,(l+w+.01)/W
    r.border_min_y,r.border_max_y=(b+.01)/H,(b+h+.01)/H
    def px(x,v,z):
        u,y=gate(point(x,v,z))
        return [round(u-l,4),round(b+h-y,4)]
    roi={}
    for label,x,v,R,_,_,_,z,*_ in m.COLUMNS:
        # Project the centre and the near meridian of each cylindrical rim.
        # The line between them brackets the projected undisturbed level.
        eye=m.FRAME.inverted() @ cam.location
        direction=Vector((eye.x*1000-x,eye.y*1000-v)).normalized()
        roi[label]=dict(centre=px(x,v,z),near=px(x+R*direction.x,v+R*direction.y,z),
                        axis=px(x,v,z+10),halfWidth=R*W/(36/32*1000*(cam.location-point(x,v,z)).length))
    for j in TICKS:
        z=1278+10*j
        roi[str(j)]=[px(202.35,-292.91,z+d) for d in (-4,0,4)]
    roi['exterior']=px(92,-234,1440)
    return dict(roi=roi,origin=[l,b],size=[w,h],eye=list(cam.location),lens=cam.data.lens,
                rotation=list(cam.rotation_euler),gate=[W,H])


def audit(scene,kind):
    on=bool(scene['tidePilot'])
    if kind=='arc':
        result=cartridge.retrofit(scene)
    else:
        old=sum(cartridge.original_power(cartridge._obj(c[0]+' pilot strip')) for c in m.COLUMNS) if on else 0
        result=dict(name='Stock',active=on,oldTotal=old,newTotal=old,scale=0.)
    bpy.context.view_layer.update()
    assert result['active']==on
    assert abs(result['oldTotal']-result['newTotal'])<1e-8
    emit=[]
    absolute=0.
    for obj in scene.objects:
        if not obj.name.startswith(m.PREFIX):
            continue
        if obj.name.endswith(" arc"):
            mesh=obj.data
            bm=bmesh.new()
            bm.from_mesh(mesh)
            assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
            assert bm.calc_volume(signed=True)>0
            bm.free()
            if on:
                # Read strength back from actual shader, not the design table.
                mat=mesh.materials[0]
                value=next(n for n in mat.node_tree.nodes if n.type=='MATH').inputs[1].default_value
                attrib=mesh.attributes[cartridge.WEIGHT].data
                absolute+=value*sum(t.area*sum(attrib[i].value for i in t.vertices)/3 for t in mesh.loop_triangles)
        for mat in obj.data.materials:
            for n in mat.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED':
                    strength=n.inputs['Emission Strength']
                    if strength.is_linked or strength.default_value>0:
                        emit.append(obj.name)
                        if obj.name==m.PREFIX+'Rule':
                            absolute+=strength.default_value*cartridge._surface(obj)
                assert n.type!='EMISSION'
    assert len(emit)==((5 if kind=='arc' else 4) if on else 0)
    if kind=='arc':
        assert abs(absolute-result['oldTotal'])<1e-7
        result['readback']=absolute
    result['emitters']=emit
    return result


def make(args,shot,kind,device):
    mood,view=shot.split('-')
    tag=shot+'-'+kind
    folder=args.dest
    metadata=folder/(tag+'.json')
    cfg=Namespace(view='inlet',width=5120,samples=args.samples,seed=1827,bounces=5,ev=0.,
                  lamps=['all'],groups=False,control=[],without=OMIT)
    # Frozen assemble resets, configures the shared FIFO and creates the real
    # camera, vault, work lamp, pedestal, signal and quay around the cartridge.
    scene,record=expose.assemble(cfg,mood,device)
    assert record['parts']['frame']['readingLamp']==(mood!='day')
    params=audit(scene,kind)
    sample=look(scene,view)
    info=dict(tag=tag,host='hatch-3/code',hostSources=record['source'],source=SOURCE,
              omitted=OMIT,workLamp=record['parts']['frame']['readingLamp'],model=params,
              version=record['version'],device=record['device'],samples=cfg.samples,seed=cfg.seed,
              sky=record['natural'],mood=mood,view=view,**sample)
    print(tag,sample['size'],params,flush=True)
    if args.check:
        return record['device']
    if metadata.exists():
        raise FileExistsError(metadata)
    expose.compositor(scene,folder,tag,(),False)
    scene.render.filepath=str(folder/(tag+'.png'))
    start=time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Render cancelled')
    info['wallIncludingQueue']=round(time.monotonic()-start,3)
    info['raw']=digest(folder/(tag+'.exr'))
    info['png']=digest(folder/(tag+'.png'))
    metadata.write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')
    return record['device']


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('shots',nargs='+',choices=SHOTS+('all',))
    p.add_argument('--check',action='store_true')
    p.add_argument('--kind',choices=('arc','stock','pair'),default='pair')
    p.add_argument('--samples',type=int,default=24)
    args=p.parse_args()
    args.dest=args.dest.resolve()
    args.dest.mkdir(exist_ok=True,parents=True)
    pinned=None
    for shot in (SHOTS if args.shots==['all'] else args.shots):
        for kind in (('arc','stock') if args.kind=='pair' else (args.kind,)):
            pinned=make(args,shot,kind,pinned)
