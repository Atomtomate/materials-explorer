"""An isolated CPU crop of the dawn spring for material testing."""
from argparse import ArgumentParser
import importlib.util
from pathlib import Path
import sys

import bpy
import cycles_device


HERE = Path(__file__).resolve().parents[2]


def load(name,path):
    spec = importlib.util.spec_from_file_location('scenes.tide_gate.'+name,HERE/path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(args):
    snap = args.snapshot.resolve()
    root = args.dest.resolve()
    root.mkdir(parents=True,exist_ok=False)
    sys.path.insert(0,str(snap))
    from scenes.tide_gate import cascade,spring,race,whitewater,torrent,breakers,expose,vault
    from scenes.tide_gate.water import smalt,turned
    assert Path(cascade.__file__).resolve().is_relative_to(snap)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s,'CPU')
    s['tideMood'] = 'dawn'
    s['tideWaterTime'] = 0.
    water = turned.build(s)
    smalt.apply(s)
    cascade.build(s,'field',spillway=True,water=water)
    spring.replace(s,water)
    whitewater.build(s,water,crest=False)
    race.build(s,water)
    torrent.build(s,water)
    breakers.build(s,water)
    sight = load('sightcheck','bench/whitewater/check.py')
    sight.local_rocks(s)
    bpy.context.view_layer.update()
    r,c = s.render,s.cycles
    r.engine = 'CYCLES'
    r.threads_mode,r.threads = 'FIXED',1
    r.resolution_x,r.resolution_y,r.resolution_percentage = 1024,576,100
    r.use_border,r.use_crop_to_border = True,True
    r.border_min_x,r.border_max_x = 383/1024,517/1024
    r.border_min_y,r.border_max_y = (576-372)/576,(576-200)/576
    c.samples,c.seed = 10,1827
    c.use_denoising,c.use_adaptive_sampling = False,False
    c.max_bounces,c.diffuse_bounces,c.transmission_bounces = 12,3,11
    c.glossy_bounces,c.transparent_max_bounces = 5,20
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    r.image_settings.file_format = 'PNG'
    expose.camera(s,'inlet')
    vault.build(s,high=True,west=False,slivers=True,azure=True,dawn=(21.,8.2),limb=True)
    assert c.device=='CPU'
    for key in ((args.only,) if args.only else ('control','trial')):
        if key=='trial':
            module = load('cataract','cataract.py')
            print(module.build(s,water))
        r.filepath = str(root/(key+'.png'))
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot',type=Path,required=True)
    parser.add_argument('--dest',type=Path,required=True)
    parser.add_argument('--only',choices=('control','trial'))
    run(parser.parse_args())

