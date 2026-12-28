"""Camera-locked comparisons in a disposable copy of the complete observatory.

This worker only writes to .work/study-star_glass/orrery. Each invocation
builds the whole scene once and runs one queued Cycles exposure at a time.
"""
import argparse
from hashlib import sha256
from importlib import import_module
import json
from math import radians
from pathlib import Path
from tempfile import TemporaryDirectory
import time
from types import SimpleNamespace

import bpy
import cycles_device
from mathutils import Matrix
from PIL import Image
from scenes.edition.inspection import render as registered
from scenes.edition.render import EDITION, replacements
from scenes.trial import build as room
from scenes.trial.instrument import CENTER

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[4] / '.work/study-star_glass/orrery'
# The 6x gate is centred on the two stars. Keep the official scale gate too.
GATES = {
    'room': (1, [0, 0, 1664, 936]),
    'desk': (2, [18, 0, 668, 510]),
    'pair': (6, [288, 147, 226, 205]),
    'scale': (6, [298, 224, 262, 190]),
    'test': (2, [241, 98, 326, 311]),
    'left': (3, [258, 124, 286, 263]),
    'right': (3, [258, 124, 286, 263]),
    'centre': (3, [258, 124, 286, 263]),
}
TURNS = {'left': -8, 'right': 8}


def digest(o):
    return sha256(json.dumps(o, sort_keys=True, allow_nan=False).encode()).hexdigest()


def prepare(trial, frame, samples, settings=None):
    spec = SimpleNamespace(threads=2, subject='star-glass', factor=2, frame=frame, samples=samples)
    job, gate, files = registered.inputs(spec)
    assert (gate['factor'], gate['rect']) == GATES['desk']
    def fetch(name):
        mod = import_module(name)
        if name != EDITION['star-glass'] or trial == 'held':
            return mod
        from . import study
        values = study.resolve({**(settings or {}), 'interior':trial})
        return SimpleNamespace(DEFAULTS=values, build=lambda m: study.build(m,values))
    with replacements(job['only'], room, load=fetch, edition=True) as defaults:
        scene, materials = room.prepare(job)
    scene.render.threads = 2
    sky = room.lighting.build(materials,job)
    bpy.context.view_layer.update()
    choice = cycles_device.configure(scene)
    active = [(d.type,d.name) for d in bpy.context.preferences.addons['cycles'].preferences.devices
              if d.use and d.type == choice['backend']]
    print('Active Cycles device', scene.cycles.device, active, flush=True)
    if scene.cycles.device == 'GPU' and not active:
        raise RuntimeError('No active graphics card')
    fixed = room.evidence.measure(scene)
    # Include design source digests as well as the frozen edition identity.
    source = {p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob('*.py'))}
    root, = (o for o in scene.objects if o.get('componentId')=='nocturne.star-glass.transit@1')
    report = dict(interior=trial, frame=frame, defaults=defaults, device=choice, active=active,
                  rig=digest(job['rig']), edition=job['sourceSHA256'], renderer=bpy.app.version_string,
                  build=bpy.app.build_hash.decode(), skySize=list(sky.size), fixed=fixed, code=source,
                  parts=len(root.children_recursive), **files)
    return scene, report


def render(trial, frame, views, samples=28, tag='', settings=None):
    WORK.mkdir(exist_ok=True,parents=True)
    t = time.monotonic()
    stage = tag or trial
    scene, report = prepare(trial, frame, samples, settings)
    camera, c = scene.camera, scene.cycles
    pose = camera.matrix_world.copy()
    lens = {k:getattr(camera.data,k) for k in ('sensor_width','lens','shift_x','shift_y')}
    print('Loaded',trial,frame, report['parts'], 'pieces on the instrument in',
          round(time.monotonic()-t,1),'s',flush=True)
    for view in views:
        t = time.monotonic()
        factor,rect = GATES[view]
        angle = TURNS.get(view,0)
        camera.matrix_world = (Matrix.Translation(CENTER) @ Matrix.Rotation(radians(angle),4,'Y')
                               @ Matrix.Translation(-CENTER) @ pose) if angle else pose
        for key,value in lens.items():
            setattr(camera.data,key,value)
        scene.render.resolution_x,scene.render.resolution_y = 1664,936
        bpy.context.view_layer.update()
        gate = registered.register(scene,dict(factor=factor,rect=rect))
        bpy.context.view_layer.update()
        record = dict(report, view=view, angle=angle, rect=rect, factor=factor,
                      registration=gate, width=rect[2]*factor, height=rect[3]*factor,
                      matrix=[list(row) for row in camera.matrix_world], lens=camera.data.lens,
                      samples=c.samples, seed=c.seed, adaptive=c.use_adaptive_sampling,
                      denoise=c.use_denoising, exposure=scene.view_settings.exposure,
                      look=scene.view_settings.look, transform=scene.view_settings.view_transform,
                      transmission=c.transmission_bounces, diffuse=c.diffuse_bounces,
                      glossy=c.glossy_bounces, bounces=c.max_bounces, clamp=c.sample_clamp_indirect)
        stem = f'{stage}-{frame}-{view}-{samples}'
        print('Exposing',stem,flush=True)
        with TemporaryDirectory(dir=WORK) as tmp:
            raw = Path(tmp)/'padded.png'
            scene.render.filepath = str(raw)
            result = bpy.ops.render.render(write_still=True)
            assert 'FINISHED' in result, result
            path = WORK/(stem+'.png')
            registered.save_pixels(raw,path,record)
        if view in ('desk','room','test'):
            with Image.open(path) as im:
                im.resize((390,round(390*im.height/im.width)),Image.Resampling.LANCZOS).save(
                    WORK/(stem+'-390.png'))
        (WORK/(stem+'.json')).write_text(json.dumps(record,indent=2,allow_nan=False),encoding='utf-8')
        print('Saved',stem,'in',round(time.monotonic()-t,1),'s',flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trial')
    parser.add_argument('frame',choices=registered.FRAMES)
    parser.add_argument('views',choices=GATES,nargs='+')
    parser.add_argument('--samples',type=int,default=28)
    parser.add_argument('--tag',default='')
    args = parser.parse_args()
    if args.samples < 1 or len(args.views)!=len(set(args.views)):
        parser.error('Choose separate views and positive samples.')
    if any(not (s.replace('-','').isalnum() or not s) for s in (args.trial,args.tag)):
        parser.error('Invalid trial or file label.')
    render(args.trial,args.frame,args.views,args.samples,args.tag)


if __name__ == '__main__':
    main()
