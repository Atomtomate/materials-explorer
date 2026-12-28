"""An equal-output colour control with the same cap, crest positions and shell."""
import argparse
import json
from pathlib import Path
import struct
import time

import bpy

from ..globe import rig,trace
from ..edge import run as field
from . import facets,run


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mood',choices=['night','dawn'])
    cli.add_argument('--dest',type=Path,default=run.ROOT)
    cli.add_argument('--root',type=Path,default=field.BASE/'joint'/'model-9')
    cli.add_argument('--geom',type=Path,default=field.BASE/'signal'/'globe-4'/'geometry')
    cli.add_argument('--repeat',action='store_true')
    cli.add_argument('--marks',action='store_true')
    args=cli.parse_args()
    audit=args.dest/'audit.json'
    ref=json.loads(audit.read_text(encoding='utf-8'))
    route=args.dest/'direct.json'
    direct=json.loads(route.read_text(encoding='utf-8'))
    assert ref['worker']==run.source()
    assert direct['audit']==rig.digest(audit)
    assert direct['worker']['lantern/facets.py']==rig.digest(facets.__file__)
    folder=args.dest/('marks' if args.marks else 'frames')
    folder.mkdir(exist_ok=True)
    tag=args.mood+'-facets'+('2' if args.repeat else '')
    if (folder/(tag+'.json')).exists():
        raise FileExistsError(tag)

    expose,rec=field.lock(args.root,args.mood)
    s,r=field.assemble(expose,rec,True)
    base,shape,apply=run.prepare(s,ref['bevel'])
    assert r['lights']['Star'] and shape==ref['shape']
    state=apply(True,'pin')
    state.update(pattern='facets',fractionToIce=.5)
    ob=s.objects[trace.ROSE]
    facets._spread(ob)
    bpy.context.view_layer.update()
    assert ob.lightgroup=='Star' and run.passive(ob)==shape['passive']
    budget=run.power(ob,base['budget'],True)
    assert budget==direct['alternative']['energy']
    assert field.aperture(s,rec,args.geom)==ref['sites']['proof']
    run.fullsize(s,r,args.marks)
    s.cycles.seed=7643 if args.repeat else 1827
    keys=('device','version','size','exposure','volumeBounces','clampIndirect','camera',
          'fullSize','clip','samples','mood','natural','lights','lightgroups','objects','faces')
    meta={k:r[k] for k in keys}
    meta.update(seed=s.cycles.seed,tag=tag,model=field.LOCK[args.mood],audit=rig.digest(audit),
                worker=run.source(),treatment=state,active=True,modifiedFaces=ref['faces'],
                outwardRGB=budget['total'],bevel=ref['bevel'],trial=rig.digest(__file__),
                direct=rig.digest(route))
    print('Ready',tag,r['size'],budget['total'])
    expose.compositor(s,folder,tag,r['lightgroups'],False)
    s.render.filepath=str(folder/(tag+'.png'))
    t=time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Cancelled')
    meta['wallIncludingQueue']=round(time.monotonic()-t,3)
    with (folder/(tag+'.png')).open('rb') as f:
        assert list(struct.unpack('>II',f.read(24)[16:24]))==r['size']
    files=[tag+'.png',tag+'.exr']+[tag+'-'+x+'.exr' for x in r['lightgroups']]
    meta['files']={k:rig.digest(folder/k) for k in files}
    run.save(folder/(tag+'.json'),meta)
    print('Saved',tag,meta['wallIncludingQueue'])


if __name__=='__main__':
    main()
