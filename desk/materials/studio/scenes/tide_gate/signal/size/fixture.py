"""Run a single optional change on the locked model-4 inlet."""
from argparse import Namespace
import importlib
import json
from pathlib import Path
import sys
import types

import bpy
import cycles_device

from .. import kite,prism,module
from ..globe.rig import digest
from ..globe import trace

ROOT = Path(__file__).parent
DEST = Path('D:/Constellate-render-cache/TideGate/signal/globe-4')
LOCK = json.loads((ROOT/'lock.json').read_text(encoding='utf-8'))
FITS = ['wind','crown','shoal','rim55','prism','cartridge']
CARRIERS = ['pivots','meridians','valve','staff','buoys','stand']
BOX = (84,44,288,288)


def lock(snapshot):
    for key,want in LOCK.items():
        assert digest(snapshot/key)==want, key
    assert digest(cycles_device.__file__)==LOCK['cycles_device.py']
    for lib in (prism,module):
        key='scenes/tide_gate/signal/'+Path(lib.__file__).name
        assert digest(lib.__file__)==LOCK[key]
    folder=snapshot/'scenes'/'tide_gate'
    pkg=types.ModuleType('t5_model4')
    pkg.__path__=[str(folder.resolve())]
    sys.modules[pkg.__name__]=pkg
    return importlib.import_module('.expose',pkg.__name__)


def assemble(expose,mood,switch=True,seed=1827,device=None):
    lamps=['all'] if switch else [k for k in expose.LIGHTS if k!='Star']
    args=Namespace(width=1024,view='inlet',samples=36,seed=seed,bounces=5,groups=True,
                   control=[],ev=0.,lamps=lamps,without=[],fit=FITS,fittings=CARRIERS)
    s,r=expose.assemble(args,mood,device)
    assert r['parts']['signal']['cut']=='prism'
    assert r['parts']['glass']['startPolarDeg']==55
    assert r['parts']['signal']['active']==(switch and mood!='day')
    assert (r['objects'],r['faces'])==(249,796120)
    assert {'scenes/tide_gate/'+k:h for k,h in r['source'].items()}=={
        k:h for k,h in LOCK.items() if k.startswith('scenes/')}
    assert not any(ob.data.energy for ob in s.objects if mood=='day' and ob.type=='LIGHT'
                   and ob.data.type!='SUN')
    r.update(fixture='model-4',revision=digest(ROOT/'lock.json'))
    return s,r


def settle(s,r,form,opaque=False):
    """The comparison starts from the coordinator's exact prism, every time."""
    assert form in ('prism','kite','unscaled','balance')
    gem=s.objects[trace.ROSE]
    if form!='prism':
        group=s.collection.children[r['parts']['signal']['collection']]
        r['treatment']=kite._apply(group,equal=form!='unscaled')
        if form=='balance':
            r['treatment']['tableHalves']=kite._balance(group,r['lights']['Star'])
    if opaque:
        # Diagnostic of transmitted background, for daylight only.
        assert r['mood']=='day'
        for m in gem.data.materials:
            m.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=0.
        r['opaque']=True
    bpy.context.view_layer.update()
    assert gem.lightgroup=='Star'
    r['gain']={m.name:m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value
               for m in gem.data.materials}
    if not r['lights']['Star']:
        assert not any(r['gain'].values())
    expected=8.75 if form=='balance' else 10.
    assert r['gain'][module.PREFIX+'Table']==(expected if r['lights']['Star'] else 0.)


def crop(s):
    x,y,w,h=BOX
    c=s.camera.data
    r=s.render
    assert (r.resolution_x,r.resolution_y,c.lens)==(1024,576,32)
    assert c.sensor_fit=='HORIZONTAL' and c.sensor_width==36
    r.resolution_x,r.resolution_y=w,h
    c.lens=32*1024/w
    c.shift_x,c.shift_y=(x+w*.5-512)/w,(288-y-h*.5)/w
    bpy.context.view_layer.update()
    return dict(parent=[1024,576],box=BOX,lens=c.lens,shift=[c.shift_x,c.shift_y])
