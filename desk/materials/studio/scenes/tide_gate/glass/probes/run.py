"""Queue one T4 crop per turn. Keep input receipts with every EXR and print."""
import argparse
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import sys
import time
from types import ModuleType, SimpleNamespace

import bpy
import cycles_device

from .. import module as glass, shoulder, study


ROOT = Path(__file__).resolve().parents[1]
FROZEN = Path('D:/Constellate-render-cache/TideGate/joint/hatch-3/code')
WHEEL = '5.2.6 LTS'


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def hatch(folder):
    """Import the exact frozen scene by path, without touching other namespaces."""
    if 'hatch3' not in sys.modules:
        root = (folder/'scenes/tide_gate').resolve()
        name = 'hatch3'
        package = ModuleType(name)
        package.__path__ = [str(root)]
        sys.modules[name] = package
        assert digest(root/'glass/module.py') == digest(glass.__file__)
        assert digest(root/'glass/study.py') == digest(study.__file__)
        assert digest(folder/'cycles_device.py') == digest(cycles_device.__file__)
        assert digest(root/'signal/module.py') == 'ef3deeba6d376c44e7bab7494f87b730eadc1df9786295ce93c9389746f57ee9'
        assert digest(root/'expose.py') == '66c21da05e1afc6fd57f7bb3914d376e8df2322c6db0b1e735a39bc96d1695b8'
    return import_module('hatch3.expose')


def treatment(scene, name):
    if name == 'original':
        return glass.build(scene)
    if name in ('smooth','plus5','plus10'):
        start = {'smooth':0,'plus5':55,'plus10':60}[name]
        return shoulder.shape(scene,start)
    # Research-only trials are identified by their module and recipe.
    mod, recipe = name.split('-',1)
    return import_module('.'+mod,__package__).apply(scene,recipe)


def harbour(a, mood, name, pinned):
    exp = hatch(a.hatch)
    opts = SimpleNamespace(view='inlet', lamps=['all'], width=1024*a.scale,
                           samples=a.samples or 36, seed=a.seed or 1827,
                           control=[], without=[], groups=True, bounces=5)
    # Inject only at the original glass construction point of this isolated
    # runner. Restore even on error. Keep source records from the frozen rig.
    glass_source = import_module('hatch3.glass.module')
    def select(request, package):
        if request == '.glass.module' and name != 'original':
            return SimpleNamespace(__file__=glass_source.__file__,
                                   build=lambda scene, state: treatment(scene,name))
        return import_module(request,package)
    try:
        exp.import_module = select
        scene, rec = exp.assemble(opts, mood, pinned)  # factory reset + configure
    finally:
        exp.import_module = import_module
    if mood == 'day':
        assert not any(rec['lights'].values())
        assert not rec['parts']['signal']['active']
        for obj in scene.objects:
            if obj.type == 'LIGHT' and obj.data.energy:
                assert obj.name == rec['natural']['source'] and obj.data.type == 'SUN'
    # Render a true border of the parent gate. Coordinates are upper-left.
    x,y,w = (84,40,288) if not a.centre else (164,122,128)
    r = scene.render
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = x/1024, (x+w)/1024
    r.border_min_y, r.border_max_y = (576-y-w)/576, (576-y)/576
    # Groups are enabled as in the master. At noon write all for zero checks.
    record = dict(host='hatch-3', natural=rec['natural'], lights=rec['lights'],
                  jewel=rec['parts']['signal'], width=w*a.scale,
                  offset=[x*a.scale,y*a.scale], full=rec['size'],
                  camera=rec['camera'], shell=rec['parts']['glass'],
                  frozen=rec['source'], objects=rec['objects'], faces=rec['faces'])
    return scene, rec['device'], record


def chart(a, mood, name, pinned):
    width = 544*a.scale
    scene = study.prepare(width, a.samples or 32)
    device = cycles_device.configure(scene,pinned['backend'] if pinned else None)
    scene['tideMood'] = 'dawn'
    scene.render.resolution_y = width
    scene.cycles.seed = a.seed or 173
    scene.cycles.volume_bounces = 2
    scene.cycles.volume_step_rate = 2
    scene.cycles.sample_clamp_indirect = 0
    study.dawn(scene)
    study.card(scene)
    view = study.camera(scene,35 if mood=='angle' else 0,False)
    shell = treatment(scene,name)
    return scene, device, dict(host='chart',width=width,camera=view,shell=shell)


def render(a,case,pinned):
    mood,name = case.split('.',1)
    if mood not in ('front','angle','day','dawn','night'):
        raise ValueError(case)
    if list(a.dest.glob(case+'.*')):
        raise FileExistsError('Refusing to overwrite '+case)
    print('Preparing',case,flush=True)
    bench = mood in ('front','angle')
    make = chart if bench else harbour
    scene,device,meta = make(a,mood,name,pinned)
    if pinned and device != pinned:
        raise RuntimeError('Changed Cycles device')
    assert bpy.app.version_string == WHEEL
    groups = []
    if bench:
        study.compositor(scene,a.dest,case)
    else:
        exp = hatch(a.hatch)
        groups = list(exp.LIGHTS) if mood=='day' else ['Star']
        exp.compositor(scene,a.dest,case,groups,False)
    c = scene.cycles
    scene.render.filepath = str(a.dest/(case+'.png'))
    sources = [ROOT/'module.py',ROOT/'study.py',ROOT/'shoulder.py',Path(__file__)]
    if '-' in name:
        mod = import_module('.'+name.split('-')[0],__package__)
        sources.extend([Path(mod.__file__), *getattr(mod,'SOURCES',())])
    meta.update(case=case,version=bpy.app.version_string,device=device,
                seed=c.seed,samples=c.samples,exposure=scene.view_settings.exposure,
                paths=[c.max_bounces,c.glossy_bounces,c.transmission_bounces,c.volume_bounces],
                clamp=[c.sample_clamp_direct,c.sample_clamp_indirect],groups=groups,
                source={p.relative_to(ROOT).as_posix():digest(p) for p in sources})
    t0 = time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Cancelled')
    files = [a.dest/(case+tail) for tail in ('.png','.exr',*('-'+k+'.exr' for k in groups))]
    meta.update(secondsWithQueue=round(time.monotonic()-t0,2),
                hashes={p.name:digest(p) for p in files})
    (a.dest/(case+'.json')).write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8')
    print('Printed',case,meta['secondsWithQueue'],flush=True)
    return device


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('cases',nargs='+')
    parser.add_argument('--hatch',type=Path,default=FROZEN)
    parser.add_argument('--scale',type=int,default=1,choices=[1,2,3])
    parser.add_argument('--samples',type=int)
    parser.add_argument('--seed',type=int)
    parser.add_argument('--centre',action='store_true')
    a = parser.parse_args()
    a.dest = a.dest.resolve()
    a.dest.mkdir(parents=True,exist_ok=True)
    pinned = None
    for case in a.cases:
        pinned = render(a,case,pinned)


if __name__ == '__main__':
    main()
