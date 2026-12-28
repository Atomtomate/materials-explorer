"""Read the sun through the anti-reflection film on the room's flat sight.

    python -B -u -m scenes.qa.flint NAME

Only in-memory copies of the sight are used. Keep the two stars, glass
thickness, source colour and the rest of the observatory in place.
"""
from pathlib import Path
import json
import os
import re
import sys
import time
import bpy
from cycles_device import configure
from ..chamber import shine,shelter
from ..trial import stage,evidence
from .lab import fingerprint


def run(label):
    if not re.fullmatch('[a-z][a-z0-9-]{0,40}',label):
        raise ValueError('Pass a local study name')
    root=Path(os.environ.get('STAR_GLASS_CACHE','.work/star-glass')).resolve()/'prints'/label
    frame='1915-on'
    record=json.loads((root/'final'/(frame+'.json')).read_text(encoding='utf-8'))
    plan=record['plan']
    assert plan['frame']==frame
    assert record['pass']['renderer']==bpy.app.version_string
    source=root/'Room.blend'
    assert fingerprint(source)==plan['stageSHA256']
    dest=root/'research/flint'
    dest.mkdir(exist_ok=True,parents=True)
    job={**plan,'width':1664,'samples':32,'stage':str(source)}
    s,m,defaults=stage.reopen(job)
    r=s.render
    r.resolution_x,r.resolution_y=job['width'],job['width']*9//16
    crop=(.099,.048,.396,.464)
    left,top,right,bottom=crop
    r.use_border=r.use_crop_to_border=True
    r.border_min_x,r.border_max_x=left,right
    r.border_min_y,r.border_max_y=1-bottom,1-top
    r.threads=6
    s.cycles.samples=job['samples']
    device=configure(s,job['backend'])
    assert device['device']==record['pass']['device']
    distant,rig=shine.expose(s,m,job)
    assert rig==record['pass']['rig']
    assert evidence.measure(s)==record['pass']['fixed']
    shelter.attach(s)
    shell=bpy.data.objects['SG · globe.shell']
    sight=shell.data.materials[0]
    film=next(n for n in sight.node_tree.nodes if n.type=='BSDF_GLASS')
    n=film.inputs['Thin Film IOR'].default_value
    layer=film.inputs['Thin Film Thickness']
    lamp=next(o for o in s.objects if o.type=='LIGHT' and o.data.name=='West sun on the glass')
    power=lamp.data.energy
    default=layer.default_value
    assert abs(n-1.23)<1e-5 and power>0
    wavelength=default*4*n
    tests={'control':(wavelength,1.),'dim':(wavelength,.217),
           'blue':(475.,.217),'violet':(453.,.217),'fine':(475.,.052)}
    info={'frame':frame,'device':device,'geometry':record['pass']['fixed']['geometrySHA256'],
          'stageSHA256':plan['stageSHA256'],'gate':[1664,936],'crop':crop,'samples':s.cycles.samples,
          'seed':s.cycles.seed,'index':n,'initialEnergy':power,'settings':{},'files':{}}
    for key,(target,gain) in tests.items():
        path=dest/(key+'.png')
        layer.default_value=target/(4*n)
        lamp.data.energy=power*gain
        r.filepath=str(path)
        start=time.monotonic()
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        info['settings'][key]={'nm':target,'gain':gain,'thickness':layer.default_value}
        info['files'][key+'.png']=fingerprint(path)
        print('FILM',key,info['settings'][key],round(time.monotonic()-start,1))
        (dest/'index.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
    layer.default_value=default
    lamp.data.energy=power
    assert evidence.measure(s)==record['pass']['fixed']
    assert fingerprint(source)==plan['stageSHA256']


if __name__=='__main__':
    run(sys.argv[1])
