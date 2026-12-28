"""One private Model 9 camera border per FIFO turn. No changes to the host."""
import argparse
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import struct
import sys
import time
from types import ModuleType, SimpleNamespace

import bpy
import cycles_device
import numpy as np


HOST=Path("D:/Constellate-render-cache/TideGate/joint/model-9")
LAB=HOST.parents[1]/'glass/lock9'
CAMERA=(1280,720)
BORDER=(60,0,508,432)
FITS="wall ledge smalt octant kite cartridge".split()
FITTINGS="pivots meridians valve staff buoys stand cleat reader".split()
CRAFT=("transit sockets high spillway wake slivers azure wick rain hill spring launch "
       "bracket footlight whitewater turnwake abutment roses ports race ridge petals").split()
CASES=('clear','cool','octant')
HOURS=('day','night','dawn')


def read(file):
    return json.loads(file.read_text(encoding="utf-8-sig"))


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def snapshot(root):
    return {f.relative_to(root).as_posix():digest(f) for f in root.rglob("*.py")}


def load(lab,host):
    code=lab/'code'
    assert code.resolve()!=(host/'code').resolve()
    pinned=read(lab/'snapshot.json')
    assert all(snapshot(folder)==pinned for folder in (code,host/'code'))
    assert digest(cycles_device.__file__)==pinned['cycles_device.py']
    name='model9glass'
    namespace=ModuleType(name)
    namespace.__path__=[str((code/'scenes/tide_gate').resolve())]
    sys.modules[name]=namespace
    # Match the imports in the command-line launcher. Every arm loads the same code.
    for mod in ('bench.photons','glass.quiet','glass.option','glass.turn'):
        import_module(name+'.'+mod)
    return import_module(name+'.expose')


def args_for(mood):
    return SimpleNamespace(width=CAMERA[0],view='inlet',crop=list(BORDER),
        samples=64,seed=1827,bounces=5,groups=True,lamps=['all'],ev=0.,
        without=[],control=[],craft=CRAFT,fit=FITS,fittings=FITTINGS,
        spectrum='quiet',sub=4,flux_seed=609,focus='chord',
        analyser=None,dawn_key=[22.5,8.2] if mood=='dawn' else None)


def content(scene):
    """Fingerprint every mesh, transform, material assignment and light group."""
    groups={k:sha256() for k in ('host','glass','water','jewel')}
    for obj in sorted(scene.objects,key=lambda o:o.name):
        name=obj.name
        kind=('water' if name=='Glass · Dew' else 'glass' if name.startswith('Glass · ')
              else 'jewel' if name.startswith('Signal · ') else 'host')
        h=groups[kind]
        h.update(repr((name,obj.type,obj.hide_render,obj.lightgroup)).encode())
        h.update(np.asarray(obj.matrix_world,dtype='<f4').tobytes())
        if obj.type=='LIGHT':
            h.update(repr((obj.data.type,obj.data.energy,tuple(obj.data.color))).encode())
        if obj.type!='MESH':
            continue
        mesh=obj.data
        if kind!='glass':
            h.update(repr([m.name if m else None for m in mesh.materials]).encode())
        for data,tag,arity,fmt in [(mesh.vertices,'co',3,np.float32),
                                  (mesh.loops,'vertex_index',1,np.int32),
                                  (mesh.polygons,'loop_start',1,np.int32),
                                  (mesh.polygons,'use_smooth',1,bool),
                                  (mesh.polygons,'material_index',1,np.int32)]:
            if kind=='glass' and tag=='material_index':
                continue
            values=np.empty(len(data)*arity,fmt)
            data.foreach_get(tag,values)
            h.update(values.tobytes())
    return {k:v.hexdigest() for k,v in groups.items()}


def assemble(exp,host,mood,case):
    baseline=read(host/(mood+'.json'))
    fitting=exp.fitting
    original=fitting.build
    count=[]
    def select(scene,tag,kind):
        if tag!='glass':
            return original(scene,tag,kind)
        assert kind=='octant' and not count
        count.append(kind)
        if case=='cool':
            return import_module('model9glass.glass.quiet').build(scene,'field',cool=True,roughness=.080)
        return original(scene,tag,case)
    try:
        fitting.build=select
        # The frozen assemble function resets then calls cycles_device.configure.
        scene,rec=exp.assemble(args_for(mood),mood,baseline['device'])
    finally:
        fitting.build=original
    assert count==['octant']
    rec=json.loads(json.dumps(rec))
    for k in ('mood','camera','view','version','device','seed','exposure','volumeBounces',
              'clampIndirect','natural','lights','fit','fittings','craft','lightgroups',
              'objects','faces','vertices'):
        assert rec[k]==baseline[k],k
    assert tuple(rec['fullSize'])==CAMERA and rec['size']==[448,432] and rec['samples']==64
    for tag,obj in baseline['parts'].items():
        if tag!='glass':
            assert rec['parts'][tag]==obj, tag
    extra=set(rec['source'])-set(baseline['source'])
    assert extra=={'glass/quiet.py','glass/tint.py'},extra
    for key,value in baseline['source'].items():
        assert rec['source'][key]==value,key
    item=rec['parts']['glass']
    assert item['state']=='field' and item['mood']==mood and not item['emitters']
    assert item['drops']==15 and item['startPolarDeg']==55 and item['film_ior']==1.23
    assert item.get('bevels',0)==(8 if case=='octant' else 0)
    assert item['rearRoughness']==(.08 if case=='cool' else 0)
    if case=='octant':
        assert item==baseline['parts']['glass']
    if case=='cool':
        assert item['rearSurfaceRGB']==[.68,.78,.9] and not item['rearVolume']
    for obj in scene.objects:
        if obj.name.startswith('Glass · '):
            assert obj.type=='MESH'
            assert not any(n.type in ('EMISSION','VOLUME_ABSORPTION','VOLUME_SCATTER')
                           for m in obj.data.materials for n in m.node_tree.nodes)
        if mood=='day' and obj.type=='LIGHT' and obj.data.energy:
            assert obj.data.type=='SUN' and obj.name==rec['natural']['source']
    assert not any(rec['parts']['sockets']['checks']['intersections'].values())
    assert rec['parts']['signal']['active']==(mood!='day')
    assert rec['parts']['signal']['cut']=='kite' and rec['parts']['signal']['horizontalMm']==149.
    assert all(k==(mood!='day') for k in rec['lights'].values())
    assert rec['parts']['focusing']['spectrum']=='quiet'
    assert rec['parts']['focusing']['measure']['sub']==4
    assert scene.cycles.use_adaptive_sampling is False
    rec['frozenFit']=rec['fit'].copy()
    rec['fit']['glass']={'cool':'quiet.build(cool=True,roughness=.080)','clear':'clear','octant':'octant'}[case]
    rec['record']=dict(case=case,parameters=vars(args_for(mood)),geometry=content(scene),
                       display=[scene.view_settings.view_transform,scene.view_settings.look],
                       frozen=digest(host/(mood+'.json')),runner=digest(__file__))
    return scene,rec


def render(exp,lab,host,mood,case,inspect=False):
    dest=lab/('inspection' if inspect else 'frames')/case
    dest.mkdir(exist_ok=True,parents=True)
    name=dest/(mood+'.json')
    if not inspect and list(dest.glob(mood+'.*')):
        raise FileExistsError(name)
    print('Preparing',mood,case,flush=True)
    scene,rec=assemble(exp,host,mood,case)
    if not inspect:
        exp.compositor(scene,dest,mood,rec['lightgroups'],False)
        png=dest/(mood+'.png')
        scene.render.filepath=str(png)
        started=time.monotonic()
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError('Cancelled')
        rec['wallIncludingQueue']=round(time.monotonic()-started,3)
        header=png.read_bytes()[:26]
        assert struct.unpack('>IIBB',header[16:26])==(*rec['size'],16,2)
        files=[png,dest/(mood+'.exr')]+[dest/(mood+'-'+k+'.exr') for k in rec['lightgroups']]
        rec['files']={f.name:digest(f) for f in files}
    name.write_text(json.dumps(rec,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
    print('Confirmed',mood,case,rec.get('wallIncludingQueue','geometry'),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lab',type=Path,default=LAB)
    parser.add_argument('--host',type=Path,default=HOST)
    parser.add_argument('--hours',nargs='+',choices=HOURS,default=HOURS)
    parser.add_argument('--cases',nargs='+',choices=CASES,default=CASES)
    parser.add_argument('--inspect',action='store_true')
    a=parser.parse_args()
    exp=load(a.lab,a.host)
    for mood in a.hours:
        for case in a.cases:
            render(exp,a.lab,a.host,mood,case,a.inspect)


if __name__=='__main__':
    main()
