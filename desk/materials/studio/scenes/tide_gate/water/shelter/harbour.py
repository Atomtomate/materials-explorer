"""Private, read-only model-9 build and physical light-path observations.

From Studio use python -B -u -m cycles_device scenes/tide_gate/water/shelter/harbour.py.
Only the explicitly requested crop is rendered. The full model stays out of the repo.
"""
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

HERE=Path(__file__).resolve().parent
SCRATCH=Path("D:/Constellate-render-cache/TideGate/water/shelter")
MODEL=SCRATCH/"model-9"
BORDER=[544,396,1024,576]
FIT="wall ledge smalt octant kite cartridge".split()
DETAIL="pivots meridians valve staff buoys stand cleat reader".split()
CRAFT=("transit sockets high spillway wake slivers azure wick rain hill spring launch bracket "
       "footlight whitewater turnwake abutment roses ports race ridge petals").split()


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def read(file):
    return json.loads(file.read_text(encoding="utf-8"))


def dump(file,record):
    file.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n',encoding="utf-8")


def assemble(model=MODEL,crop=BORDER,*,mood='day',pin=None):
    ref=read(model/(mood+'.json'))
    code=model/"code"
    sys.path.insert(0,str(code))
    from scenes.tide_gate import expose
    assert Path(expose.__file__).resolve().is_relative_to(code)
    args=SimpleNamespace(view='inlet',width=1024,seed=1827,samples=ref['samples'],bounces=5,
                         groups=True,ev=0.,lamps=['all'],without=[],control=[],
                         fit=FIT,fittings=DETAIL,craft=CRAFT,crop=crop,
                         focus='chord',spectrum='quiet',sub=4,flux_seed=609)
    # Frozen expose.assemble resets Blender and immediately configures it.
    scene,rec=expose.assemble(args,mood,pin)
    state=json.loads(json.dumps(rec))
    for k in ('mood','view','camera','device','version','seed','samples','volumeBounces','lights',
              'exposure','clampIndirect','natural','fit','fittings','craft','source','lightgroups',
              'objects','materials','faces','vertices'):
        assert ref[k]==state[k],(k,'held configuration changed')
    assert state['fullSize']==ref['size'] and state['clip']==crop
    for k in ('water','focusing'):
        assert ref['parts'][k]==state['parts'][k],k
    assert state['parts']['water']['smalt']
    assert state['parts']['focusing']['spectrum']=='quiet'
    assert state['parts']['focusing']['measure']['sub']==4
    if mood=='day':
        assert not any(state['lights'].values())
        assert not any(o.data.energy for o in scene.objects if o.type=='LIGHT'
                       and o.name!=rec['natural']['source'])
    for item in (mood+'.png',mood+'.exr'):
        if (model/item).exists():
            assert digest(model/item)==ref['files'][item]
    return scene,rec,expose


def inventory(scene,rec,directory):
    """Export the actual water control mesh, normals and triangulation in world space."""
    water=scene.objects[rec['parts']['water']['surface']]
    assert water.matrix_world.is_identity
    mesh=water.data
    mesh.calc_loop_triangles()
    def rows(collection,key,dtype):
        tab=np.empty((len(collection),3),dtype=dtype)
        collection.foreach_get(key,tab.ravel())
        return tab
    xyz=rows(mesh.vertices,'co',np.float32)
    normals=rows(mesh.vertex_normals,'vector',np.float32)
    triangles=rows(mesh.loop_triangles,'vertices',np.int32)
    shader=water.data.materials[0].node_tree
    glass=next(n for n in shader.nodes if n.type=='BSDF_GLASS')
    bump=next(n for n in shader.nodes if n.type=='BUMP' and n.label=='Local capillary ridges')
    spec=dict(distribution=glass.distribution,roughness=glass.inputs['Roughness'].default_value,
              bump={i.name:i.default_value for i in bump.inputs if i.type=='VALUE' and not i.is_linked},
              sampling=scene.cycles.pixel_filter_type,width=scene.cycles.filter_width,
              tide=sha256(xyz.tobytes()+normals.tobytes()+triangles.tobytes()).hexdigest())
    print('Boundary',spec,flush=True)
    np.savez(directory/'boundary.npz',xyz=xyz,normals=normals,triangles=triangles)
    bounds={}
    for o in scene.objects:
        if o.type!='MESH' or o.hide_render:
            continue
        coords=np.array([o.matrix_world@Vector(v) for v in o.bound_box])
        bounds[o.name]=dict(lo=coords.min(0).tolist(),hi=coords.max(0).tolist(),
                            materials=[m.name for m in o.data.materials if m])
    dump(directory/'site.json',bounds)
    dump(directory/'boundary.json',dict(spec=spec,version=rec['version'],source=rec['source'],
        water=rec['parts']['water'],focus=rec['parts']['focusing'],natural=rec['natural'],
        camera=rec['camera'],shape=rec['fullSize'],crop=rec['clip']))
    return spec


def observe(scene,expose,dest,tag):
    """Native render passes only. Vector data are written without a display transform."""
    layer=scene.view_layers[0]
    for key in ('glossy','transmission'):
        for component in ('color','direct','indirect'):
            setattr(layer,'use_pass_'+key+'_'+component,True)
    layer.use_pass_normal=True
    layer.use_pass_position=True
    layer.update_render_passes()
    expose.compositor(scene,dest,tag,(),False)
    group=scene.compositing_node_group
    render=next(n for n in group.nodes if n.bl_idname=="CompositorNodeRLayers")
    out={}
    for label in ('Glossy Color','Glossy Direct','Glossy Indirect','Transmission Color',
                  'Transmission Direct','Transmission Indirect','Normal','Position'):
        src=render.outputs[label]
        assert src.enabled,label
        f=group.nodes.new("CompositorNodeOutputFile")
        f.directory,f.file_name=str(dest),tag+'-'+label.replace(' ','')
        f.format.file_format='OPEN_EXR_MULTILAYER'
        f.format.color_depth,f.format.exr_codec='32','NONE'
        f.file_output_items.new('RGBA','Linear')
        group.links.new(src,f.inputs['Linear'])
        out[label]=dest/(f.file_name+'.exr')
    return out


def render(scene,rec,expose,dest,tag):
    dest.mkdir(exist_ok=True,parents=True)
    assert not (dest/(tag+'.json')).exists(), 'Use a fresh destination'
    png,raw=dest/(tag+'.png'),dest/(tag+'.exr')
    before=expose.signatures(scene)
    extra=observe(scene,expose,dest,tag)
    assert expose.signatures(scene)==before
    scene.render.filepath=str(png)
    start=time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError("Render cancelled")
    rec.update(tag=tag,runner=digest(HERE/'harbour.py'),elapsedWithQueue_s=round(time.monotonic()-start,3),
               files={p.name:digest(p) for p in (png,raw,*extra.values())})
    dump(dest/(tag+'.json'),rec)
    print("Printed",tag,rec["elapsedWithQueue_s"],flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest',type=Path,default=SCRATCH)
    parser.add_argument('--model',type=Path,default=MODEL)
    parser.add_argument('--render',action="store_true")
    args=parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    s,r,expose=assemble(args.model)
    r['probe']=inventory(s,r,args.dest)
    if args.render:
        render(s,r,expose,args.dest,'open')


if __name__=="__main__":
    main()
