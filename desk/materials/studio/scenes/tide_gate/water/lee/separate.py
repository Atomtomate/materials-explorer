"""Identify the light routes in the seven-gap central test, at the same seed."""
import argparse
from pathlib import Path
from importlib import import_module
import time
import bpy
import run as host

CLIP = [744,432,952,576]
FAMILIES = ('Glossy','Transmission')
PARTS = ('Color','Direct','Indirect')


def outputs(scene,expose,dest,tag):
    layer=scene.view_layers[0]
    for family in FAMILIES:
        for part in PARTS:
            setattr(layer,'use_pass_'+family.lower()+'_'+part.lower(),True)
    layer.use_pass_normal=True
    layer.use_pass_position=True
    layer.update_render_passes()
    expose.compositor(scene,dest,tag,(),False,True)
    g=scene.compositing_node_group
    node=next(n for n in g.nodes if n.bl_idname=='CompositorNodeRLayers')
    names=['Normal','Position']+[k+' '+j for k in FAMILIES for j in PARTS]
    files=[tag+'.exr',tag+'.png',tag+'-print.exr']
    for key in names:
        source=node.outputs[key]
        assert source.enabled,key
        out=g.nodes.new('CompositorNodeOutputFile')
        out.directory,out.file_name=str(dest),tag+'-'+key.replace(' ','')
        out.format.file_format='OPEN_EXR_MULTILAYER'
        out.format.color_depth,out.format.exr_codec='32','NONE'
        out.file_output_items.new('RGBA','Linear')
        g.links.new(source,out.inputs['Linear'])
        files.append(out.file_name+'.exr')
    return files


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=host.ROOT,type=Path)
    parser.add_argument('--cases',nargs='+',default=['quiet','bound'])
    a=parser.parse_args()
    dest=a.root/'passes'
    dest.mkdir(exist_ok=True,parents=True)
    s,r,expose=host.assemble('day',True,crop=CLIP)
    graph=host.graph_key(s)
    held=host.held(s,expose)
    for case in a.cases:
        assert case in ('quiet','bound','directional','pocket')
        tag='day-'+case
        ref=host.read(a.root/(tag+'.json'))
        assert ref['source']==r['source'] and ref['settings']==r['settings']
        assert ref['originalGraph']==graph
        assert not any((dest/(tag+ext)).exists() for ext in ('.png','.exr','.json'))
        operation=None if case=='quiet' else import_module(case)
        if operation:
            operation.build(s)
        bpy.context.view_layer.update()
        assert host.graph_key(s)==ref['graph'] and host.held(s,expose)==held
        assert held['boundary']==ref['held']['boundary']
        files=outputs(s,expose,dest,tag)
        s.render.filepath=str(dest/(tag+'.png'))
        assert host.held(s,expose)==held
        start=time.monotonic()
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        elapsed=round(time.monotonic()-start,3)
        if operation:
            operation.restore(s)
            bpy.context.view_layer.update()
        assert host.graph_key(s)==graph and host.held(s,expose)==held
        commands=dict(ref['inputs'],**{'separate.py':host.digest(host.HERE/'separate.py')})
        out=dict(r,case=case,graph=ref['graph'],held=held,restored=graph,inputs=commands,
                 main=host.digest(a.root/(tag+'.json')),tag=tag,timeWithQueue_s=elapsed,
                 files={k:host.digest(dest/k) for k in files})
        host.dump(dest/(tag+'.json'),out)
        print('Printed',tag,elapsed,flush=True)


if __name__=='__main__':
    main()
