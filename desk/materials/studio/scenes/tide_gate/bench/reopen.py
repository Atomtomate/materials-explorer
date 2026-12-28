"""Reopen a packed harbour and compare any embedded concentrating map numerically."""
from argparse import ArgumentParser
import json
from pathlib import Path
import bpy
import cycles_device
import numpy as np
from .. import expose
from ..water import module as water
from . import photons as P


def verify(file,check_source):
    record = json.loads(file.with_suffix('.json').read_text(encoding='utf8'))
    if check_source:
        for name,value in record['source'].items():
            assert expose.digest(expose.ROOT/name)==value, name
    assert 'FINISHED' in bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    s = bpy.context.scene
    device = cycles_device.configure(s)
    assert s['tideMood']==record['mood']
    assert {k:bool(s['tide'+k]) for k in expose.LIGHTS}==record['lights']
    assert len(s.objects)==record['objects']
    assert s.cycles.samples==record['samples'] and s.cycles.seed==record['seed']
    assert s.cycles.use_denoising and s.render.engine=='CYCLES'
    assert s.compositing_node_group is None
    assert [s.render.resolution_x,s.render.resolution_y]==record['size']
    assert s.view_settings.view_transform=='AgX'
    assert abs(record['exposure']-s.view_settings.exposure)<1.e-6
    cr,target,lens=record['camera']
    assert abs(s.camera.data.lens-lens)<1.e-6
    assert all(abs(q-z)<1.e-5 for q,z in zip(s.camera.location,cr))
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE'), 'External resource'
    info=record['parts'].get('focusing',{})
    stats=dict(device=device,mood=s['tideMood'],objects=len(s.objects),
               blend=expose.digest(file),packed=sum(bool(im.packed_file) for im in bpy.data.images))
    if 'image' in info:
        image=bpy.data.images[info['image']]
        assert image.packed_file and image.colorspace_settings.name=='Non-Color'
        width,height=image.size
        rgba=np.empty(width*height*4,'f')
        image.pixels.foreach_get(rgba)
        rgb=rgba.reshape(height,width,4)[:,:,:3]
        assert np.isfinite(rgb).all() and (rgb>=0).all()
        stairs,skew=info.get('stairs',water.STAIRS),info.get('skew',water.SKEW)
        check=info['measure']
        maps,_=P.solve(record['natural'],info['harmonics'],stairs,skew,water.IOR,sub=check['sub'],
                       seed=check['seed'],seconds=record['parts']['water']['seconds'],layout=info.get('layout'))
        goal=np.ones((height,width),'f')
        for mask,layer in zip(P.masks(stairs,skew,layout=info.get('layout')),maps):
            goal[mask]=layer[mask]
        delta=np.abs(rgb-goal[:,:,None])
        stats.update(peak=float(rgb.max()),meanAbs=float(delta.mean()),maxAbs=float(delta.max()),
                     bits=image.depth,channels=image.channels)
        print(stats,flush=True)
        assert delta.mean()<.0003 and delta.max()<.01
    print(file.name,'reopened',stats['objects'],'objects',stats['packed'],'images',flush=True)
    file.with_suffix('.reopen.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('blend',nargs='+',type=Path)
    p.add_argument('--check-source',action='store_true')
    ns=p.parse_args()
    for path in ns.blend:
        verify(path.resolve(),ns.check_source)
