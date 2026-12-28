"""First-light and midnight control at the original 18× room camera."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from PIL import Image
from .measure import HERE,PRIMARY,PLATES,FIELDS,GATE,digest,read,inspect,luma,pick

LIVE=HERE.parents[5]/'.work/study-star_glass/vitreous/live'
NIGHT=HERE/'midnight'
TRIALS=('flinque','precision')
SIZE=(1584,1152)
PHONE=(390,284)


def name(trial):
    return 'midnight-'+trial+'-dial-64'


def expose():
    # Build the room once. Change the 37 meshes of the upper dial in memory.
    import bpy
    from .. import render,study
    from . import compare
    LIVE.mkdir(parents=True,exist_ok=True)
    s,root,job,choice,base=render.prepare(study.SELECTED,'00:00','on')
    s.cycles.samples=64
    guard=render.view_camera(s,root,'dial')
    bpy.context.view_layer.update()
    assert s.render.resolution_x==SIZE[0]+2*guard and not s.render.use_persistent_data
    prefs=bpy.context.preferences.addons['cycles'].preferences
    active=[[d.type,d.name] for d in prefs.devices if d.use and d.type==choice['backend']]
    print('Active device',s.cycles.device,active,flush=True)
    if s.cycles.device=='GPU' and not active:
        raise RuntimeError('No matching GPU enabled in Cycles')
    rig=sha256(json.dumps(job['rig'],sort_keys=True).encode()).hexdigest()
    for trial in TRIALS:
        if trial=='precision':
            compare.apply(root,trial)
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        total=0
        for o in root.children_recursive:
            if o.get('partId')!='equator':
                continue
            evaluated=o.evaluated_get(graph)
            mesh=evaluated.to_mesh()
            total+=len(mesh.loop_triangles)
            evaluated.to_mesh_clear()
        assert total==(sum(base.values()) if trial=='flinque' else 2301640)
        camera=s.camera
        record=dict(backend=choice['backend'],device=s.cycles.device,active=active,
            renderer=bpy.app.version_string,rig=rig,clock='00:00',lamp='on',
            stage=trial,view='dial',seed=s.cycles.seed,samples=s.cycles.samples,
            denoise=s.cycles.use_denoising,exposure=s.view_settings.exposure,
            look=s.view_settings.look,transform=s.view_settings.view_transform,
            transmission=s.cycles.transmission_bounces,glossy=s.cycles.glossy_bounces,
            bounces=s.cycles.max_bounces,clamp=s.cycles.sample_clamp_indirect,
            resolution=[s.render.resolution_x,s.render.resolution_y],
            sensor=camera.data.sensor_width,shift=[camera.data.shift_x,camera.data.shift_y],
            focal=camera.data.lens,matrix=[list(x) for x in camera.matrix_world],
            guard=guard,triangles=total)
        if trial=='flinque':
            fixed=pick(record,FIELDS+GATE)
        else:
            assert fixed==pick(record,FIELDS+GATE)
        prefix=name(trial)
        s.render.filepath=str(LIVE/(prefix+'-guard.png'))
        bpy.ops.render.render(write_still=True)
        with Image.open(s.render.filepath) as raw:
            frame=raw.crop((guard,guard,raw.width-guard,raw.height-guard)).convert('RGB')
            assert frame.size==SIZE
            frame.save(LIVE/(prefix+'.png'))
            record['rgb']=sha256(frame.tobytes()).hexdigest()
        (LIVE/(prefix+'.json')).write_text(json.dumps(record,indent=2),encoding='utf-8')
        print('Saved',prefix,flush=True)


def save():
    NIGHT.mkdir(exist_ok=True)
    evidence={'frames':{}}
    for trial in TRIALS:
        key=name(trial)
        data=json.loads((LIVE/(key+'.json')).read_bytes())
        assert data['stage']==trial and data['view']=='dial' and data['samples']==64
        fixed=pick(data,FIELDS+GATE)
        assert evidence.setdefault('fixed',fixed)==fixed
        frame=read(LIVE/(key+'.png'))
        assert sha256(frame.tobytes()).hexdigest()==data['rgb'] and frame.size==SIZE
        for label,image in [('dial',frame),('phone',frame.resize(PHONE,Image.Resampling.LANCZOS))]:
            target=NIGHT/f'{trial}-{label}.webp'
            image.save(target,format='WEBP',method=6,lossless=True)
            assert read(target).tobytes()==image.tobytes()
            evidence['frames'][target.stem]=dict(sha256=digest(target),triangles=data['triangles'],
                trial=trial,size=list(image.size),rgb=sha256(image.tobytes()).hexdigest())
    (NIGHT/'evidence.json').write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8')


def verify():
    e=json.loads((NIGHT/'evidence.json').read_bytes())
    fixed=e['fixed']
    assert fixed['clock']=='00:00' and fixed['lamp']=='on'
    assert fixed['backend']=='CUDA' and fixed['device']=='GPU' and fixed['active'][0][0]=='CUDA'
    assert fixed['seed']==23 and fixed['samples']==64 and fixed['guard']==32
    raw=json.loads((HERE/'evidence.json').read_bytes())
    assert pick(fixed,GATE)==raw['cameras']['dial']
    assert fixed['rig']!=raw['common']['rig']
    for k in ('backend','active','renderer','seed','denoise','look','transform','transmission','glossy','bounces','clamp'):
        assert fixed[k]==raw['common'][k]
    assert set(e['frames'])=={p.stem for p in NIGHT.glob('*.webp')}
    for key,entry in e['frames'].items():
        target=NIGHT/(key+'.webp')
        im=read(target)
        assert digest(target)==entry['sha256']
        assert sha256(im.tobytes()).hexdigest()==entry['rgb'] and list(im.size)==entry['size']
        assert entry['triangles']==(2000006 if entry['trial']=='flinque' else 2301640)
        if key.endswith('phone'):
            dial=read(NIGHT/(entry['trial']+'-dial.webp'))
            assert im.tobytes()==dial.resize(PHONE,Image.Resampling.LANCZOS).tobytes()
    for view in ('dial','phone'):
        ref=read(PRIMARY/('coat-'+view+'.webp'))
        x0,y0,x1,y1=np.rint(np.array([650,244,880,430])*ref.width/1584).astype(int)
        core=luma(ref)[y0:y1,x0:x1]>=155.
        for light,paths in [('06:15',(PRIMARY/f'enamel-{view}.webp',PLATES/f'precision-{view}.webp')),
                            ('00:00',tuple(NIGHT/f'{trial}-{view}.webp' for trial in TRIALS))]:
            a,b=map(read,paths)
            delta=np.abs(luma(a)-luma(b))
            margins=[]
            for image in (a,b):
                p10=np.percentile(luma(image)[y0:y1,x0:x1][core],10)
                margins.append(p10-inspect(image)[5])
            print(light,view,'mean absolute luma change, percent over ten, two margins',
                  np.round([delta.mean(),100*np.mean(delta>10),*margins],4),flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    action=parser.add_mutually_exclusive_group()
    action.add_argument('--render',action='store_true',help='Render both exposures into scratch.')
    action.add_argument('--record',action='store_true',help='Encode both completed renders for the study.')
    arguments=parser.parse_args()
    if arguments.render:
        expose()
    else:
        if arguments.record:
            save()
        verify()
