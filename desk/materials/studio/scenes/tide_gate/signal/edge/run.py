"""An isolated passive bevel test on model-9. A 192 × 162 crop per queue turn."""
from argparse import ArgumentParser,Namespace
import hashlib
from importlib import import_module
import json
from pathlib import Path
import struct
import sys
import time
import types

import bpy
import cycles_device

from .. import kite,prism,module
from ..globe import rig,trace
from . import option

HERE=Path(__file__).parent
LOCK=json.loads((HERE/'lock.json').read_text(encoding='utf-8'))
BASE=Path('D:/Constellate-render-cache/TideGate')
BOX=(128,108,320,270)
COLOURS={'base':prism._CROWN['Girdle'][0],'cobalt':option.COBALT,'pale':(.95,.988,1.)}


def stamp(values):
    return hashlib.sha256(repr(values).encode()).hexdigest()


def lock(root,mood):
    receipt=root/(mood+'.json')
    assert rig.digest(receipt)==LOCK[mood]
    rec=json.loads(receipt.read_text(encoding='utf-8'))
    code=root/'code'/'scenes'/'tide_gate'
    assert rig.digest(cycles_device.__file__)==LOCK['device']
    assert len(rec['source'])==70
    for name,h in rec['source'].items():
        assert rig.digest(code/name)==h,name
    for lib in (module,kite,prism):
        assert rig.digest(lib.__file__)==rec['source']['signal/'+Path(lib.__file__).name]
    pkg=types.ModuleType('t5_model9')
    pkg.__path__=[str(code.resolve())]
    sys.modules[pkg.__name__]=pkg
    return import_module('.expose',pkg.__name__),rec


def assemble(expose,rec,enabled=True):
    focus=rec['parts']['focusing']
    lamps=['all'] if enabled else [k for k in expose.LIGHTS if k!='Star']
    options=Namespace(width=1024,view='inlet',samples=40,seed=1827,bounces=5,groups=True,
        control=[],ev=0.,lamps=lamps,without=[],fit=list(rec['fit'].values()),crop=BOX,
        fittings=rec['fittings'],craft=rec['craft'],focus=focus['mode'],spectrum=focus['spectrum'],
        sub=focus['measure']['sub'],flux_seed=focus['measure']['seed'])
    s,r=expose.assemble(options,rec['mood'])
    for k in ('objects','faces','device','version','source','seed','samples','fit','fittings','craft',
              'camera','natural','lightgroups','volumeBounces','clampIndirect','exposure'):
        assert json.loads(json.dumps(r[k]))==rec[k],k
    assert (r['faces'],r['objects'],r['size'])==(1050277,287,[192,162])
    assert r['parts']['signal']['cut']=='kite' and r['parts']['glass']['bevels']==8
    for key,value in rec['lights'].items():
        assert r['lights'][key]==(value and (enabled or key!='Star'))
    if rec['mood']=='day':
        assert not any(obj.data.energy for obj in s.objects if obj.type=='LIGHT' and obj.data.type!='SUN')
    return s,r


def inputs(s):
    """Fingerprint geometry, active inputs and all non-colour scalar surface controls."""
    obj=s.objects[trace.ROSE]
    mesh=obj.data
    info=dict(vertices=stamp([tuple(v.co) for v in mesh.vertices]),
              faces=stamp([(tuple(f.vertices),f.material_index) for f in mesh.polygons]))
    gains={}
    for m in mesh.materials:
        b=m.node_tree.nodes.get('Principled BSDF').inputs
        key=m.name.removeprefix(module.PREFIX)
        source=b['Emission Color'].links[0].from_node
        assert source.inputs[0].links[0].from_socket.name=='Backfacing'
        assert tuple(source.inputs[2].default_value[:3])==(0,0,0)
        row=dict(emission=list(source.inputs[1].default_value[:3]),rough=b['Roughness'].default_value,
                 ior=b['IOR'].default_value,transmission=b['Transmission Weight'].default_value)
        gains[key]=b['Emission Strength'].default_value
        base=list(b['Base Color'].default_value[:3])
        if key=='Girdle':
            colour=base
        else:
            row.update(colour=base)
        info[key]=row
    return dict(invariant=info,colour=colour,gains=gains)


def validate(device):
    cases=[]
    for mood,switch,state,split in (('day',True,'field',False),('day',True,'field',True),
        ('night',False,'field',False),('dawn',True,'control',True),
        ('dawn',True,'field',False),('night',True,'field',True)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s=bpy.context.scene
        assert device==cycles_device.configure(s,device['backend'])
        s['tideStar'],s['tideMood']=switch,mood
        def signature():
            return (s.world,s.camera,s.compositing_node_group,s.render.engine,s.cycles.samples,tuple(s.items()))
        before=signature()
        report=option.build(s,state,balance=split)
        bpy.context.view_layer.update()
        assert signature()==before and not bpy.data.lights and len(s.objects)==5
        a=inputs(s)
        allowed=mood!='day' and state=='field' and switch
        assert allowed==report['active']==bool(max(a['gains'].values()))
        assert max(abs(p-q) for p,q in zip(a['colour'],option.COBALT))<1e-6
        if not allowed:
            assert len(a['gains'])==6 and not any(a['gains'].values())
        cases.append(dict(mood=mood,switch=switch,state=state,balance=split,active=allowed,**a))
    return cases


def aperture(s,rec,geom):
    """Recheck the installed shell and mark sets. The bevel never moves an edge."""
    tree=trace.Tree(s,(*trace.SELECT,rec['parts']['sockets']['object']))
    shell=trace.Tree(s,(trace.SHELL,))
    eye=trace.Sensor(s)
    marks=trace.marks(eye,tree,shell)
    data=json.loads((geom/'kite.json').read_text(encoding='utf-8'))['view']
    visible=[]
    girdle=[]
    for y in range(138,240):
        for x in range(177,281):
            p=tree.through(eye.o,eye.ray(2*x+1,2*y+1))
            if p.hit and p.hit.obj==trace.ROSE:
                visible.append([x,y])
                if p.hit.mat==module.PREFIX+'Girdle':
                    girdle.append([x,y])
    assert visible==data['masks']['stone']
    assert girdle==data['facets']['Girdle']
    for k,row in marks.items():
        native=data['marks'][k]
        assert stamp(row['pixels'])==native['twiceStamp']
        for x,y in native['ids']:
            assert tree.through(eye.o,eye.ray(2*x+1,2*y+1)).hit.obj==trace.IVORY
    return dict(stone=stamp(visible),girdle=stamp(girdle),counts=[len(visible),len(girdle)],
                marks={k:stamp(a['pixels']) for k,a in marks.items()})


def run():
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('mood',choices=['day','night','dawn'])
    cli.add_argument('cases',nargs='+',help='base cobalt pale or a name followed by 2 for the repeat')
    cli.add_argument('--root',type=Path,default=BASE/'joint'/'model-9')
    cli.add_argument('--geom',type=Path,default=BASE/'signal'/'globe-4'/'geometry')
    cli.add_argument('--dest',type=Path,default=BASE/'signal'/'globe-9')
    cli.add_argument('--off',action='store_true',help='Disable only Star before assembly')
    args=cli.parse_args()
    args.dest.mkdir(parents=True,exist_ok=True)
    tagbase=args.mood+('-off' if args.off else '')
    for name in args.cases:
        if (args.dest/(tagbase+'-'+name+'.json')).exists():
            raise FileExistsError(name)
        assert name.removesuffix('2') in COLOURS
    expose,rec=lock(args.root,args.mood)
    s,r=assemble(expose,rec,not args.off)
    view=aperture(s,rec,args.geom)
    ref=inputs(s)
    for name in args.cases:
        tag=tagbase+'-'+name
        tone=name.removesuffix('2')
        s.cycles.seed=7643 if name.endswith('2') else 1827
        option._tint(s.objects[trace.ROSE],COLOURS[tone])
        bpy.context.view_layer.update()
        state=inputs(s)
        assert state['invariant']==ref['invariant'] and state['gains']==ref['gains']
        assert bool(max(state['gains'].values()))==r['lights']['Star']
        assert s.objects[trace.ROSE].lightgroup=='Star'
        groups=r['lightgroups']
        expose.compositor(s,args.dest,tag,groups,False)
        s.render.filepath=str(args.dest/(tag+'.png'))
        meta={k:r[k] for k in ('device','version','size','exposure','volumeBounces','clampIndirect','camera',
              'fullSize','clip','samples','mood','natural','lights','lightgroups','objects','faces')}
        sources=(__file__,option.__file__,trace.__file__,rig.__file__,kite.__file__,prism.__file__,module.__file__)
        meta.update(seed=s.cycles.seed,tag=tag,model=LOCK[args.mood],view=view,shader=state,
                    worker={Path(p).name:rig.digest(p) for p in sources})
        print('Ready',tag,view['counts'],state['colour'],state['gains'])
        t=time.monotonic()
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError('Cancelled')
        meta['wallIncludingQueue']=round(time.monotonic()-t,3)
        with (args.dest/(tag+'.png')).open('rb') as f:
            assert struct.unpack('>II',f.read(24)[16:24])==(192,162)
        files=[tag+'.png',tag+'.exr']+[tag+'-'+x+'.exr' for x in groups]
        meta['files']={k:rig.digest(args.dest/k) for k in files}
        (args.dest/(tag+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print('Saved',tag,meta['wallIncludingQueue'])
    if args.mood=='day' and not args.off:
        cases=validate(r['device'])
        (args.dest/'switches.json').write_text(json.dumps(cases,indent=2)+'\n',encoding='utf-8')
        print('Switch checks',len(cases))


if __name__=='__main__':
    run()
