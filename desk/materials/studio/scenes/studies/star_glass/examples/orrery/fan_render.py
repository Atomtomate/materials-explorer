"""A signed, noninteractive 18× diagnostic of the cooler star.

Run one model per queued Studio worker. Only new scratch files are written.
The original 6× exposures or the saved 6× archive supply the frozen controls.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import bpy
from . import archive, identity, measure, render

RECT=[322,233,60,52]
FACTOR=18
MOUNT='33b566cb57ef81a0377c8de013d556d5def66ef4e7560f8f2f3694eeb7bb2666'


def verify(q):
    held=archive.read_saved()
    pair=held['frames'][q['interior']+'-0615-off-pair']
    assert q['samples']==28 and q['angle']==0
    assert {k:q[k] for k in measure.FIXED}==held['fixed']
    for k in ('rig','frame','parts','matrix','defaults','targetsSHA256','workerSHA256'):
        assert q[k]==pair[k],k
    assert q['fixed']['geometrySHA256']==pair['mesh']
    if q['interior']=='almanac':
        assert all(pair['model'][file]==q['code'][file] for file in identity.sources())
    assert q['width']==1080 and q['height']==936 and q['registration']['maxErrorPx']<.1
    assert q['rect']==RECT and q['factor']==FACTOR
    return pair['rgbSHA256']


def run(model,dry):
    source=Path(__file__)
    stamp=sha256(source.read_bytes()).hexdigest()
    files=json.loads((render.HERE/'mounted.json').read_text(encoding='utf-8'))
    assert sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()==MOUNT
    identity.mounted()
    path=archive.path_for(model,'0615-off','fan')
    record=path.with_suffix('.json')
    if not dry and record.exists():
        _,old=measure.registered(path)
        verify(old)
        print('Keeping previously verified',path.name,old['rgbSHA256'])
        return
    scene,job=render.prepare(model,'0615-off',28)
    camera,c=scene.camera,scene.cycles
    gate=render.registered.register(scene,dict(factor=FACTOR,rect=RECT))
    bpy.context.view_layer.update()
    q=dict(job,view='fan',angle=0,rect=RECT,factor=FACTOR,registration=gate,
           width=RECT[2]*FACTOR,height=RECT[3]*FACTOR,
           matrix=[list(row) for row in camera.matrix_world],lens=camera.data.lens,
           samples=c.samples,seed=c.seed,adaptive=c.use_adaptive_sampling,
           denoise=c.use_denoising,exposure=scene.view_settings.exposure,look=scene.view_settings.look,
           transform=scene.view_settings.view_transform,transmission=c.transmission_bounces,
           diffuse=c.diffuse_bounces,glossy=c.glossy_bounces,bounces=c.max_bounces,
           clamp=c.sample_clamp_indirect,diagnosticSHA256=stamp,mountedSHA256=MOUNT)
    q=json.loads(json.dumps(q,allow_nan=False))
    q['pairSHA256']=verify(q)
    print('Matched inputs',model,q['fixed']['geometrySHA256'],q['device'],stamp,flush=True)
    if dry:
        return
    render.WORK.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=render.WORK) as tmp:
        raw=Path(tmp)/'padded.png'
        image=Path(tmp)/path.name
        scene.render.filepath=str(raw)
        print('Exposing',path.name,flush=True)
        result=bpy.ops.render.render(write_still=True)
        assert 'FINISHED' in result
        render.registered.save_pixels(raw,image,q)
        assert sha256(source.read_bytes()).hexdigest()==stamp
        identity.mounted()
        pending=image.with_suffix('.json')
        pending.write_text(json.dumps(q,allow_nan=False,indent=2),encoding='utf-8')
        verify(measure.registered(image)[1])
        image.replace(path)
        pending.replace(record)
    print('Saved',path.name,q['rgbSHA256'],flush=True)


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('model',choices=('almanac','held'))
    args.add_argument('--check',action='store_true',help='Check the gate and assembly only')
    cfg=args.parse_args()
    run(cfg.model,cfg.check)
