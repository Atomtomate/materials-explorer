"""An empty-scene cross-check on all three planet shaders at the working lens.

Force the CPU only for an independent preview of the analytic world. The
full sky, cameras and surfaces are also tested together on the GPU.
"""
from pathlib import Path
from argparse import ArgumentParser
import json
import bpy
import numpy as np
from PIL import Image
from .. import expose, vault, limb


def plate(dest,variation,mood,width,samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    c,r=s.cycles,s.render
    r.engine='CYCLES'
    backend=expose.configure(s,'CPU')
    s['tideMood']=mood
    expose.camera(s,'inlet')
    r.threads_mode,r.threads='FIXED',3
    c.samples,c.seed,c.use_adaptive_sampling,c.use_denoising=samples,1827,False,False
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode,r.image_settings.color_depth='RGB','16'
    s.view_settings.view_transform='AgX'
    s.view_settings.look,s.view_settings.exposure='AgX - Medium High Contrast',0
    q=variation if variation!='first' else False
    key=vault.build(s,high=True,slivers=True,azure=True,dawn=(21.,8.2),limb=q)
    h=width*9//16
    r.resolution_x,r.resolution_y,r.resolution_percentage=width,h,100
    r.use_border=r.use_crop_to_border=True
    r.border_min_x,r.border_max_x=0.,1.
    r.border_min_y,r.border_max_y=.5,1.
    # No secondary rays, spatial lighting tables or path shortcuts.
    s.world.cycles.sampling_method='NONE'
    file=dest/(mood+'-'+variation+'.png')
    assert not file.exists()
    r.filepath=str(file)
    bpy.ops.render.render(write_still=True)
    rgb=np.asarray(Image.open(file).convert('RGB')).astype('float32')
    y=rgb@np.array([.2126,.7152,.0722])
    assert y.shape==(h//2,width)
    f=width/1024.
    def patch(x,y0,n,m):
        sl=y[round(y0*f):round((y0+m)*f),round(x*f):round((x+n)*f)]
        delta=sl[:,1:]-sl[:,:-1]
        return dict(n=int(sl.size),mean=float(sl.mean()),std=float(sl.std()),
                    adjacent=float(np.abs(delta).mean()),q=np.percentile(sl,[5,50,95]).tolist())
    region=patch(480,13,72,48)
    record=dict(file=file.name,sha=expose.digest(file),backend=backend,camera=expose.VIEWS['inlet'],
                mood=mood,version=bpy.app.version_string,natural=key,setting=variation,
                sample=region,witness=patch(809,10,110,155),samples=samples,width=width,
                scripts={m.__name__:expose.digest(Path(m.__file__)) for m in (vault,limb)})
    print(file.name,region,flush=True)
    return record


def check(dest,options,width,samples,hours):
    dest.mkdir(exist_ok=True,parents=True)
    assert width%32==0
    index=[]
    for mood in hours:
        first=None
        for opt in options:
            data=plate(dest,opt,mood,width,samples)
            if first:
                assert data['natural']==first['natural']
                assert data['witness']==first['witness']
            else:
                first=data
            index.append(data)
    (dest/'weather.json').write_text(json.dumps(index,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('dest',type=Path)
    p.add_argument('--width',type=int,default=1024)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--states',nargs='+',default=('first','limb','belts'))
    p.add_argument('--hours',nargs='+',default=('dawn','night','day'))
    a=p.parse_args()
    check(a.dest,a.states,a.width,a.samples,a.hours)
