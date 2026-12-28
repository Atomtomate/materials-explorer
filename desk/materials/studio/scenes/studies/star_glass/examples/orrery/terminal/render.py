"""Expose the single terminal change under the original registered gates."""
from argparse import ArgumentParser
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace
from tempfile import TemporaryDirectory
import json
import bpy
import cycles_device
from PIL import Image
from .. import render as ref, measure
from . import study


def prepare(frame):
    spec=SimpleNamespace(threads=2,subject='star-glass',factor=2,frame=frame,samples=28)
    job,gate,files=ref.registered.inputs(spec)
    def fetch(name):
        return study if name==ref.EDITION['star-glass'] else import_module(name)
    with ref.replacements(job['only'],ref.room,load=fetch,edition=True) as choices:
        scene,materials=ref.room.prepare(job)
    scene.render.threads=2
    sky=ref.room.lighting.build(materials,job)
    bpy.context.view_layer.update()
    choice=cycles_device.configure(scene)
    active=[(d.type,d.name) for d in bpy.context.preferences.addons['cycles'].preferences.devices
            if d.use and d.type==choice['backend']]
    print('GPU',scene.cycles.device,active,flush=True)
    assert scene.cycles.device=='GPU' and choice['backend']=='CUDA' and len(active)==1
    root,=(o for o in scene.objects if o.get('componentId')=='nocturne.star-glass.transit@1')
    assert root['terminalDeg']==-15 and choices['star-glass']==study.DEFAULTS
    code={p.relative_to(ref.HERE).as_posix():sha256(p.read_bytes()).hexdigest()
          for p in [*ref.HERE.glob('*.py'),*Path(__file__).parent.glob('*.py')]}
    return scene,dict(interior='almanac',option='terminal',frame=frame,defaults=choices,
                      device=choice,active=active,rig=ref.digest(job['rig']),edition=job['sourceSHA256'],
                      renderer=bpy.app.version_string,build=bpy.app.build_hash.decode(),
                      skySize=list(sky.size),fixed=ref.room.evidence.measure(scene),code=code,
                      parts=len(root.children_recursive),**files)


def expose(frame,views,dry):
    scene,report=prepare(frame)
    camera,c=scene.camera,scene.cycles
    lens={k:getattr(camera.data,k) for k in ('sensor_width','lens','shift_x','shift_y')}
    for view in views:
        factor,rect=ref.GATES[view]
        for k,value in lens.items():
            setattr(camera.data,k,value)
        scene.render.resolution_x,scene.render.resolution_y=1664,936
        bpy.context.view_layer.update()
        gate=ref.registered.register(scene,dict(factor=factor,rect=rect))
        bpy.context.view_layer.update()
        q=dict(report,view=view,angle=0,rect=rect,factor=factor,registration=gate,
               width=rect[2]*factor,height=rect[3]*factor,
               matrix=[list(row) for row in camera.matrix_world],lens=camera.data.lens,
               samples=c.samples,seed=c.seed,adaptive=c.use_adaptive_sampling,
               denoise=c.use_denoising,exposure=scene.view_settings.exposure,look=scene.view_settings.look,
               transform=scene.view_settings.view_transform,transmission=c.transmission_bounces,
               diffuse=c.diffuse_bounces,glossy=c.glossy_bounces,bounces=c.max_bounces,
               clamp=c.sample_clamp_indirect)
        native=ref.WORK/f'almanac-{frame}-{view}-28.png'
        original=measure.registered(native)[1]
        measure.compare(original,json.loads(json.dumps(q)))
        assert original['fixed']['geometrySHA256']!=q['fixed']['geometrySHA256']
        print('Matched',native.name,'new mesh',q['fixed']['geometrySHA256'],flush=True)
        if dry:
            continue
        path=ref.WORK/f'terminal-{frame}-{view}-28.png'
        with TemporaryDirectory(dir=ref.WORK) as tmp:
            raw=Path(tmp)/'padded.png'
            scene.render.filepath=str(raw)
            result=bpy.ops.render.render(write_still=True)
            assert 'FINISHED' in result
            ref.registered.save_pixels(raw,path,q)
        path.with_suffix('.json').write_text(json.dumps(q,indent=2,allow_nan=False),encoding='utf-8')
        if view in ('desk','room'):
            with Image.open(path) as im:
                im.resize((390,round(390*im.height/im.width)),Image.Resampling.LANCZOS).save(
                    path.with_stem(path.stem+'-390'))
        print('Saved',path.name,flush=True)


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('frame',choices=('0615-off','0000-on'))
    args.add_argument('views',choices=('room','desk','pair'),nargs='+')
    args.add_argument('--check',action='store_true',help='Measure assembly and compare settings without rendering')
    cfg=args.parse_args()
    if len(cfg.views)!=len(set(cfg.views)):
        args.error('Duplicate view')
    expose(cfg.frame,cfg.views,cfg.check)
