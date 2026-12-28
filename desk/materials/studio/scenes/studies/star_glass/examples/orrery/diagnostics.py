"""Audit the diagnostic insets without Blender. No writes by default.

Use --raw to compare all delivered photographs with local native captures.
Use --plates with a named group only to add the inspected native exposures
to this example. The main gallery, older studies and raw receipts are read
only. A saved diagnostic can be reused but is never silently replaced.
"""
import argparse
from hashlib import sha256
import json
from io import BytesIO
from PIL import Image
from . import archive, identity, measure, witness
from .terminal import probe


FILE=archive.HERE/'diagnostics.js'
START='window.starEvidence = '
TRIALS={
    'fan':(('almanac','0615-off','fan'),('held','0615-off','fan')),
    'control':(('no-vault','0615-off','fan'),),
    'tip':tuple(('terminal','0615-off',view) for view in ('room','desk','pair')),
    'late':tuple(('terminal','0000-on',view) for view in ('room','desk','pair')),
}


def read():
    text=FILE.read_text(encoding='utf-8')
    assert text.startswith(START) and text.rstrip().endswith(';')
    return json.loads(text[len(START):].rstrip()[:-1])


def sha(data):
    return sha256(data).hexdigest()


def source(name):
    return sha((archive.HERE/name).read_bytes())


def original(trial,frame,view):
    return '-'.join(('held' if trial=='held' else 'almanac',frame,'pair' if view=='fan' else view))


def same(other,datum,keys):
    for k in keys:
        assert datum[k]==other[k],k


def check_record(item,gallery):
    trial,frame,view=item['name'].split('-',1)[0],item['frame'],item['view']
    if item['name'].startswith('no-vault'):
        trial='no-vault'
    assert item['name']=='-'.join((trial,frame,view))
    parent=gallery['frames'][original(trial,frame,view)]
    same(item,parent,('frame','angle','matrix','samples','targetsSHA256','workerSHA256','parts','interior'))
    assert item['reference']==parent['rgbSHA256']
    for obj in ('atlas','reading-lamp'):
        assert item['defaults'][obj]==parent['defaults'][obj]
    assert item['beamError']<.1
    assert item['file']=='plates/'+item['name']+'.webp'
    if trial!='held':
        assert all(item['model'][file]==h==parent['model'][file] for file,h in identity.sources().items())
    if trial!='no-vault':
        assert item['rig']==parent['rig']
    else:
        assert item['rig']!=parent['rig'] and item['rigSource']==parent['rig']
        assert item['control']==dict(panel='Vault',energy=0.,prior=40532000.)
        assert item['rig']==sha(json.dumps((item['rigSource'],item['control']),sort_keys=True,allow_nan=False).encode())
    if view=='fan':
        assert item['factor']==18 and item['rect']==[322,233,60,52]
        assert item['width']==1080 and item['height']==936
        assert item['mesh']==parent['mesh']
        assert item['defaults']==parent['defaults']
        script='vault_control.py' if trial=='no-vault' else 'fan_render.py'
        assert item['diagnosticSHA256']==source(script)
        paths=json.loads((archive.HERE/'mounted.json').read_text(encoding='utf-8'))
        assert item['mountedSHA256']==sha(json.dumps(paths,sort_keys=True).encode())
    else:
        assert trial=='terminal'
        same(item,parent,('factor','rect','width','height'))
        assert item['mesh']!=parent['mesh']
        assert item['defaults']['star-glass']=={**parent['defaults']['star-glass'],'terminalDeg':-15}
        assert item['models']=={p:source(p) for p in ('terminal/study.py','terminal/render.py')}


def edge(a,b):
    """Align the twenty-one columns at the geometric edge before reducing."""
    from . import spread
    import numpy as np
    y=spread.FIRST[None,:]+spread.OFFSET[:,None]
    x=spread.COLUMNS
    profile=lambda im:np.median(np.asarray(im,dtype=float)[y,x]@measure.LUMA,axis=1).round(2).tolist()
    return dict(columns=x.tolist(),first=spread.FIRST.tolist(),offset=spread.OFFSET.tolist(),
                lit=profile(a),dark=profile(b))


def inspect(item,image,gallery):
    check_record(item,gallery)
    assert image.size==(item['width'],item['height'])
    assert item['lumaMAE']<2 and item['lumaP99']<10
    if item['view']=='fan':
        for name,value in item['choices'].items():
            check=witness.sample(image,value['location'])
            assert abs(check['luma']-value['luma'])<5,(name,check,value)
        if 'control' in item:
            other=read()['almanac-0615-off-fan']
            test=edge(measure.image_data(archive.HERE/other['file']),image)
            reference=item['edge']
            assert test.keys()==reference.keys()
            for k,values in test.items():
                target=reference[k]
                assert len(target)==len(values)
                if k in ('lit','dark'):
                    delta=[abs(a-b) for a,b in zip(target,values)]
                    assert max(delta)<6 and sum(delta)/len(delta)<2,(k,max(delta),sum(delta)/len(delta))
                else:
                    assert values==target
    else:
        # Sample both sides of the comparison from the delivered WebPs.
        parent=gallery['frames'][original('terminal',item['frame'],item['view'])]
        source_image=measure.image_data(archive.HERE/parent['file'])
        for key,data,angle in (('original',source_image,0),('terminal',image,-15)):
            sizes={'native'} if item['view']=='pair' else {'native','390','360','240'}
            assert set(item[key])==set(item['span'][key])==sizes
            for size,result in item[key].items():
                width=None if size=='native' else int(size)
                check=probe.sample(data,item,angle,width)
                assert check['centre']==result['centre'] and check['width']==result['width']
                for k,limit in (('light',7),('panel',7),('trough',8),('separation',10)):
                    assert abs(check[k]-result[k])<limit,(item['name'],key,size,k,check[k],result[k])
                neighbour=probe.neighbour(data,item,angle,width)
                recorded=item['span'][key][size]
                assert neighbour[0]==recorded[0] and len(neighbour)==len(recorded)==5
                assert max(abs(u-v) for u,v in zip(neighbour[1:],recorded[1:]))<10,(key,size,neighbour,recorded)


def replay():
    items=read()
    gallery=archive.read_saved()
    choices=None
    meshes=set()
    for name,item in items.items():
        assert name==item['name']
        path=archive.HERE/item['file']
        assert path.stat().st_size==item['bytes'] and sha(path.read_bytes())==item['sha256']
        inspect(item,measure.image_data(path),gallery)
        if item['view']=='fan':
            points={k:v['location'] for k,v in item['choices'].items()}
            if choices is not None:
                assert points==choices
            choices=points
            if 'control' in item:
                assert item['referenceSHA256']==items['almanac-0615-off-fan']['rgbSHA256']
        else:
            meshes.add(item['mesh'])
    assert len(meshes)<=1
    for series in TRIALS.values():
        members={'-'.join(entry) for entry in series}
        assert not members.intersection(items) or members<=items.keys()
    print('Verified',len(items),'diagnostic plates and their controls')


def package(group):
    items=read() if FILE.is_file() else {}
    gallery=archive.read_saved()
    changes={}
    for trial,frame,view in TRIALS[group]:
        name='-'.join((trial,frame,view))
        path=archive.path_for(trial,frame,view)
        im,q=measure.registered(path)
        assert q['frame']==frame and q['view']==view
        same(q,gallery['fixed'],measure.FIXED)
        parent=gallery['frames'][original(trial,frame,view)]
        if name in items:
            assert items[name]['rgbSHA256']==q['rgbSHA256']
            continue
        row=archive.summarise(q)
        row.update(name=name,reference=parent['rgbSHA256'])
        if view=='fan':
            row.update(choices=witness.report(im,witness.locations()))
            for k in ('diagnosticSHA256','mountedSHA256'):
                row[k]=q[k]
            if trial=='no-vault':
                for k in ('rigSource','referenceSHA256','control'):
                    row[k]=q[k]
                assert row['referenceSHA256']==items['almanac-0615-off-fan']['rgbSHA256']
                other,a=measure.registered(archive.path_for('almanac',frame,view))
                assert a['rgbSHA256']==row['referenceSHA256']
                row['edge']=edge(other,im)
            else:
                assert q['pairSHA256']==parent['rgbSHA256']
        else:
            assert q['option']=='terminal'
            other,b=measure.registered(archive.path_for('almanac',frame,view))
            measure.compare(q,b)
            row['models']={p:q['code'][p] for p in ('terminal/study.py','terminal/render.py')}
            row['span']={}
            sizes=(None,) if view=='pair' else (None,390,360,240)
            for key,source_data,angle in (('original',other,0),('terminal',im,-15)):
                row[key]={str(n or 'native'):probe.sample(source_data,q,angle,n) for n in sizes}
                row['span'][key]={str(n or 'native'):probe.neighbour(source_data,q,angle,n) for n in sizes}
        binary,stats=archive.compress(im)
        dest=archive.GALLERY/(name+'.webp')
        row.update(file='plates/'+dest.name,bytes=len(binary),sha256=sha(binary),**stats)
        with Image.open(BytesIO(binary)) as stored:
            inspect(row,stored,gallery)
        if dest.exists():
            assert dest.read_bytes()==binary
        changes[dest]=binary
        items[name]=row
        print(row['file'],len(binary),stats)
    for path,binary in changes.items():
        if not path.exists():
            path.write_bytes(binary)
    if changes:
        FILE.write_text(START+json.dumps(items,sort_keys=True,allow_nan=False,indent=2)+';\n',encoding='utf-8')


def audit_sources(raw=False):
    """Check all delivered plates together, optionally against uncompressed captures."""
    main=archive.read_saved()['frames']
    extra=read()
    assert main.keys().isdisjoint(extra)
    rows={**main,**extra}
    files={}
    for name,row in rows.items():
        path=archive.HERE/row['file']
        assert path==archive.GALLERY/(name+'.webp'),name
        binary=path.read_bytes()
        files[row['file']]=sha(binary)
        assert files[row['file']]==row['sha256'] and len(binary)==row['bytes'],name
        if raw:
            label=row.get('label',name.split('-'+row['frame'])[0])
            p=archive.path_for(label,row['frame'],row['view'],row['samples'])
            im,q=measure.registered(p)
            same(archive.summarise(q),row,('frame','view','angle','rect','factor','samples','matrix','rig',
                                          'width','height','rgbSHA256','mesh','beamError'))
            _,stats=archive.compress(im,binary)
            same(stats,row,('lumaMAE','lumaP99'))
    assert {archive.HERE/f for f in files}==set(archive.GALLERY.glob('*.webp'))
    print('Checked',len(files),'WebPs',('against native RGB and exposure receipts' if raw else 'against saved records'))
    print('SHA-256 of sorted file and digest map',sha(json.dumps(files,sort_keys=True).encode()))
    if raw:
        for key in ('lumaMAE','lumaP99','beamError'):
            print('Maximum',key,max(row[key] for row in rows.values()))


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    mode=args.add_mutually_exclusive_group()
    mode.add_argument('--raw',action='store_true',help='Also verify every native PNG and exposure receipt in scratch')
    mode.add_argument('--plates',choices=tuple(TRIALS),help='Add a controlled group of reviewed local photographs')
    cfg=args.parse_args()
    if cfg.plates:
        package(cfg.plates)
    replay()
    audit_sources(cfg.raw)
