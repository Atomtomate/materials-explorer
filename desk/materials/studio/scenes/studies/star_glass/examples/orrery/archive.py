"""Tools for archiving the matched shots in this directory.

Without --plates the auditor reads the gallery and its receipt only. --plates
requires the native PNG and JSON files and replaces this study's own gallery.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import io
import json
import re
from PIL import Image
import numpy as np
from . import measure,glare,returns,ports,points,rays,almanac,depth

HERE=Path(__file__).resolve().parent
WORK=measure.SCRATCH
GALLERY=HERE/'plates'
NAME=re.compile(r'([a-z0-9-]+)-(0615-off|0000-on)-([a-z]+)-([0-9]+)$')
PREFIX='window.orbitPhotos = '
RECEIPT=HERE/'proofs.js'
# The room inventory has direct links to these shared plates. Their bytes
# are kept even when the gallery expands or WebP library versions change.
PROTECTED={
    'held-0615-off-desk':'67b67d3edd3facc48eae5bc330816e87745e7044b68ae41b0874aa892f27a60b',
    'orbit-0615-off-desk':'9bbf1f924c1ae10ea1488191e80ca5f5a4715491cb3d776359834fcc37a9ee8d',
    'rete-0615-off-desk':'e3d36b172ac89ba2cadbd59f4d3a5cc963111d3e138be9668a795fe9085e5f0e',
    'vault-0615-off-desk':'b2bfaf03af0bf59597078d0b4b7dd6ab858801c0ebd7f23fe185f9e9fbdc7d3d',
}


def read_saved():
    receipt=RECEIPT.read_text(encoding='utf-8')
    assert receipt.startswith(PREFIX) and receipt.rstrip().endswith(';')
    return json.loads(receipt[len(PREFIX):].rstrip()[:-1])


def size_bytes(im):
    stream=io.BytesIO()
    im.save(stream,format='WEBP',method=6,quality=96,exact=True)
    return stream.getvalue()


def compress(im,material=None):
    if material is None:
        material=size_bytes(im)
    with Image.open(io.BytesIO(material)) as check:
        signal=np.asarray(im,dtype=np.float32)@measure.LUMA
        stored=np.asarray(check,dtype=np.float32)@measure.LUMA
        err=np.abs(signal-stored)
    return material,{'lumaMAE':round(float(err.mean()),4),'lumaP99':round(float(np.percentile(err,99)),2)}


def path_for(label,frame,view,samples=28):
    return WORK/f'{label}-{frame}-{view}-{samples}.png'


def summarise(q):
    return {k:q[k] for k in ('frame','view','rig','angle','rect','factor','samples','matrix','width',
                               'height','rgbSHA256','parts','interior','defaults','targetsSHA256','workerSHA256')}|dict(
        beamError=round(q['registration']['maxErrorPx'],5),mesh=q['fixed']['geometrySHA256'],
        model={k:v for k,v in q['code'].items() if k in ('study.py','vault.py','materials.py','render.py','orbit.py','spark.py','flute.py','speculum.py','receiver.py','eclipse.py','shade.py','folds.py','pointers.py','almanac.py','rays.py','margin.py')})


def package(series):
    rows={}
    gates={}
    sources={}
    initial=None
    previous=read_saved()['frames'] if RECEIPT.exists() else {}
    assert len(set(series))==len(series)
    for label,frame,view,samples in series:
        raw=path_for(label,frame,view,samples)
        assert NAME.fullmatch(raw.stem),raw
        im,q=measure.registered(raw)
        if not initial:
            initial={k:q[k] for k in measure.FIXED}
        assert initial=={k:q[k] for k in measure.FIXED},raw
        key=frame,view,samples
        if key in gates:
            measure.compare(gates[key],q)
        gates[key]=q
        parents=q['fixed']['geometrySHA256']
        assert sources.setdefault(label,parents)==parents,raw
        entry=summarise(q)
        entry['stats']=measure.analyse(im,q)
        if view in ('desk','pair','left','centre','right'):
            entry['returnProbe']=returns.compare(im,q)
        if view in ('left','right'):
            entry['movingLight']=returns.shift(im,q)
        if view=='pair':
            entry['portCheck']=ports.image_check(im,q)
            entry['white']=returns.white(im,q)
            if label!='held':
                sample=points.sample(im,q)
                entry['largeMarkers']=points.divisions(im,q)
                entry['figures']={k:v for k,v in sample.items() if k!='details'}
        if view=='room' and label=='almanac':
            entry['record']=almanac.locations(q)
        if view=='desk':
            entry['glare']=glare.check(im,q)
        file=GALLERY/f'{label}-{frame}-{view}.webp'
        archived=previous.get(file.stem,{})
        binary=None
        if file.exists() and archived.get('rgbSHA256')==q['rgbSHA256']:
            # Reuse only the bytes of this exact native capture. Recompute
            # all optical statistics and compare the compressed copy again.
            binary=file.read_bytes()
            assert sha256(binary).hexdigest()==archived['sha256']
        binary,deltas=compress(im,binary)
        assert deltas['lumaMAE']<2 and deltas['lumaP99']<10
        entry.update(deltas)
        entry['file']=file.relative_to(HERE).as_posix()
        entry['sha256']=sha256(binary).hexdigest()
        entry['bytes']=len(binary)
        entry['label']=label
        if file.stem in PROTECTED and entry['sha256']!=PROTECTED[file.stem]:
            raise ValueError(f'The room comparison references {file.name}. Keep its original bytes.')
        assert file.stem not in rows
        rows[file.stem]=(entry,binary)
        print(file.name,len(binary),'bytes',deltas,flush=True)
    probes={}
    for label,frame,view,samples in series:
        if view=='left' and (label,frame,'right',samples) in series:
            key=label+'-'+frame
            motion=measure.motion(*[path_for(label,frame,v,samples) for v in depth.VIEWS])
            gates=[rows[key+'-'+v][0] for v in depth.VIEWS]
            for name in depth.NAMES:
                if name in motion:
                    motion[name].update(depth.estimate(motion[name],gates))
            # Only publish the six preregistered sights. The exploratory lower
            # tip can disappear behind the scale in one of the side views.
            probes[key]={k:motion[k] for k in depth.NAMES if k in motion}
    archive=dict(fixed=initial,frames={k:v[0] for k,v in rows.items()},tracking=probes)
    assert previous.keys()<=rows.keys(), 'Do not drop an earlier frame'
    GALLERY.mkdir(exist_ok=True)
    for entry,binary in rows.values():
        target=HERE/entry['file']
        if target.exists():
            if target.read_bytes()==binary:
                continue
            if target.stem in PROTECTED:
                raise ValueError(f'Protected plate {target.name} appears to have changed.')
        target.write_bytes(binary)
    RECEIPT.write_text(PREFIX+json.dumps(archive,sort_keys=True,allow_nan=False,indent=2)+';\n',encoding='utf-8')


def verify():
    data=read_saved()
    fixed=data['fixed']
    assert fixed['seed']==23 and fixed['device']['backend']=='CUDA'
    assert fixed['active']==[[fixed['device']['backend'],fixed['device']['device']]]
    assert fixed['transform']=='AgX' and fixed['exposure']==1. and fixed['denoise']
    assert not fixed['adaptive'] and fixed['bounces']==6 and fixed['transmission']==5
    assert {f'{label}-{frame}-{view}' for label,frame,view,_ in planned()}==set(data['frames'])
    assert set(PROTECTED)<=set(data['frames'])
    reference=data['frames']['held-0615-off-desk']
    rigs={}
    sources={}
    gates={}
    for name,q in data['frames'].items():
        assert q['label']==q['interior']==q['defaults']['star-glass'].get('interior','held')
        for component in ('atlas','reading-lamp'):
            assert q['defaults'][component]==reference['defaults'][component]
        for field in ('targetsSHA256','workerSHA256'):
            assert q[field]==reference[field]
        assert q['rig']==rigs.setdefault(q['frame'],q['rig'])
        assert q['defaults']['star-glass']['cut']=='table'
        assert q['samples']==28
        eye,orientation=rays.camera(q['angle'])
        pose=np.array(q['matrix'])
        np.testing.assert_allclose(pose[:3,3],eye,rtol=0,atol=.001)
        np.testing.assert_allclose(pose[:3,:3],orientation,rtol=0,atol=2e-6)
        assert q['label']+'-'+q['frame']+'-'+q['view']==name
        if name in PROTECTED:
            assert q['sha256']==PROTECTED[name]
        assert q['mesh']==sources.setdefault(q['label'],q['mesh'])
        pose={k:q[k] for k in ('rig','rect','factor','samples','matrix','angle','width','height')}
        assert pose==gates.setdefault((q['frame'],q['view']),pose)
        assert q['angle']=={'left':-8,'right':8}.get(q['view'],0)
        file=HERE/q['file']
        assert file.parent==GALLERY and name==file.stem
        assert file.stat().st_size==q['bytes']
        assert sha256(file.read_bytes()).hexdigest()==q['sha256']
        im=measure.image_data(file)
        assert im.size==(q['width'],q['height']) and q['beamError']<.1
        assert q['lumaMAE']<2 and q['lumaP99']<10
        assert q['defaults']['star-glass']['readingDeg']==34.6 and q['samples']>=28
        assert q['defaults']['star-glass']['scale']=='ink'
        levels=measure.spots(im,q)
        assert set(levels)=={'ice','amber'}
        for key,row in levels.items():
            assert abs(row['contrast']-q['stats']['native'][key]['contrast'])<8
        if q['view'] in ('desk','pair','room'):
            assert min(row['contrast'] for row in levels.values())>90
        if q['view'] in ('desk','pair','left','centre','right'):
            pulse=returns.compare(im,q)
            for k,v in pulse.items():
                assert abs(v['effect']-q['returnProbe'][k]['effect'])<3.0
        if q['view'] in ('left','right'):
            for key,line in returns.shift(im,q).items():
                assert abs(line['difference']-q['movingLight'][key]['difference'])<3.0
                assert line['samples']==q['movingLight'][key]['samples']
        if q['view']=='pair':
            current=ports.image_check(im,q)
            for key,level in returns.white(im,q).items():
                assert level['samples']==q['white'][key]['samples']
                # Pixel values close to white are sensitive to lossy encoding.
                assert abs(level['at248']-q['white'][key]['at248'])<5.
            if q['label']!='held':
                sample=points.sample(im,q)
                assert sample['excluded']==q['figures']['excluded']
                assert abs(sample['difference'][1]-q['figures']['difference'][1])<5.0
                measured=np.array(points.divisions(im,q))
                original=np.array(q['largeMarkers'])
                assert np.median(np.abs(measured-original))<4.
            for original,recovered in zip(q['portCheck'],current):
                assert original['point']==recovered['point']
                assert abs(original['deficit']-recovered['deficit'])<4.5
        if q['view']=='desk':
            assert q['glare'].keys()>={'40','70'}
            assert q['stats']['oldLines']['count']==480
            ratio=measure.thread(im,q)['difference']
            assert abs(ratio-q['stats']['thread']['difference'])<8
        if q['view']=='room' and q['label']=='almanac':
            assert q['record']==almanac.locations(q)
            assert all(len(trail)==7 for trail in q['record'])
            for trail in q['record']:
                for dot in trail:
                    assert abs(dot['radius']/dot['printRadius']-almanac.RAD)<.00025
        if q['view'] in ('room','desk'):
            reduced=measure.spots(im,q,390)
            for k,v in reduced.items():
                assert abs(v['contrast']-q['stats']['390'][k]['contrast'])<6
    if 'lapped' in sources:
        assert sources['lapped']==sources['orbit'], 'Only the corner normals should differ.'
    assert set(data['tracking'])=={k[:-5] for k in data['frames'] if k.endswith('-left')}
    for series,movements in data['tracking'].items():
        for view in ('left','centre','right'):
            assert series+'-'+view in data['frames']
        required={'ice','amber'}
        if data['frames'][series+'-centre']['label']!='held':
            required.update(('high','marker'))
        gates=[data['frames'][series+'-'+v] for v in depth.VIEWS]
        if data['frames'][series+'-centre']['label'] in ('spark','flute','eclipse','chart','almanac'):
            required.add('lifted')
        if data['frames'][series+'-centre']['label'] in ('eclipse','chart','almanac'):
            required.add('crossing')
        assert required==movements.keys()
        for target in required:
            row=movements[target]
            fitted=depth.estimate(row,gates)
            assert all(abs(row[k]-v)<.001 for k,v in fitted.items())
            assert abs(fitted['fittedMm']-row['wallMm'])<3.2,(series,target,row)
            assert fitted['skewMm']<2.,(series,target,row)
            assert abs(row['observed']-row['predicted'])<3.,(series,target,row)
            assert np.sign(row['observed'])==(1 if target in ('high','lifted','crossing') else -1)
            assert abs(row['wallMm']-rays.predicted(target)['airMm'])<.001
        for direction in ('left','right'):
            plate=data['frames'][series+'-'+direction]
            image=measure.image_data(HERE/plate['file'])
            for target in required:
                value=measure.centroid(image,plate,target)
                assert value
                loc=movements[target][direction]['px']
                assert np.linalg.norm(np.array(loc)-value['px'])<.65,(series,direction,target)
    print(len(data['frames']),'verified native views,',len(data['tracking']),'parallax checks')


def planned():
    series=[
        ('held','0615-off','desk room pair'),
        ('vault','0615-off','desk'),
        ('rete','0615-off','desk'),
        ('orbit','0615-off','desk room pair'),
        ('held','0000-on','desk room pair'),
        ('flute','0615-off','desk pair room'),
        ('spark','0615-off','desk pair'),
        ('eclipse','0615-off','desk room pair'),
        ('chart','0615-off','desk pair room'),
        ('almanac','0615-off','desk room pair left right centre'),
        ('almanac','0000-on','desk room pair'),
        ('lapped','0615-off','pair'),
    ]
    return [(variant,frame,view,28) for variant,frame,views in series for view in views.split()]


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plates',action='store_true',help='Replace this isolated gallery with the named scratch frames.')
    args=parser.parse_args()
    if args.plates:
        package(planned())
    verify()
