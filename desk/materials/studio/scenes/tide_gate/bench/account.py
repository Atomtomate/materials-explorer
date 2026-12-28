"""Separate sunlight and skylight on one patch in the packed harbour.

A disabled light must not make an otherwise identical diffuse surface
brighter. Compare the same segment using a separate sun group. The sky,
all eight practicals, clamp, GLASS and paths can then be checked separately.
"""
from pathlib import Path
import json
from argparse import ArgumentParser
import bpy
import cycles_device
from .. import expose, incident


def run(file,folder,case,args):
    folder.mkdir(exist_ok=True,parents=True)
    tag=case+'-'+str(args.seed)+'-'+str(args.samples)
    assert not (folder/(tag+'.json')).exists()
    assert 'FINISHED' in bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    rec=json.loads(file.with_suffix('.json').read_text('utf8'))
    reopened=json.loads(file.with_suffix('.returned.json').read_text('utf8'))
    assert reopened['sha']==expose.digest(file)
    s=bpy.context.scene
    dev=cycles_device.configure(s,'CPU' if args.cpu else None)
    r=s.render
    c=s.cycles
    c.use_denoising=False
    c.seed=args.seed
    c.samples=args.samples
    r.threads_mode,r.threads='FIXED',3 if dev['device']=='CPU' else 6
    w,h=r.resolution_x,r.resolution_y
    l,t,d,b=args.crop
    assert 0<=l<d<=w and 0<=t<b<=h and not r.use_border
    r.use_border=r.use_crop_to_border=True
    r.border_min_x,r.border_max_x=l/w,d/w
    r.border_min_y,r.border_max_y=(h-b)/h,(h-t)/h
    current=rec['parts']['incident']
    assert current['mode']=='mapped' and current['excluded']
    key=s.objects[current['source']]
    assert key.lightgroup=='Natural'
    s.view_layers[0].lightgroups.add(name='Source')
    key.lightgroup='Source'
    targets={s.objects[x['top']] for x in current['receivers']}
    assert set(key.light_linking.receiver_collection.objects)==targets
    mats={obj.data.materials[p.material_index] for obj in targets for p in obj.data.polygons}
    assert len(mats)==current['materials']
    if case not in ('mapped','rebound'):
        for mat in mats:
            e,=[n for n in mat.node_tree.nodes if n.type=='EMISSION']
            strength=e.inputs['Strength']
            assert strength.is_linked
            mat.node_tree.links.remove(strength.links[0])
            strength.default_value=0.
    flag={}
    if case in ('native','linear','clear','bent','cross','rest','rebound'):
        key.light_linking.receiver_collection=None
    if case in ('bent','cross','rest','rebound'):
        # Fence off the direct trick before probing which paths still carry
        # the sun. This check is local to the archived harbour. The depth
        # counters do not identify a surface or a material by name.
        from .. import bent
        from . import sunprobe
        gate='rest' if case=='rebound' else 'one' if case=='bent' else case
        assert key.light_linking.receiver_collection is None
        flag.update(bent=bent.build(s,rec['parts']['water'],'ripple'),
                    filter=gate,profile=expose.digest(Path(sunprobe.__file__)),
                    water=expose.digest(Path(bent.__file__)),returned=case=='rebound')
        sunprobe.install(key.data,gate)
    if case=='sham':
        # No shading point on this outlying triangle can contribute directly.
        mesh=bpy.data.meshes.new('Distant control')
        mesh.from_pydata([(900.,900.,-5.),(900.,900.,-5.01),(900.,900.01,-5.01)],[],[(0,1,2)])
        far=bpy.data.objects.new('Distant control',mesh)
        s.collection.objects.link(far)
        key.light_linking.receiver_collection=None
        incident.exclusion(key,[far])
    if case in ('clear','uncapped'):
        c.sample_clamp_indirect=0.
    if case in ('linear','linearoff'):
        c.use_light_tree=False
    bpy.context.view_layer.update()
    expose.compositor(s,folder,tag,('Source','Natural'),False)
    r.filepath=str(folder/(tag+'.png'))
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    paths=[folder/(tag+e) for e in ('.png','.exr','-Natural.exr','-Source.exr')]
    output=dict(sha=reopened['sha'],source=expose.digest(Path(__file__)),device=dev,
                case=case,samples=c.samples,seed=c.seed,clip=args.crop,size=[d-l,b-t],
                tree=c.use_light_tree,clamp=c.sample_clamp_indirect,version=bpy.app.version_string,
                files={x.name:expose.digest(x) for x in paths})
    if flag:
        output['partition']=flag
    (folder/(tag+'.json')).write_text(json.dumps(output,indent=2)+'\n',encoding='utf8')
    return dev


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('file',type=Path)
    p.add_argument('dest',type=Path)
    p.add_argument('--samples',type=int,default=80)
    p.add_argument('--seed',type=int,default=1827)
    p.add_argument('--cpu',action='store_true',help='Independent cross-backend test')
    p.add_argument('--crop',type=int,nargs=4,default=[256,120,320,148])
    p.add_argument('--cases',nargs='+',choices=('native','sham','blocked','mapped','clear','uncapped',
                                              'linear','linearoff','bent','cross','rest','rebound'),default=('native','blocked','mapped'))
    a=p.parse_args()
    for mode in a.cases:
        run(a.file.resolve(),a.dest.resolve(),mode,a)
