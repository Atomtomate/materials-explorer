"""Small model-13 border, same camera and emitter budget in every comparison."""
from pathlib import Path
from types import SimpleNamespace
import argparse
import hashlib
from importlib import import_module
import json
import sys
import time
import bpy
import numpy as np
import bound

HERE = Path(__file__).resolve().parent
ROOT = Path('D:/Constellate-render-cache/TideGate/water/lee')
COPY = ROOT/'model-13'
BORDER = [548,380,1024,576]
FIT = 'drift ledge smalt pairedglass kite cartridge'.split()
DETAIL = 'pivots meridians valve staff buoys stand cleat reader'.split()
CRAFT = ('transit sockets high spillway wake slivers azure wick rain hill spring launch bracket '
         'footlight whitewater turnwake abutment roses boarding race ridge petals departure '
         'tracery torrent loggia cleatlight breakers foils causeway limb sight bow belts '
         'inspection wetfoot seated outboard fetch crossing moor firstwatch pools whipping').split()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def dump(path,record):
    path.write_text(json.dumps(record,indent=2,ensure_ascii=False,allow_nan=False,
          default=lambda v:v.tolist() if isinstance(v,np.ndarray) else v.item())+'\n',encoding='utf-8')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def assemble(mood, bend, crop=BORDER):
    sys.path.insert(0,str(COPY/'code'))
    from scenes.tide_gate import expose
    assert Path(expose.__file__).resolve().is_relative_to(COPY/'code')
    base = read(COPY/'day-test.json')
    args = SimpleNamespace(view='inlet',width=1024,seed=1827,samples=40,bounces=5,
               groups=True,ev=0.,lamps=['all'],without=[],control=[],
               fit=FIT,fittings=DETAIL,craft=CRAFT,crop=crop,linear_print=True,
               focus='ripple',spectrum='quiet',sub=4,flux_seed=609,water_bend=bend,
               dawn_key=[21.,8.2])
    # The frozen scene calls cycles_device.configure immediately after its factory reset.
    s,record = expose.assemble(args,mood,base['device'])
    r = json.loads(json.dumps(record))
    for k in ('view','camera','device','version','seed','volumeBounces','exposure','clampIndirect',
              'fit','fittings','craft','lightgroups'):
        assert r[k]==base[k],(k,'held configuration changed')
    assert r['fullSize']==base['size']==[1024,576] and r['clip']==crop and r['samples']==40
    source = base['source'].copy()
    if not bend:
        del source['bent.py']
    assert source==r['source'],set(source)^set(r['source'])
    part = r['parts']
    w = part['water']
    assert w['smalt'] and w['shadowApproximation']==(not bend)
    assert w['ior']==1.333 and w['seconds']==0. and w['moving']
    assert part['causeway']['profile']=='arc'
    assert part['openSea']==base['parts']['openSea']
    assert part['focusing']['harmonics']==base['parts']['focusing']['harmonics']
    assert part['focusing']['spectrum']=='quiet' and part['focusing']['mode']=='ripple'
    if bend:
        assert part['bent']==base['parts']['bent']
    if mood=='day':
        for k in ('lights','natural','objects','materials','vertices','faces'):
            assert r[k]==base[k],k
        assert not any(r['lights'].values()) and not part['inspection']['lit']
        assert not any(o.data.energy for o in s.objects if o.type=='LIGHT'
                       and o.name!=r['natural']['source'])
    if mood=='dawn':
        assert r['natural']['azimuth']==21 and r['natural']['elevation']==8.2
        assert part['inspection']['budget']==68 and part['inspection']['lit']
    r['settings']=dict(linearPrint=True,waterBend=bend,sub=4,fluxSeed=609,dawnKey=[21.,8.2])
    return s,r,expose


def fingerprint(obj):
    m=obj.data
    xyz=np.empty((len(m.vertices),3),dtype=np.float32)
    n=np.empty_like(xyz)
    m.vertices.foreach_get('co',xyz.ravel())
    m.vertex_normals.foreach_get('vector',n.ravel())
    return hashlib.sha256(xyz.tobytes()+n.tobytes()).hexdigest()


def graph_key(scene):
    g=scene.objects[bound.SEA].data.materials[0].node_tree
    def value(port):
        a=getattr(port,'default_value',None)
        if a is None or isinstance(a,(int,float,str)):
            return a
        if hasattr(a,'name'):
            return a.name
        return tuple(a)
    uid=lambda p:(p.node.name,p.identifier)
    nodes=[(n.name,n.label,n.bl_idname,getattr(n,'operation',''),getattr(n,'interpolation_type',''),
            [value(p) for p in n.inputs]) for n in g.nodes]
    links=sorted((uid(k.from_socket),uid(k.to_socket)) for k in g.links)
    return dict(count=len(nodes),links=len(links),sha=hashlib.sha256(
        json.dumps((nodes,links),ensure_ascii=False).encode()).hexdigest())


def held(scene,expose):
    names=('Water · Open tide','Water · Limestone','Water · Cobalt rim','Water · Star rule',
           'T0 · Causeway · Lapis return','Water · Inspection · Milk glass')
    graph,bump,_=bound.inspect(scene)
    glass,=(n for n in graph.nodes if n.type=='BSDF_GLASS')
    active,=(n for n in graph.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    assert not glass.inputs['Roughness'].is_linked
    assert glass.inputs['Normal'].is_linked
    assert active.inputs['Volume'].is_linked
    film=dict(index=glass.inputs['IOR'].default_value,roughness=glass.inputs['Roughness'].default_value,
       normal=glass.inputs['Normal'].links[0].from_node.label,
       filterWidth=bump.inputs['Filter Width'].default_value,scale=bump.inputs['Distance'].default_value,
       distribution=glass.distribution,surface=active.inputs['Surface'].links[0].from_node.type,
       medium=active.inputs['Volume'].links[0].from_node.type)
    return dict(view=expose.signatures(scene),boundary={name:fingerprint(scene.objects[name]) for name in names},
        fixtures={o.name:(o.lightgroup,o.data.energy) for o in scene.objects if o.type=='LIGHT'},
        counts=[len(scene.objects),len(bpy.data.materials),len(bpy.data.meshes)],film=film)


def mesh(scene,r,dest):
    """The actual triangulation can be replayed without Blender."""
    sea=scene.objects[bound.SEA]
    assert sea.matrix_world.is_identity
    m=sea.data
    m.calc_loop_triangles()
    def rows(collection,key,dtype):
        tab=np.empty((len(collection),3),dtype=dtype)
        collection.foreach_get(key,tab.ravel())
        return tab
    xyz=rows(m.vertices,'co',np.float32)
    normals=rows(m.vertex_normals,'vector',np.float32)
    triangles=rows(m.loop_triangles,'vertices',np.int32)
    spec=dict(tide=hashlib.sha256(xyz.tobytes()+normals.tobytes()+triangles.tobytes()).hexdigest(),
        width=scene.cycles.filter_width,sampling=scene.cycles.pixel_filter_type,
        roughness=r['held']['film']['roughness'],bump={'Filter Width':r['held']['film']['filterWidth']})
    if (dest/'boundary.json').is_file():
        assert read(dest/'boundary.json')['spec']==spec
    else:
        np.savez(dest/'boundary.npz',xyz=xyz,normals=normals,triangles=triangles)
        dump(dest/'boundary.json',dict(spec=spec,source=r['source'],water=r['parts']['water'],
             focus=r['parts']['focusing'],natural=r['natural'],camera=r['camera'],shape=r['fullSize'],
             crop=r['clip']))
    return spec


def render(s,r,expose,path,tag):
    assert not any((path/(tag+k)).exists() for k in ('.png','.exr','.json'))
    before=expose.signatures(s)
    layer=s.view_layers[0]
    layer.use_pass_position=True
    layer.use_pass_normal=True
    layer.update_render_passes()
    expose.compositor(s,path,tag,('Natural','Buoys'),False,True)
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
    files=[tag+k for k in ('.png','.exr','-print.exr','-Natural.exr','-Buoys.exr','-Position.exr','-Normal.exr')]
    r.update(tag=tag,timeWithQueue_s=round(time_s,3),files={k:digest(path/k) for k in files})
    dump(path/(tag+'.json'),r)
    print('Printed',tag,round(time_s,3),flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dest',type=Path,default=ROOT)
    p.add_argument('--mood',choices=['day','dawn','night'],default='day')
    p.add_argument('--straight',action='store_true')
    p.add_argument('--case',nargs='+',choices=['quiet','bound','sheltered','pocket','directional','swell'],required=True)
    p.add_argument('--check',action='store_true')
    a=p.parse_args()
    folder=a.dest.resolve()
    folder.mkdir(exist_ok=True,parents=True)
    s,r,expose=assemble(a.mood,not a.straight)
    original=r['originalGraph']=graph_key(s)
    base=r['held']=held(s,expose)
    assert base['film']['surface']==('MIX_SHADER' if a.straight else 'BSDF_GLASS')
    r['mesh']=mesh(s,r,folder)
    print('Source',len(r['source']),'files. Mesh',r['mesh'],'film',base['film'],flush=True)
    for case in a.case:
        tag=a.mood+'-'+case
        operation=None if case=='quiet' else import_module(case)
        info=dict(state='unchanged',lights=0,nodes=0,objects=0)
        inputs=['run.py','bound.py']
        if operation:
            try:
                info=operation.build(s)
                bpy.context.view_layer.update()
                operation.restore(s)
                bpy.context.view_layer.update()
                assert graph_key(s)==original and held(s,expose)==base
                assert operation.build(s)==info
            except Exception:
                print('Installation failed',case,flush=True)
                raise
            inputs+=[case+'.py',*getattr(operation,'SOURCES',())]
        bpy.context.view_layer.update()
        assert held(s,expose)==base
        graph=graph_key(s)
        assert graph['count']==original['count']+info['nodes']
        rec=dict(r,case=case,graph=graph,change=info,inputs={k:digest(HERE/k) for k in inputs})
        print(tag,info,flush=True)
        if not a.check:
            render(s,rec,expose,folder,tag)
        if operation:
            operation.restore(s)
            bpy.context.view_layer.update()
        assert graph_key(s)==original and held(s,expose)==base
        dump(folder/(tag+'-check.json'),dict(case=case,restored=graph_key(s),held=base,installed=graph,
                                             change=info,inputs=rec['inputs']))
        print('Restored',tag,original,flush=True)


if __name__=='__main__':
    main()
