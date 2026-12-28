"""Resolve the central 21 × 21 native pixels through the same model-9 wall.

A tiny 4x sensor crop compares two identical-topology stones. The additional
12x first-hit map is geometric and contains no illumination estimates.
"""
import argparse
import json
from pathlib import Path
import struct
import time

import bpy

from ..edge import run as field
from ..globe import rig, trace
from . import run


CROP = (219, 176, 240, 197)
SCALE = 4
KEY = dict(P='Pin', S='Skirt', R='Ray', B='Spine', D='Deep', H='Heart',
           I='Ice', F='Frost', G='Girdle')


def footprint(scene, rec, factor):
    eye = trace.Sensor(scene)
    tree = trace.Tree(scene, (*trace.SELECT, rec['parts']['sockets']['object']))
    letters = {word:k for k,word in KEY.items()}
    x0,y0,x1,y1 = (i*factor for i in CROP)
    rows = []
    for y in range(y0,y1):
        row = []
        for x in range(x0,x1):
            ray = eye.ray((2*x+1)/factor, (2*y+1)/factor)
            path = tree.through(eye.o,ray)
            assert path.exit and path.hit and path.hit.obj == trace.ROSE
            row.append(letters[path.hit.mat.split(' ')[-1]])
        rows.append(''.join(row))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest',type=Path,default=run.ROOT)
    parser.add_argument('--root',type=Path,default=field.BASE/'joint'/'model-9')
    parser.add_argument('--geom',type=Path,default=field.BASE/'signal'/'globe-4'/'geometry')
    parser.add_argument('cases',nargs='+',choices=['pin','soft'])
    args = parser.parse_args()
    folder = args.dest/'section'
    folder.mkdir(exist_ok=True)
    assert len(set(args.cases)) == len(args.cases)
    for k in args.cases:
        if (folder/(k+'.json')).exists():
            raise FileExistsError(k)
    receipt = args.dest/'audit.json'
    audit = json.loads(receipt.read_text(encoding='utf-8'))
    assert run.source() == audit['worker'] and audit['bevel'] == 'cobalt'
    expose,rec = field.lock(args.root,'night')
    scene,r = field.assemble(expose,rec,True)
    base,shape,apply = run.prepare(scene,audit['bevel'])
    ob = scene.objects[trace.ROSE]
    assert ob.lightgroup == 'Star' and r['lights']['Star'] and shape == audit['shape']
    assert field.aperture(scene,rec,args.geom) == audit['sites']['proof']
    mask = dict(bounds=CROP, legend=KEY, samples=12, full=footprint(scene,rec,12),
                native=footprint(scene,rec,1))
    output = folder/'mask.json'
    if output.exists():
        assert json.loads(output.read_text(encoding='utf-8')) == json.loads(json.dumps(mask))
    else:
        run.save(output,mask)
    x0,y0,x1,y1 = (i*SCALE for i in CROP)
    w,h = 1024*SCALE,576*SCALE
    opts = scene.render
    assert opts.use_border and opts.use_crop_to_border
    opts.resolution_x,opts.resolution_y = w,h
    opts.border_min_x,opts.border_max_x = x0/w,x1/w
    opts.border_min_y,opts.border_max_y = (h-y1)/h,(h-y0)/h
    assert scene.cycles.seed == 1827
    keys = ('device','version','exposure','volumeBounces','clampIndirect','camera','samples',
            'mood','seed','natural','lights','lightgroups','objects','faces')
    for k in args.cases:
        settings = apply(True,k)
        energy = run.power(ob,base['budget'],True)
        assert energy == audit['energy'][k] and settings == audit['settings'][k]
        info = {name:r[name] for name in keys}
        info.update(model=field.LOCK['night'],audit=rig.digest(receipt),mask=rig.digest(output),
                    probe=rig.digest(__file__),worker=run.source(),treatment=settings,
                    output=energy['total'],modifiedFaces=audit['faces'],clip=[x0,y0,x1,y1],
                    fullSize=[w,h],size=[x1-x0,y1-y0],tag=k)
        print('Ready',k,info['size'],'pixel centre comparison at',SCALE,'times native')
        expose.compositor(scene,folder,k,r['lightgroups'],False)
        scene.render.filepath = str(folder/(k+'.png'))
        t = time.monotonic()
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError('Cancelled')
        info['wallIncludingQueue'] = round(time.monotonic()-t,3)
        with (folder/(k+'.png')).open('rb') as f:
            assert list(struct.unpack('>II',f.read(24)[16:24])) == info['size']
        files = [k+'.png',k+'.exr']+[k+'-'+name+'.exr' for name in r['lightgroups']]
        info['files'] = {name:rig.digest(folder/name) for name in files}
        run.save(folder/(k+'.json'),info)
        print('Saved',k,info['wallIncludingQueue'])


if __name__ == '__main__':
    main()
