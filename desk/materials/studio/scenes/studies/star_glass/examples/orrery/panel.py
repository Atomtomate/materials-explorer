"""Audit the candidate reflected light against the other objects in the room.

Use the actual front hood in the first part of the trace. Follow the return
from the nominal foil through the 1.485 glass ball, the inside air, both
smooth surfaces in the clear patch of the wall and the air to the panel.
Intersect both air segments against the evaluated room meshes. All hits are
reported, regardless of material transparency. No new camera or rendering.
"""
from argparse import ArgumentParser
from collections import Counter
import numpy as np
from . import lightpath, measure, reflection, rays, archive


def trace_hits(scene,graph,starts,ends):
    from mathutils.bvhtree import BVHTree
    from library.components.test_gauge import coordinates,transformed
    direction=ends-starts
    length=np.linalg.norm(direction,axis=-1)
    assert np.min(length)>.5
    direction/=length[:,None]
    inverse=1./np.where(np.abs(direction)>1.e-10,direction,1.e-10)
    low=np.minimum(starts.min(0),ends.min(0))
    high=np.maximum(starts.max(0),ends.max(0))
    best=length.copy()
    labels=np.full(len(starts),'',object)
    count=0
    for original in scene.objects:
        if original.hide_render or original.type not in ('MESH','CURVE','SURFACE','FONT'):
            continue
        name=original.get('pieceId',original.name)
        if name in ('globe.shell','stars.binary0'):
            continue
        obj=original.evaluated_get(graph)
        transform=obj.matrix_world
        box=transformed(np.array(obj.bound_box,dtype=float),transform)
        a,b=box.min(0)-.003,box.max(0)+.003
        if np.any(b<low) or np.any(a>high):
            continue
        inf=(a-starts)*inverse
        sup=(b-starts)*inverse
        near=np.maximum(np.minimum(inf,sup).max(-1),.0)
        far=np.minimum(np.maximum(inf,sup).min(-1),best)
        active=np.flatnonzero(near<far)
        if not len(active):
            continue
        mesh=obj.to_mesh()
        try:
            if not len(mesh.polygons):
                continue
            xyz=transformed(coordinates(mesh).astype(float),transform)
            surface=BVHTree.FromPolygons(xyz.tolist(),[tuple(f.vertices) for f in mesh.polygons])
            count+=1
            for j in active:
                distance=surface.ray_cast(starts[j],direction[j],float(best[j]))[3]
                if distance is not None and distance<best[j]:
                    best[j]=distance
                    labels[j]=name
        finally:
            obj.to_mesh_clear()
    return labels,count


def panel_paths(q,scene,graph,trees,panel):
    details={}
    x,y,b,top,regions=lightpath.zones(q,trees,details)
    selection=regions['via foil to Vault']
    assert not np.any(selection&top)
    indices=np.flatnonzero(selection)
    start,entrance,out,d=(details[k][selection] for k in ('start','entrance','exit','direction'))
    plane=np.array(panel.matrix_world)
    centre=plane[:3,3]
    normal=plane[:3,2]
    h=((centre-out)@normal)/(d@normal)
    point=out+h[:,None]*d
    u,v,z=((point-centre)@plane[:3,:3]).T
    assert np.max(np.abs(u))<=panel.data.size/2+.001
    assert np.max(np.abs(v))<=panel.data.size_y/2+.001 and np.min(h)>0
    a,m=trace_hits(scene,graph,start,entrance)
    b,n=trace_hits(scene,graph,out,point)
    clear=(a=='')&(b=='')
    print(q['view'],'candidate rays',len(indices),'meshes tested',m,n,flush=True)
    print('Inside hits',Counter(a),'Outside hits',Counter(b),flush=True)
    reached=np.zeros_like(selection)
    reached[indices[clear]]=True
    print('Geometrically clear',int(reached.sum()),flush=True)
    return dict(x=x,y=y,above=top,hot=regions['hot'],nominal=selection,vault=reached,
                sky=regions['via foil to Desk sky'],body=regions['outer glow'])


def summarise(measured,im):
    v=measured
    signal=np.asarray(im,dtype=float)[v['y'],v['x']]@measure.LUMA
    for name,p in [('hot',v['hot']),('potential',v['nominal']),('clear',v['vault']),
                   ('clear without core',v['vault']&~v['hot']),
                   ('finger or frame',v['nominal']&~v['vault']),
                   ('lower other',~v['above']&~v['vault']&~v['hot']),
                   ('upper other',v['above']&~v['hot'])]:
        if np.any(p):
            print(name,int(p.sum()),'mean',round(float(signal[p].mean()),2),
                  'above 188',int((signal[p]>188.).sum()))


def audit():
    import bpy
    from . import render
    from scenes.studies.star_glass import check
    scene,job=render.prepare('almanac','0615-off',28)
    control=archive.read_saved()['frames']['almanac-0615-off-pair']
    assert job['fixed']['geometrySHA256']==control['mesh']
    graph=bpy.context.evaluated_depsgraph_get()
    parts={o.get('pieceId'):o for o in scene.objects}
    trees=[check.Skin(parts['stars.'+part],graph).tree for part in ('eclipse','shadeFoot0','shadeFoot1')]
    light,=(o for o in scene.objects if o.type=='LIGHT' and o.name=='Vault')
    expected=next(g for g in reflection.get_panels() if g['name']=='Vault')
    assert abs(light.data.energy/expected['power']-1)<.00001
    print('Actual source',light.name,light.data.shape,light.data.energy,flush=True)
    for view,factor,rect in (('pair',6,[288,147,226,205]),('fan',18,[322,233,60,52])):
        q=dict(interior='almanac',view=view,angle=0,factor=factor,rect=rect,frame='0615-off')
        record=panel_paths(q,scene,graph,trees,light)
        path=measure.SCRATCH/f'vault-{view}.npz'
        np.savez_compressed(path,**record,mesh=control['mesh'])
        photo=archive.path_for('almanac','0615-off',view)
        if photo.exists() and photo.with_suffix('.json').exists():
            summarise(record,measure.registered(photo)[0])


def inspect(path):
    im,q=measure.registered(path)
    assert q['interior']=='almanac' and q['view'] in ('pair','fan')
    record=measure.SCRATCH/('vault-'+q['view']+'.npz')
    with np.load(record) as v:
        assert v['mesh']==q['fixed']['geometrySHA256']
        print(path.name)
        summarise(v,im)


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('--trace',action='store_true',help='Write two scratch ray archives using a clean assembly')
    args.add_argument('images',nargs='*')
    cfg=args.parse_args()
    if cfg.trace:
        audit()
    for path in cfg.images:
        from pathlib import Path
        inspect(Path(path))
