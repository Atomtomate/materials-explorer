"""Matched native crops for the lamp's second finishing study."""
import argparse
import json
from pathlib import Path
from time import monotonic
import bpy
import cycles_device
from scenes.studies.reading_lamp import render as old
from scenes.edition.inspection.render import register, save_pixels
from scenes.studies.reading_lamp.finish import GATES
from . import trial,study

HERE=Path(__file__).parent
OUTPUT=old.SCRATCH/'spring'/'plates'
WINDOWS={**GATES,'bulb':(18,[1360,383,82,60]), 'clasp':(18,[1522,321,89,70]),
         'curve':(18,[1522,365,67,86]),
         'bell':(10,[1344,343,172,108]), 'ferrule':(18,[1408,303,79,61]),
         'star':(32,[1403,380,50,31]), 'rim':(32,[1363,369,46,34]),
         'button':(14,[1505,661,100,86]),'handle':(14,[1530,574,63,102]), 'base':(7,[1464,600,200,143]),
         'reading':(1,[0,0,1664,936])}

TRAVEL={'raised':('beam',-12),'atlas':('beam',0),'lowered':('beam',12),
        'right':('brake',-12),'left':('brake',12)}
TRAVEL.update({k+'off':v for k,v in TRAVEL.items() if v[0]=='beam'})
REACHES={'short':70,'travel':76,'long':82}
DETAILS={
    'elbow':((526,236,-63),(325,58,87),70,4/3),
    'rear':((526,265,-76),(-74,-28,-115),64,4/3),
    'brake':((526,271,-45),(-30,11,101),55,4/3),
    'post':((526,85,-54),(-90,19,291),115,4/3),
    'grip':((526,76,-54),(-48,13,121),66,1.12),
    'press':((508,22.3,-25),(-39,51,95),35,4/3),
    'rose':((441.4,235.1,-18.35),(-33,-12,93),16,1.5),
    'poise':((565.8,209.7,-69.4),(43,27,210),91,4/3),
    **{gate:((554.4,225.7,-65.6),(14,-5,100),28,1.5) for gate in REACHES},
}
# The lamp and camera stand still. Turn one card about the room's
# vertical axis through a measured point on the enamel. This fixture is
# available on the optical bench only, never on a room camera.
CARDS={'west':-10,'westmid':-5,'glint':0,'eastmid':5,'east':10}
DETAILS.update({mode:DETAILS['rose'] for mode in CARDS})


def glint(s,degrees=0):
    """Reflect one narrow card in the blue. Bench diagnosis only.

    Both its position and direction are computed from the first fitting
    before the treatment is applied. The room rig is never given a card.
    """
    from mathutils import Vector as V
    from scenes.trial.lighting import panel
    camera=s.camera
    bpy.context.view_layer.update()
    _,offset,width,aspect=DETAILS['glint']
    v=V(((.55-.5)*width,(.5-.358)*width/aspect,-V(offset).length)).normalized()
    ray=camera.matrix_world.to_3x3()@v
    deps=bpy.context.evaluated_depsgraph_get()
    found,p,n,i,obj,m=s.ray_cast(deps,camera.location,ray)
    assert found and obj.name=='Spun shade', (obj.name if obj else None,p)
    assert 'Kiln blue' in obj.material_slots[obj.data.polygons[i].material_index].material.name
    bounce=ray.reflect(n)
    if degrees:
        from math import radians
        from mathutils import Matrix
        bounce=Matrix.Rotation(radians(degrees),3,'Y')@bounce
    center=p+bounce*117
    panel('Narrow card',center,p,(9,58),4250,(.91,.956,1))
    print('Card, target',list(center),list(p))
    return dict(angleDeg=degrees,centreMm=list(center),targetMm=list(p))


def rear(s):
    """The ordinary tent faces the dial. Put a narrow silk behind this
    one reverse bench view so that a reflected edge crosses the back.
    Position it from the flat back and hold it for the rounded one.
    """
    from math import radians
    from mathutils import Matrix,Vector as V
    from scenes.trial.lighting import panel
    wall=V((526,270,-82))
    reflected=(wall-s.camera.location).normalized().reflect(V((0,0,-1)))
    along=Matrix.Rotation(radians(6),3,'Y')@reflected
    panel('Reverse silk',wall+along*292,wall,(31,195),72000,(1,.936,.826))


def aim(s,mode):
    from mathutils import Matrix,Vector as V
    target,offset,span,aspect=DETAILS[mode]
    facing=V(offset).normalized()
    right=V((0,1,0)).cross(facing).normalized()
    c=s.camera
    c.matrix_world=Matrix((right,facing.cross(right),facing)).transposed().to_4x4()
    c.location=V(target)+V(offset)
    c.data.type='PERSP'
    c.data.lens=c.data.sensor_width*V(offset).length/span
    c.data.dof.focus_distance=V(offset).length
    s.render.resolution_y=round(s.render.resolution_x/aspect)

def snapshot(s):
    """Keep enough information to reject a change of viewpoint or rig."""
    def pose(p):
        return [list(row) for row in p.matrix_world]
    c=s.camera.data
    lens=[c.type,c.sensor_width,c.lens,c.ortho_scale,c.shift_x,c.shift_y,c.dof.use_dof,
          c.dof.focus_distance,c.dof.aperture_fstop]
    sources={lamp.name:[pose(lamp),lamp.data.type,lamp.data.energy,
                        getattr(lamp.data,'size',0),getattr(lamp.data,'size_y',0),
                        list(lamp.data.color)]
             for lamp in s.objects if lamp.type=='LIGHT'}
    return dict(pose=pose(s.camera),lens=lens,lights=sources)

class Stage:
    def __init__(self):
        self.mode=None

    def prepare(self,mode,width,args):
        if self.mode!=mode:
            camera,angle=TRAVEL.get(mode,(mode,args.settings['angleDeg']))
            if camera in CARDS or camera=='rose':
                host='hem'
            else:
                host={'press':'foot'}.get(camera,'pivot') if camera in DETAILS else camera
            self.settings={**args.settings,'angleDeg':angle}
            if mode in REACHES:
                self.settings['reachMm']=REACHES[mode]
            s=old.setup(host,'production',self.settings,width,args.samples,args.threads)
            if camera in DETAILS:
                aim(s,camera)
            if mode in CARDS:
                self.card=glint(s,CARDS[mode])
            if mode=='rear':
                rear(s)
            self.mode=mode
            self.scene=s
            self.root=s.objects['Reading lamp · pedestal']
            self.size=(s.render.resolution_x,s.render.resolution_y)
            l=s.camera.data
            self.film=(l.sensor_width,l.shift_x,l.shift_y)
            self.stock=[(part,part.data,list(part.data.materials)) for part in self.root.children_recursive if part.get('partId')]
            self.mods=[(m,m.show_render,m.show_viewport) for p,d,t in self.stock for m in p.modifiers]
            self.originals={item for ids in (bpy.data.meshes,bpy.data.curves,bpy.data.materials)
                            for item in ids}
            if self.settings['angleDeg'] and mode in ('dawn','night'):
                study.aim_light(self.root,s.objects['Reading lamp'])
        else:
            s=self.scene
            for m,rs,vs in self.mods:
                m.show_render=rs
                m.show_viewport=vs
            s.render.resolution_x,s.render.resolution_y=self.size
            l=s.camera.data
            l.sensor_width,l.shift_x,l.shift_y=self.film
            for part,oldmesh,materials in self.stock:
                if part.data!=oldmesh:
                    part.data=oldmesh
                assert len(part.material_slots)==len(materials)
                for slot,mat in zip(part.material_slots,materials):
                    if slot.material!=mat:
                        slot.material=mat
            for ids in (bpy.data.meshes,bpy.data.curves,bpy.data.materials):
                unused=[item for item in ids if item not in self.originals and not item.users]
                if unused:
                    bpy.data.batch_remove(ids=unused)
        bpy.context.view_layer.update()
        return s,self.root

def central_ray(scene):
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    lamp=scene.objects['Reading lamp']
    origin=lamp.matrix_world.translation
    axis=lamp.matrix_world.to_3x3()@Vector((0,0,-1))
    deps=bpy.context.evaluated_depsgraph_get()
    found,p,_,_,obj,_=scene.ray_cast(deps,origin,axis)
    assert found and obj.name in ('Sheet','Sheet.001'),obj.name if obj else None
    def uv(t):
        result=world_to_camera_view(scene,scene.camera,t)
        return [result.x,1-result.y]
    return dict(hitMm=list(p),originMm=list(origin),panelW=lamp.data.energy,
                lens=[uv(origin),uv(p)],page=obj.name)


def shot(spec,args,pinned,setup):
    start=monotonic()
    stage,gate,version=spec.split(':')
    assert all(s.replace('-','').isalnum() for s in (stage,gate,version))
    name=f'{stage}-{gate}-{version}'
    if args.tag:
        name=args.tag+'-'+name
    if stage in ('bench','motion'):
        assert (gate in TRAVEL) if stage=='motion' else (gate in old.SHOTS or gate in DETAILS)
        width=args.width or 1440
        mode=gate
    else:
        assert stage in ('dawn','night') and gate in WINDOWS
        width=1664
        mode=stage
    base=OUTPUT/name
    print('START',name,flush=True)
    switched=stage=='motion' and TRAVEL[gate][0]=='beam'
    if switched:
        from . import switch
        if version!='revised':
            raise ValueError('The midnight controls use the second fitting')
        setup.mode=None
        setup.settings={**args.settings,'angleDeg':TRAVEL[gate][1]}
        state='off' if gate.endswith('off') else 'on'
        s,readings=switch.prepare(state,setup.settings,width,args.samples,args.threads)
    else:
        s,root=setup.prepare(mode,width,args)
        trial.apply(root,version)
    bpy.context.view_layer.update()
    if stage in ('dawn','night'):
        factor,rect=WINDOWS[gate]
        factor=args.factor or factor
        reg=register(s,{'factor':factor,'rect':rect})
        w,h=rect[2]*factor,rect[3]*factor
    else:
        w,h=s.render.resolution_x,s.render.resolution_y
        reg={'paddingLTRB':[0]*4,'maxErrorPx':0}
    selected=cycles_device.configure(s,pinned['backend'] if pinned else None)
    if pinned and selected!=pinned:
        raise RuntimeError('Mismatched hardware')
    report=dict(name=name,width=w,height=h,registration=reg,samples=args.samples,
                angle=setup.settings['angleDeg'],device=selected,mode=s.cycles.device,seed=s.cycles.seed,
                denoise=s.cycles.use_denoising,blender=bpy.app.version_string,engine=s.render.engine,
                view=s.view_settings.view_transform,look=s.view_settings.look,ev=s.view_settings.exposure)
    report.update(fixture=snapshot(s),settings=setup.settings,
                  treatment=trial.treatment(version))
    if mode in CARDS:
        report['card']=setup.card
    if switched:
        report['beam']=dict(central_ray(s),readings=readings,state=state)
        print('Measured',report['beam'],flush=True)
    print('Built',round(monotonic()-start,1),'s',w,h,s.cycles.device,flush=True)
    if args.check:
        return selected
    raw=base.with_suffix('.buffer.png')
    s.render.filepath=str(raw)
    ts=monotonic()
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    report['renderSec']=round(monotonic()-ts,2)
    save_pixels(raw,base.with_suffix('.png'),report)
    report['elapsed']=round(monotonic()-start,2)
    raw.unlink()
    base.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
    print('DONE',name,report['elapsed'],report['renderSec'],selected,flush=True)
    return selected

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jobs',nargs='+')
    parser.add_argument('--samples',type=int,default=24)
    parser.add_argument('--threads',type=int,default=3,choices=range(1,5))
    edit=parser.add_mutually_exclusive_group()
    edit.add_argument('--angle',type=float,default=0)
    edit.add_argument('--settings',type=Path,help='JSON file from the original adjustment page')
    parser.add_argument('--tag',default='')
    parser.add_argument('--width',type=int)
    parser.add_argument('--factor',type=int)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    if args.tag and not args.tag.replace('-','').isalnum():
        parser.error('Invalid tag')
    if args.settings:
        if any(name.split(':')[1] in REACHES for name in args.jobs):
            parser.error('The three bar cameras set reach. Choose bench:profile for custom settings.')
        args.settings=study.resolve(json.loads(args.settings.read_text(encoding='utf-8-sig')))
    else:
        args.settings=study.resolve({'angleDeg':args.angle})
    if args.settings!=study.DEFAULTS and any(name.startswith('motion:') for name in args.jobs):
        parser.error('Motion cameras use fixed settings. Choose bench:beam to test another pose.')
    if args.settings!=study.DEFAULTS and not args.tag:
        args.tag='custom'
    assert __debug__ and args.samples>0
    OUTPUT.mkdir(exist_ok=True,parents=True)
    hardware=None
    setup=Stage()
    for job in args.jobs:
        hardware=shot(job,args,hardware,setup)
if __name__=='__main__':
    main()
