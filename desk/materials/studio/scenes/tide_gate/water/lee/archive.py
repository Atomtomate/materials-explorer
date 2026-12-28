"""Assemble the portable evidence from the immutable photos and their meters."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from optical import ROOT,HERE,digest,read
from readout import TAGS

FROZEN=Path('D:/Constellate-render-cache/TideGate/joint/model-13')
INDEX='fd9bde49f1a113d431edff01eac814c3d05544c0430be729c8e039a43e07d698'
INPUTS=('../shelter/paths.py','../shelter/measure.py','../shelter/support.py',
        '../shelter/screen.py','../lantern/highlights.py','../lantern/meter.py','../lantern/survey.py')
LOGS={'day-pair':'','day-lee':'','routes':'passes/','independent':'second/'}
REFERENCE=('day-test.json','day.json','dawn.json','code/cycles_device.py')
DATA=('boundary.json','boundary.npz','wind.json','corridor.json','phases.json','meter.json',
      'routes.json','second.json','continuity.json','cards.json','second/cards.json','second/restore.json')
PAPERS=('README.md','REPLAY.md','CRITERIA.md','METHOD.md','compare.html','report.json','blind.json')


def select(r,fields):
    return {f:r[f] for f in fields.split()}


def index(sources):
    lines=''.join(f'{k}={v}\n' for k,v in sorted(sources.items()))
    return hashlib.sha256(lines.encode('utf-8')).hexdigest()


def files():
    local=sorted([p.name for p in HERE.iterdir() if p.suffix in ('.py','.png','.webp')])
    return {k:digest(HERE/k) for k in sorted([*local,*INPUTS,*PAPERS])}


def reference(src):
    model=src/'model-13'
    host=read(src/'day-quiet.json')
    source=host['source']
    assert len(source)==95 and index(source)==INDEX
    for place in (model,FROZEN):
        folder=place/'code'/'scenes'/'tide_gate'
        assert all(digest(folder/k)==v for k,v in source.items())
    items=list(REFERENCE)
    reference={}
    for name in ('day','dawn'):
        frame=read(model/(name+'.json'))
        assert frame['source']==source
        files_here=[key for key in frame['files'] if (model/key).is_file()]
        assert sorted(files_here)==sorted(name+suffix for suffix in
               ('.png','.exr','-print.exr','-Buoys.exr','-Natural.exr'))
        assert all(digest(model/k)==frame['files'][k] for k in files_here)
        items.extend(files_here)
        reference[name]=select(frame,'natural samples seed lights size')
        reference[name]['inspection']=select(frame['parts']['inspection'],'lit budget')
    checks={k:digest(model/k) for k in items}
    assert all(digest(FROZEN/k)==v for k,v in checks.items())
    frozen=select(host,'view camera seed samples volumeBounces exposure clampIndirect fullSize clip '
                'device version settings fit fittings craft lights natural mesh held originalGraph')
    frozen.update(sourceIndex=INDEX,sources=source,files=checks,reference=reference)
    frozen['water']=select(host['parts']['water'],'mode ior moving seconds treads_m stairs back smalt')
    return frozen


def rendered(src):
    runs={}
    for log,folder in LOGS.items():
        raw=(src/(log+'.log')).read_bytes()
        body=raw.decode('utf-16' if raw.startswith(b'\xff\xfe') else 'utf-8-sig')
        holds=re.findall(r'CYCLES_SLOT Acquired after ([\d.]+) s',body)
        shots=re.findall(r'Printed (day-\w+) ([\d.]+)',body)
        assert len(holds)==len(shots)==2
        for (tag,elapsed),wait in zip(shots,holds):
            name=folder+tag
            rec=read(src/(name+'.json'))
            assert rec['timeWithQueue_s']==float(elapsed)
            for x,v in rec['files'].items():
                assert digest(src/folder/x)==v
            for x,v in rec['inputs'].items():
                assert digest(HERE/x)==v
            r=select(rec,'clip graph timeWithQueue_s inputs files')
            r['manifest']=digest(src/(name+'.json'))
            r['queue_s']=float(wait)
            r['elapsedExcludingQueue_s']=round(float(elapsed)-float(wait),3)
            if folder=='':
                r['restore']=digest(src/(name+'-check.json'))
            runs[name]=r
    assert len(runs)==8
    return runs


def field(record):
    r={}
    for mode in ('display','raw','print'):
        a=record[mode]
        r[mode]={'fixed':a['fixed']}
        for key in ('broad','aligned'):
            if key in a:
                r[mode][key]=a[key]['gaps']
    if 'regions' in record:
        r['regions']={}
        for name,value in record['regions'].items():
            region=select(value,'n position normals ceiling')
            for channel in ('display','raw','Buoys'):
                region[channel]=select(value[channel],'delta mae p95Abs')
            r['regions'][name]=region
        r['change']=record['change']
    else:
        r.update(select(record,'maxPositionShift maxInWater'))
    return r


def assemble(src=ROOT):
    states=read(src/'meter.json')
    phase=read(src/'phases.json')
    shifted=read(src/'second.json')
    wave=phase['whole']
    whole=select(wave,'samples selected phase_s labels truthCounts')
    whole['modes']={mode:select(q,'rms affected belowHalf stats') for mode,q in wave['modes'].items()}
    backup={k:digest(src/k) for k in DATA}
    for folder,modes in (('',TAGS),('second/',('quiet','pocket'))):
        for mode in modes:
            for ext in ('.json','.npz'):
                ref=folder+'rays-'+mode+ext
                backup[ref]=digest(src/ref)
    for log in LOGS:
        backup[log+'.log']=digest(src/(log+'.log'))
    return dict(schema=1,brief='Model 13, short-wave shelter at the arc causeway. Daylight only.',
        root=src.as_posix(),host=reference(src),runs=rendered(src),registration=select(
            states,'ref staticStarts sharedStarts'),heldPhase={k:field(q) for k,q in states['shots'].items()},
        secondPhase=select(shifted,'clip phase'),shifted={k:field(q) for k,q in shifted['shots'].items()},
        overlap=read(src/'continuity.json'),light=read(src/'routes.json'),
        geometry={'central':phase['central'],'whole':whole},
        rays={k:read(src/('rays-'+k+'.json')) for k in TAGS},wind=read(src/'wind.json'),
        corridor=read(src/'corridor.json'),
        laterRays={k:read(src/'second'/('rays-'+k+'.json')) for k in ('quiet','pocket')},
        blind=dict(first=read(src/'cards.json'),second=read(src/'second/cards.json')),
        cache=backup,local=files())


def serial(data):
    # One top-level section per line keeps the portable arrays compact.
    return '{\n'+',\n'.join('  '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False,
             allow_nan=False,separators=(',',':')) for k,v in data.items())+'\n}\n'


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=ROOT,type=Path)
    p.add_argument('--out',type=Path,default=HERE/'evidence.json')
    a=p.parse_args()
    evidence=assemble(a.root)
    a.out.write_text(serial(evidence),encoding='utf-8',newline='\n')
    assert read(a.out)==evidence
    print(a.out,a.out.stat().st_size,'bytes',digest(a.out))
