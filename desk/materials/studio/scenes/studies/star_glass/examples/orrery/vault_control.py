"""One negative control. Zero only the Vault emissive area light in memory.

Use a separate queued worker. A full-power linked 18× receipt must exist.
No change is made to any rig, scene source, model or other saved exposure.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import bpy
from . import archive, identity, measure, render, fan_render


def run(dry=False):
    target=archive.path_for('no-vault','0615-off','fan')
    reference=archive.path_for('almanac','0615-off','fan')
    baseline=measure.registered(reference)[1]
    fan_render.verify(baseline)
    identity.mounted()
    if not dry and target.with_suffix('.json').exists():
        q=measure.registered(target)[1]
        assert q['referenceSHA256']==baseline['rgbSHA256']
        print('Reusing the existing control')
        return
    scene,job=render.prepare('almanac','0615-off',28)
    camera,c=scene.camera,scene.cycles
    factor,rect=fan_render.FACTOR,fan_render.RECT
    panel,=(o for o in scene.objects if o.type=='LIGHT' and o.name=='Vault')
    before=panel.data.energy
    assert abs(before/40532000.-1)<.00001
    panel.data.energy=0.
    bpy.context.view_layer.update()
    assert render.room.evidence.measure(scene)['geometrySHA256']==job['fixed']['geometrySHA256']
    gate=render.registered.register(scene,dict(factor=factor,rect=rect))
    bpy.context.view_layer.update()
    q=dict(job,view='fan',angle=0,rect=rect,factor=factor,registration=gate,
           width=rect[2]*factor,height=rect[3]*factor,
           matrix=[list(row) for row in camera.matrix_world],lens=camera.data.lens,
           samples=c.samples,seed=c.seed,adaptive=c.use_adaptive_sampling,
           denoise=c.use_denoising,exposure=scene.view_settings.exposure,look=scene.view_settings.look,
           transform=scene.view_settings.view_transform,transmission=c.transmission_bounces,
           diffuse=c.diffuse_bounces,glossy=c.glossy_bounces,bounces=c.max_bounces,
           clamp=c.sample_clamp_indirect,mountedSHA256=fan_render.MOUNT,
           diagnosticSHA256=sha256(Path(__file__).read_bytes()).hexdigest())
    q=json.loads(json.dumps(q,allow_nan=False))
    measure.compare(q,baseline)
    fan_render.verify(q)
    q['referenceSHA256']=baseline['rgbSHA256']
    q['control']={'panel':'Vault','prior':before,'energy':panel.data.energy}
    q['rigSource']=q['rig']
    q['rig']=render.digest((q['rigSource'],q['control']))
    print('Matched except for',q['control'],'source',q['rigSource'],'new rig',q['rig'],flush=True)
    if dry:
        return
    with TemporaryDirectory(dir=render.WORK) as tmp:
        raw=Path(tmp)/'padded.png'
        image=Path(tmp)/target.name
        scene.render.filepath=str(raw)
        result=bpy.ops.render.render(write_still=True)
        assert 'FINISHED' in result and panel.data.energy==0.
        render.registered.save_pixels(raw,image,q)
        pending=image.with_suffix('.json')
        pending.write_text(json.dumps(q,allow_nan=False,indent=2),encoding='utf-8')
        measure.registered(image)
        image.replace(target)
        pending.replace(target.with_suffix('.json'))
    print('Saved',target.name,q['rgbSHA256'],flush=True)


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('--check',action='store_true',help='Check the light and assembly only')
    run(args.parse_args().check)
