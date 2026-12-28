"""One full photographic gate. Only the viewpoint varies within each lighting state."""
from argparse import ArgumentParser
from contextlib import nullcontext
import hashlib
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace
import bpy
import numpy as np
from mathutils import Vector
import module as visit

HERE=Path(__file__).resolve().parent
ROOT=Path('D:/Constellate-render-cache/TideGate/water/visitor')
MODEL=ROOT/'model-13'
SHELF=((-0.601,1.467,2.369),(2.58,4.54,-.307),38.)
sys.path.insert(0,str(HERE.parent/'lee'))
import run as checks
from run import read,dump,digest
sys.path.insert(0,str(MODEL/'code'))
from scenes.tide_gate import expose

assert Path(expose.__file__).resolve().is_relative_to(MODEL/'code')
KEYS=('view','camera','device','version','seed','samples','volumeBounces','exposure','clampIndirect',
      'size','lights','natural','fit','fittings','craft','lightgroups','objects','materials','vertices',
      'faces','source')


def inventory(s,dest):
    """World bounds of visible meshes. Used to check physical clearance on the dock."""
    if (dest/'bounds.json').exists():
        return
    result={}
    graph=bpy.context.evaluated_depsgraph_get()
    for obj in s.objects:
        if obj.type!='MESH' or obj.hide_render:
            continue
        ev=obj.evaluated_get(graph)
        corners=np.array([tuple(ev.matrix_world@Vector(p)) for p in ev.bound_box])
        lo,hi=corners.min(0),corners.max(0)
        if lo[0]>9 or hi[0]<-9 or lo[1]>11 or hi[1]<-6 or hi[2]<-.4:
            continue
        result[obj.name]=dict(lo=lo,hi=hi,vertices=len(ev.data.vertices),
            collection=[c.name for c in obj.users_collection],visible=ev.visible_camera)
    dump(dest/'bounds.json',result)


def build(mood,name,proposal):
    base=read(MODEL/(mood+'.json'))
    before=expose.VIEWS
    original=before.copy()
    assert before['shelf']==SHELF and len(base['source'])==95
    args=SimpleNamespace(view=name,width=1024,seed=1827,samples=40,bounces=5,
               groups=True,ev=0.,lamps=['all'],without=[],control=[],
               fit=checks.FIT,fittings=checks.DETAIL,craft=checks.CRAFT,crop=None,linear_print=True,
               focus='ripple',spectrum='quiet',sub=4,flux_seed=609,water_bend=True,
               dawn_key=[21.,8.2])
    if name=='shelf':
        assert proposal is None
        context=nullcontext(SHELF)
    else:
        context=visit.register(expose,name,proposal)
    with context as pose:
        # The model-13 host resets the scene and immediately calls cycles_device.configure.
        scene,state=expose.assemble(args,mood,base['device'])
        r=json.loads(json.dumps(state))
        bpy.context.view_layer.update()
        assert r['view']==name and visit.coordinates(r['camera'])==pose
    assert expose.VIEWS is before and expose.VIEWS==original
    for key in KEYS[2:]:
        assert r[key]==base[key],key
    for key in ('water','causeway','openSea','focusing','bent','inspection','port','quay'):
        assert r['parts'][key]==base['parts'][key],key
    c=scene.camera
    assert c.data.type=='PERSP' and c.data.sensor_fit=='HORIZONTAL' and c.data.sensor_width==36.
    assert not c.data.dof.use_dof and c.data.shift_x==0. and c.data.shift_y==0.
    assert not scene.render.use_border
    assert bool(r['parts']['inspection']['lit'])==(mood!='day')
    if mood=='day':
        assert not any(r['lights'].values())
        assert not any(o.data.energy for o in scene.objects if o.type=='LIGHT'
                       and o.name!=r['natural']['source'])
    else:
        assert all(r['lights'].values()) and r['parts']['inspection']['budget']==68.
    held=checks.held(scene,expose)
    assert held['film']['surface']=='BSDF_GLASS'
    assert r['parts']['water']['ior']==1.333 and not r['parts']['water']['shadowApproximation']
    assert np.allclose(pose[0],c.matrix_world.translation,atol=1.e-6)
    assert np.allclose((Vector(pose[1])-Vector(pose[0])).normalized(),
              c.matrix_world.to_quaternion()@Vector((0.,0.,-1.)),atol=1.e-6)
    state=dict(r,held=held,graph=checks.graph_key(scene),matrix=np.array(c.matrix_world),
        restored=dict(before=original,after=expose.VIEWS,sameMapping=True),
        gate=dict(width=c.data.sensor_width,type=c.data.type,fit=c.data.sensor_fit,
                  shift=[c.data.shift_x,c.data.shift_y],clip=[c.data.clip_start,c.data.clip_end]),
        settings=dict(waterBend=True,spectrum='quiet',focus='ripple',sub=4,
                      linearPrint=True,dawnKey=[21.,8.2],fluxSeed=609),
        reference=digest(MODEL/(mood+'.json')),
        study={k:digest(HERE/k) for k in ('photo.py','module.py','../lee/run.py','../lee/bound.py')})
    return scene,state


def outputs(s,dest,tag):
    layer=s.view_layers[0]
    layer.use_pass_position=True
    layer.use_pass_normal=True
    families=('Glossy','Transmission')
    components=('Color','Direct','Indirect')
    for family in families:
        for part in components:
            setattr(layer,'use_pass_'+family.lower()+'_'+part.lower(),True)
    layer.update_render_passes()
    expose.compositor(s,dest,tag,('Natural','Buoys'),False,True)
    g=s.compositing_node_group
    node=next(n for n in g.nodes if n.bl_idname=='CompositorNodeRLayers')
    filenames=[tag+x for x in ('.png','.exr','-print.exr','-Natural.exr','-Buoys.exr')]
    for key in ['Position','Normal']+[a+' '+b for a in families for b in components]:
        assert node.outputs[key].enabled
        out=g.nodes.new('CompositorNodeOutputFile')
        out.directory,out.file_name=str(dest),tag+'-'+key.replace(' ','')
        out.format.file_format='OPEN_EXR_MULTILAYER'
        out.format.color_depth,out.format.exr_codec='32','NONE'
        out.file_output_items.new('RGBA','Linear')
        g.links.new(node.outputs[key],out.inputs['Linear'])
        filenames.append(out.file_name+'.exr')
    return filenames


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--dest',default=ROOT,type=Path)
    p.add_argument('--moods',nargs='+',choices=['day','dawn'],default=['day','dawn'])
    p.add_argument('--name',default='shelf')
    p.add_argument('--pose',type=Path,help='A JSON object containing the VIEWS tuple in camera')
    p.add_argument('--check',action='store_true')
    a=p.parse_args()
    dest=a.dest.resolve()
    dest.mkdir(exist_ok=True,parents=True)
    if not a.name.isalnum() or (a.name=='shelf')!=(a.pose is None):
        p.error('Choose an untouched shelf or a new alphanumeric key with a pose')
    proposal=read(a.pose)['camera'] if a.pose else None
    for mood in a.moods:
        tag=mood+'-'+a.name
        base=tag+('-check' if a.check else '')
        if any((dest/(base+ext)).exists() for ext in ('.json','.png','.exr')):
            raise FileExistsError(base)
        s,r=build(mood,a.name,proposal)
        if a.pose:
            r['poseFile']=a.pose.name
            r['poseHash']=digest(a.pose)
        inventory(s,dest)
        print('Camera',r['camera'],'restored and checked',r['held']['film'],flush=True)
        if not a.check:
            sources=outputs(s,dest,tag)
            s.render.filepath=str(dest/(tag+'.png'))
            start=time.monotonic()
            assert 'FINISHED' in bpy.ops.render.render(write_still=True)
            r['timeWithQueue_s']=round(time.monotonic()-start,3)
            r['files']={k:digest(dest/k) for k in sources}
            assert checks.graph_key(s)==r['graph'] and checks.held(s,expose)==r['held']
            print('Printed',tag,r['timeWithQueue_s'],flush=True)
        r['tag']=base
        dump(dest/(base+'.json'),r)


if __name__=='__main__':
    main()
