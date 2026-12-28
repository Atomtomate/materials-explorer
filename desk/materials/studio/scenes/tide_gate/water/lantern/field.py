"""One model-10 fixture, paired shots on the exact dock eye. Never render a full frame."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import module as lamp

HERE=Path(__file__).resolve().parent
SCRATCH=Path('D:/Constellate-render-cache/TideGate/water/lantern')
MODEL=SCRATCH/'model-10'
BORDER=[504,400,1024,576]
FIT='wall ledge smalt octant kite cartridge'.split()
DETAIL='pivots meridians valve staff buoys stand cleat reader'.split()
CRAFT=('transit sockets high spillway wake slivers azure wick rain hill spring launch bracket '
       'footlight whitewater turnwake abutment roses boarding race ridge petals departure '
       'tracery torrent loggia cleatlight').split()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path,record):
    path.write_text(json.dumps(record,indent=2,ensure_ascii=False,allow_nan=False,
          default=lambda v:v.tolist() if isinstance(v,np.ndarray) else v.item())+'\n',encoding='utf-8')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def assemble(mood,clip=BORDER,seed=1827,samples=40):
    code=MODEL/'code'
    ref=read(MODEL/(mood+'.json' if mood!='day' else 'day-test.json'))
    sys.path.insert(0,str(code))
    from scenes.tide_gate import expose
    assert Path(expose.__file__).resolve().is_relative_to(code)
    args=SimpleNamespace(view='inlet',width=1024,seed=seed,samples=samples,bounces=5,
               groups=True,ev=0.,lamps=['all'],without=[],control=[],
               fit=FIT,fittings=DETAIL,craft=CRAFT,crop=clip,
               focus='chord',spectrum='quiet',sub=4,flux_seed=609)
    # Frozen expose.assemble calls cycles_device.configure immediately after reset.
    scene,rec=expose.assemble(args,mood,ref['device'])
    state=json.loads(json.dumps(rec))
    for k in ('mood','view','camera','device','version','volumeBounces','lights',
              'exposure','clampIndirect','natural','fit','fittings','craft','source',
              'objects','materials','faces','vertices'):
        assert ref[k]==state[k],(k,'held configuration changed')
    assert state['fullSize']==ref['size'] and state['clip']==clip
    if mood!='day':
        assert state['lightgroups']==ref['lightgroups']
        for k in ('water','focusing'):
            assert ref['parts'][k]==state['parts'][k],k
        for ext in ('.png','.exr'):
            file=mood+ext
            assert digest(MODEL/file)==ref['files'][file]
    assert state['parts']['water']['smalt']
    assert state['parts']['focusing']['spectrum']=='quiet'
    assert state['parts']['focusing']['measure']['sub']==4
    if mood=='day':
        assert not any(state['lights'].values())
    assert scene['tideBuoys']==(mood in ('dawn','night'))
    assert scene.camera.data.lens==32. and scene.camera.data.sensor_width==36.
    return scene,rec,expose


def fingerprint(obj):
    m=obj.data
    xyz=np.empty((len(m.vertices),3),dtype=np.float32)
    n=np.empty_like(xyz)
    m.vertices.foreach_get('co',xyz.ravel())
    m.vertex_normals.foreach_get('vector',n.ravel())
    return sha256(xyz.tobytes()+n.tobytes()).hexdigest()


def held(scene,expose):
    names=('Water · Open tide','Water · Limestone','Water · Cobalt rim','Water · Star rule')
    return dict(view=expose.signatures(scene),boundary={name:fingerprint(scene.objects[name]) for name in names},
                fixtures={o.name:(o.lightgroup,o.data.energy) for o in scene.objects if o.type=='LIGHT'})


def mesh_check(group,scene):
    r=[]
    faces=0
    for o in group.objects:
        assert o.type=='MESH' and o.lightgroup=='Buoys' and o.get('tideCircuit')=='Buoys'
        assert all(getattr(o,'visible_'+key) for key in ('camera','glossy','transmission','shadow','diffuse','volume_scatter'))
        assert not o.data.validate() and all(f.area>1.e-10 for f in o.data.polygons)
        faces+=len(o.data.polygons)
        r.extend([tuple(o.matrix_world@v.co) for v in o.data.vertices])
    pts=np.asarray(r)
    lo,hi=pts.min(0),pts.max(0)
    assert hi[2]<-.060
    # Zero plane is not the clearance reference. The lower wave envelope is.
    assert hi[0]<lamp.SEAT[0]+1.e-5
    lens=scene.objects[lamp.LIGHT]
    assert len(lens.data.polygons)==1
    assert lens.data.polygons[0].normal.dot(lamp.F)>.99999
    assert abs(lens.data.polygons[0].area-np.prod(lamp.LENS))<1.e-7
    added=set(group.objects)
    # Vertices and indices are transformed to world coordinates for the BVH.
    deps=bpy.context.evaluated_depsgraph_get()
    def tree(obj):
        obj=obj.evaluated_get(deps)
        return BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],
                  [list(f.vertices) for f in obj.data.polygons],all_triangles=False)
    bodies={o.name:tree(o) for o in group.objects}
    candidates=[]
    contact={}
    sideGap={}
    minimum={}
    for o in scene.objects:
        if o in added or o.type!='MESH' or o.hide_render or o.name=='Water · Open tide':
            continue
        ev=o.evaluated_get(deps)
        bounds=np.array([tuple(ev.matrix_world@Vector(v)) for v in ev.bound_box])
        if (bounds.min(0)>hi+.012).any() or (bounds.max(0)<lo-.012).any():
            continue
        candidates.append(o.name)
        if o.name in ('Water · Limestone','Water · Stair core'):
            # The frozen two masonry meshes share a flat west cheek. Four
            # plate corners touch both, no fixture vertex goes into either.
            sideGap[o.name]=min((ev.matrix_world@v.co).x for v in ev.data.vertices)-hi[0]
            assert abs(sideGap[o.name])<2.e-6,sideGap
        other=tree(o)
        for k,v in bodies.items():
            overlap=v.overlap(other)
            if overlap:
                contact[o.name]=contact.get(o.name,0)+len(overlap)
        if o.name in ('Water · Sounding 11.6 m','Water · Limestone'):
            minimum[o.name]=min(other.find_nearest(Vector(pt))[3] for pt in pts)
    assert set(contact)<=set(sideGap) and len(sideGap)==2,contact
    assert minimum['Water · Limestone']<1.e-5,minimum
    assert minimum.get('Water · Sounding 11.6 m',1.)>.01,minimum
    # The only contact allowed is the coplanar plate on the fourth cheek.
    seatPts=pts[pts[:,0]>lamp.SEAT[0]-.00001]
    assert len(seatPts)==4 and (seatPts[:,1]>5.38).all() and (seatPts[:,2]<-.96).all()
    return dict(bounds=[lo,hi],faces=faces,vertices=len(pts),waveMargin_m=-.060-hi[2],
                reactiveHeight_m=hi[2],apertureNormal=tuple(lens.data.polygons[0].normal),
                apertureArea=lens.data.polygons[0].area,possibleNeighbours=candidates,
                contacts=contact,minVertexSeparation=minimum,seatContact=seatPts,cheekGap=sideGap,
                staffPlanGap_m=4.2-.164-hi[0],fingerprints={o.name:fingerprint(o) for o in group.objects})


def switch_check(s,budget):
    orig=s['tideMood'],s['tideBuoys']
    mat=bpy.data.materials[lamp.LIGHT]
    shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    tests=[]
    for mood in ('day','dawn','night'):
        for active in (False,True):
            for state in ('control','field'):
                s['tideMood'],s['tideBuoys']=mood,active
                check=lamp.set_state(s,state,budget=budget)
                lit=state=='field' and bool(active) and mood in ('dawn','night')
                assert check['lit']==lit
                strength=shader.inputs['Emission Strength'].default_value
                assert (strength>0.)==lit
                for m in bpy.data.materials:
                    if not m.name.startswith(lamp.PREFIX) or m==mat:
                        continue
                    assert next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value==0.
                tests.append([mood,active,state,strength])
    s['tideMood'],s['tideBuoys']=orig
    lamp.set_state(s,'control',budget=budget)
    return tests


def render(s,r,expose,path,tag):
    assert not (path/(tag+'.json')).exists(),tag
    assert not (path/(tag+'.png')).exists(),tag
    before=expose.signatures(s)
    layer=s.view_layers[0]
    layer.use_pass_position=True
    layer.use_pass_normal=True
    layer.update_render_passes()
    expose.compositor(s,path,tag,('Buoys',),False,True)
    g=s.compositing_node_group
    node=next(n for n in g.nodes if n.bl_idname=='CompositorNodeRLayers')
    for key in ('Position','Normal'):
        out=g.nodes.new('CompositorNodeOutputFile')
        out.directory,out.file_name=str(path),tag+'-'+key
        out.format.file_format='OPEN_EXR_MULTILAYER'
        out.format.color_depth,out.format.exr_codec='32','NONE'
        out.file_output_items.new('RGBA','Linear')
        g.links.new(node.outputs[key],out.inputs['Linear'])
    s.render.filepath=str(path/(tag+'.png'))
    assert expose.signatures(s)==before
    start=time.monotonic()
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    time_s=time.monotonic()-start
    files=[tag+k for k in ('.png','.exr','-print.exr','-Buoys.exr','-Position.exr','-Normal.exr')]
    r.update(tag=tag,timeWithQueue_s=round(time_s,3),files={k:digest(path/k) for k in files})
    write(path/(tag+'.json'),r)
    print('Printed',tag,round(time_s,3),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest',type=Path,default=SCRATCH)
    parser.add_argument('--mood',choices=['night','dawn','day'],default='night')
    parser.add_argument('--samples',type=int,default=40)
    parser.add_argument('--seed',type=int,default=1827)
    parser.add_argument('--shots',nargs='*',choices=['dark','lit'],default=[])
    parser.add_argument('--budget',type=float,default=lamp.BUDGET)
    parser.add_argument('--suffix',default='')
    a=parser.parse_args()
    a.dest.mkdir(exist_ok=True,parents=True)
    scene,record,expose=assemble(a.mood,BORDER,a.seed,a.samples)
    initial=held(scene,expose)
    counts=lambda:(len(scene.objects),len(bpy.data.meshes),len(bpy.data.collections),len(bpy.data.materials))
    baseline=counts()
    lamp.build(scene,'control',budget=a.budget)
    bpy.context.view_layer.update()
    group=bpy.data.collections[lamp.GROUP]
    assert len(group.objects)==2
    checks=mesh_check(group,scene)
    tests=switch_check(scene,a.budget)
    assert held(scene,expose)==initial
    record.update(geometry=checks,switches=tests,held=initial,
            addedSources={k:digest(HERE/k) for k in ('module.py','field.py')})
    print('Seat and clearance',checks['contacts'],checks['minVertexSeparation'],checks['waveMargin_m'],flush=True)
    for key in a.shots:
        tag=a.mood+'-'+key+a.suffix
        info=lamp.set_state(scene,'field' if key=='lit' else 'control',budget=a.budget)
        bpy.context.view_layer.update()
        assert held(scene,expose)==initial
        assert {o.name:fingerprint(o) for o in group.objects}==checks['fingerprints']
        assert info['lit']==bool(key=='lit' and a.mood!='day')
        r=dict(record,lamp=info)
        render(scene,r,expose,a.dest,tag)
    lamp.restore(scene)
    bpy.context.view_layer.update()
    assert counts()==baseline and held(scene,expose)==initial
    record.update(restored=baseline)
    write(a.dest/(a.mood+'-check'+a.suffix+'.json'),record)
    print('Restored',baseline,flush=True)


if __name__=='__main__':
    main()
