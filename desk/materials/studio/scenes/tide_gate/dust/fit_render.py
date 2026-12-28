"""Run via python -m cycles_device with the working directory set to fit/code."""
from argparse import ArgumentParser, Namespace
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import time

import bpy
import cycles_device
from scenes.tide_gate.bench import paths, solar
from scenes.tide_gate import expose

HERE = Path(__file__).parent
BASE = Path('D:/Constellate-render-cache/TideGate')
PARENT = BASE/'joint'/'hatch-3'
OUT = BASE/'dust'/'fit'
BOX = (496,64,1344,656)
TAGS = ('shut','shut-air','graded','graded-repeat','shut-repeat','shut-repeat-air',
        'standard','standard-repeat','air','repeat-air')


def read(file):
    return json.loads(file.read_text(encoding='utf8'))


def frame(case):
    prefix = OUT/case
    control = case.endswith('air')
    closed = case.startswith('shut')
    graded = case.startswith('graded')
    repeat = 'repeat' in case
    root = OUT/'code'
    assert expose.ROOT.resolve()==(root/'scenes/tide_gate').resolve()
    assert Path(cycles_device.__file__).resolve()==(root/'cycles_device.py').resolve()
    assert expose.digest(root/'cycles_device.py')==expose.digest(PARENT/'code/cycles_device.py')
    assert not prefix.with_suffix('.json').exists(), 'Use a fresh destination'
    reference = read(PARENT/'dawn-field.json')
    for tag,h in reference['source'].items():
        assert expose.digest(expose.ROOT/tag)==h
    args = Namespace(view='hatch',width=1440,samples=112,bounces=5,ev=1.75,seed=948 if repeat else 1827,
                     lamps=['all'],groups=closed,layers=False,without=[],control=[],
                     shut=closed,hide_fibres=control)
    s,r = expose.assemble(args,'dawn',reference['device'])
    for k in ('view','camera','source','version','natural','lights','size','samples','volumeBounces',
              'exposure','clampIndirect','objects','vertices','faces','materials','device'):
        assert json.loads(json.dumps(r[k]))==reference[k],(k,r[k])
    r['fit'] = dict(case=case,box=BOX,runner=expose.digest(Path(__file__)),
                    devicePolicy=expose.digest(root/'cycles_device.py'))
    if graded:
        spec = spec_from_file_location('scenes.tide_gate.dust.sorted_lint',HERE/'sorted_lint.py')
        option = module_from_spec(spec)
        spec.loader.exec_module(option)
        r['fit'].update(variant=expose.digest(HERE/'sorted_lint.py'),change=option.apply(s))
    x,y,b,d = BOX
    s.render.use_border = s.render.use_crop_to_border = True
    s.render.border_min_x,s.render.border_max_x = (x+.03)/1440,(b+.03)/1440
    s.render.border_min_y,s.render.border_max_y = (810-d+.03)/810,(810-y+.03)/810
    bpy.context.view_layer.update()
    expose.compositor(s,OUT,case,r['lightgroups'],False)
    s.render.filepath = str(prefix.with_suffix('.png'))
    print('FIT',case,BOX,r['seed'],r['lightgroups'],flush=True)
    t = time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Cancelled')
    r['wallIncludingQueue'] = round(time.monotonic()-t,3)
    files = [prefix.with_suffix(e) for e in ('.png','.exr')]
    files.extend(OUT/(case+'-'+label+'.exr') for label in r['lightgroups'])
    r['files'] = {p.name:expose.digest(p) for p in files}
    prefix.with_suffix('.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('Printed',case,r['wallIncludingQueue'],flush=True)


if __name__ == '__main__':
    arg = ArgumentParser(description=__doc__)
    arg.add_argument('cases',nargs='+',choices=TAGS)
    for name in arg.parse_args().cases:
        frame(name)
