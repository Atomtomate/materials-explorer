"""Collect paired measurements and lossless display evidence. Never touches the host."""
import argparse
from pathlib import Path
import re
import numpy as np
from survey import HERE,SCRATCH,read,dump,digest
from meter import load,original,views,summary,save_plate,exr,Image
from highlights import compare,rgb16
from registration import evaluate
from sight import same_mesh,WAVES
from graduations import check as labels


def timings(src):
    times={}
    for path in sorted(src.glob('*.log')):
        b=path.read_bytes()
        raw=b.decode('utf-16' if b[:2] in (b'\xff\xfe',b'\xfe\xff') else 'utf8',errors='replace')
        if not 'CYCLES_DEVICE' in raw:
            continue
        wait=0.
        for line in raw.splitlines():
            acquired=re.search(r'CYCLES_SLOT Acquired after ([\d.]+) s',line)
            if acquired:
                wait=float(acquired[1])
            printed=re.search(r'Printed ([\w-]+) ([\d.]+)',line)
            if printed:
                name=printed[1]
                total=float(printed[2])
                assert total>=wait
                times[name]=dict(log=path.name,queue_s=wait,active_s=round(total-wait,3),total_s=total)
                wait=0.
    return times


def card(data):
    q=data['display']
    return dict(displayY=q['Y'],displayRGB=q['rgb'],absolute=q['absolute'],
            separation=q['separators'],rawY=data['raw']['Y'],rawSeparation=data['raw']['separators'],
            printY=data['print']['Y'],buoysY=data['Buoys']['Y'])


def region(r):
    a,b,c=r['display'],r['raw'],r['Buoys']
    return dict(n=r['n'],rgb=[a['a'],a['b']],Y=a['meanY'],medianY=a['medianY'],displayDelta=a['dY'],
          rawY=b['meanY'],rawDelta=b['dY'],groupY=c['meanY'],groupDelta=c['dY'],
          displayAbs=a['absY'],rawAbs=b['absY'],groupAbs=c['absY'],
          residual=r['otherGroupsDelta'],residualAbs=r['otherGroupsAbs'],displayHighByte=r['clipping']['at255'])


def compact(q):
    result={k:q[k] for k in ('droppedPixels','count')}
    for k in ('original','dark','lit'):
        a=q[k]
        sections={name:v for name,v in a['sections'].items() if name not in ('area','medianY')}
        result[k]=dict(sections=sections,displayMedian=a['display']['medianY'],
            displayMean=a['display']['meanY'],rawMean=a['raw']['meanY'],groupMean=a['Buoys']['meanY'],
            flightRGB=a['flightRGB'],flightMedianY=a['flightMedianY'])
    return result


def detail(src,mood,tag,control,save=False,out=HERE,variant=None):
    score=summary(src,mood,control,tag,save,out,variant)
    light=compare(src,mood,control,tag,variant)
    sections=evaluate(src,mood,control,tag,variant)
    paired={k:score[k] for k in ('name','tags','drift','files','inputs','seconds','lamp')}
    keys=('samples','seed','exposure','volumeBounces','lights','natural','lightgroups','clampIndirect')
    paired['params']={k:score['params'][k] for k in keys}
    paired.update(regions={k:region(r) for k,r in score['regions'].items()},
             mount={k:region(r) for k,r in score['mountOnly'].items()},
             registration=compact(sections),highlights=light['regions'],fieldSwitches=score['fieldSwitches'],
             graduations=labels(src,mood,control,tag,variant=variant),
             **{k:card(score[k]) for k in ('original','dark','lit')})
    return paired


def collect(src,out,save,waves,broad=False):
    shots=read(src/'night-dark.json')
    sight=read(src/'sight.json')
    assert sight['boundaryIdentity']==same_mesh(src,waves)
    metrics=read(src/'registration.json')
    assert metrics['boundary']==sight['boundaryIdentity']
    day=read(src/'day-check.json')
    inspection=read(src/'inspection.json')
    assert day['geometry']==inspection['geometry']==shots['geometry']
    assert day['switches']==shots['switches']
    assert day['held']['boundary']==shots['held']['boundary']
    raw={}
    records={}
    plates={}
    moods=['night'] if broad else ['night','dawn']
    names=[m+'-'+state for m in moods for state in ('dark','lit')]+['inspection']
    for k in names:
        record=read(src/(k+'.json'))
        assert record['source']==shots['source']
        assert record['held']['boundary']==shots['held']['boundary']
        assert record['geometry']==shots['geometry']
        for name,h in record['files'].items():
            assert digest(src/name)==h
            raw[name]=h
        for name,h in record['addedSources'].items():
            assert digest(HERE/name)==h
        records[k+'.json']=digest(src/(k+'.json'))
        if save:
            image=rgb16(src/(k+'.png'))>>8
            name=('broad-' if broad else '')+k
            plates[name+'.webp']=save_plate(image,name,out)
    for k in [m+'-check' for m in moods+['day']]:
        r=read(src/(k+'.json'))
        records[k+'.json']=digest(src/(k+'.json'))
        if k!='day-check':
            assert r['restored'][0]==shots['objects'] and r['restored'][3]==shots['materials']
            assert r['geometry']==shots['geometry']
    controls={}
    for k in moods:
        pair=detail(src,k,k+'-lit',k+'-dark')
        controls[k]=pair
    names=('source','version','device','view','camera','fullSize','clip','size','fit','fittings',
            'craft','objects','materials','vertices','faces')
    host={k:shots[k] for k in names}
    host['originals']={k:digest(src/'model-10'/k) for k in ('night.json','dawn.json','day-test.json')}
    host['water']=shots['parts']['water']
    host['boundary']=shots['held']['boundary']
    host['focusing']={k:shots['parts']['focusing'][k] for k in ('spectrum','harmonics')}
    host['sub']=shots['parts']['focusing']['measure']['sub']
    host['restored']=read(src/'night-check.json')['restored']
    q={k:day[k] for k in ('lamp','switches','lights','natural','samples','seed','paths')}
    if not broad:
        q['exposed']=day['exposed']
    q.update(inspection={k:inspection[k] for k in ('view','camera','size','clip','lamp')})
    group=exr(src/'inspection-Buoys.exr')
    assert group.shape==(224,384,3) and np.count_nonzero(group)==0
    natural=exr(src/'inspection.exr')
    assert np.abs(natural).mean()>0.
    q['inspection'].update(totalChannels=group.size,activeChannels=np.count_nonzero(group),
                          maximum=np.abs(group).max(),meanAbsScene=np.abs(natural).mean())
    runtime=timings(src)
    if save:
        assert set(runtime)>={m+'-'+k for m in moods for k in ('dark','lit')}|{'inspection'}
    cache={k:digest(src/k) for k in ('sight.json','registration.json','registration.npz')}
    record=dict(host=host,build=shots['geometry'],day=q,pairs=controls,registration=metrics,
             sight=sight,runtime=runtime,raw=raw,records=records,cache=cache)
    return record,plates


def build(src=SCRATCH,out=HERE,save=False,waves=WAVES):
    base,first=collect(src,out,save,waves,broad=True)
    record,plates=collect(src/'visor',out,save,waves)
    assert base.pop('host')==record['host']
    assert base['sight']==record['sight']
    assert base['build']['fingerprints']['Water · Inspection · Milk glass']==record['build']['fingerprints']['Water · Inspection · Milk glass']
    record['broad']=base
    plates.update(first)
    alternate=src/'standby'
    low=read(alternate/'dawn-lit.json')
    lowcheck=read(alternate/'dawn-check.json')
    assert lowcheck['restored']==record['host']['restored']
    assert low['geometry']==record['build']
    assert low['lamp']['budget']==8.5 and low['lamp']['lit']
    assert low['held']['boundary']==record['host']['boundary']
    assert low['source']==record['host']['source']
    for k,h in low['addedSources'].items():
        assert digest(HERE/k)==h,k
    pair=detail(src/'visor','dawn','dawn-lit','dawn-dark',variant=alternate)
    record['standby']=dict(raw=low['files'],pair=pair,runtime=timings(alternate),
        records={n:digest(alternate/n) for n in ('dawn-lit.json','dawn-check.json')},cache={})
    if save:
        plates['dawn-low.webp']=save_plate(rgb16(alternate/'dawn-lit.png')>>8,'dawn-low',out)
    survey=read(src/'survey.json')
    probe=read(src/'refine.json')
    check=read(src/'challenge.json')
    locations={it['site']:dict(position=it['origin'],setting=it['central']['budget'],
         centre=it['central']['score'],wide=it['wide']['score'],peak=it['wide']['maxDiffuse'],
         scatter95=it['wide']['p95Scatter'],access=it['central']['attached']) for it in survey['selected']}
    audit={k:check[k] for k in ('otherTrials','atEqualBudget','poseProfiles','poseWithinScreen',
             'peakRange','scatterRange','equalBudget')}
    audit['opposed']={k:v['best'] for k,v in check['opposed'].items()}
    record['numerical']={k:digest(src/k) for k in ('survey.json','refine.json','challenge.json','louvres.json','model-groups.json')}
    groups=read(src/'model-groups.json')
    assert {r['tag'] for r in groups}=={'night','dawn'}
    assert len({r['sourceSet'] for r in groups})==1
    for r in groups:
        assert r['receipt']==record['host']['originals'][r['tag']+'.json']
        assert r['relativeError']<1.e-5 and r['sources']==76
    record['host']['groupCheck']=groups
    study=dict(sites=locations,perSite=survey['trialsPerSite'],westTrials=probe['count'],
       selected=probe['selected'],distribution=probe['distribution'],challenge=audit,
       sight=record.pop('sight'),registration=record.pop('registration'),grille=read(src/'louvres.json'))
    from comparison import verify
    study['response']=verify(src)
    script={path.name:digest(path) for path in sorted(HERE.glob('*.py'))}
    for path in ('paths.py','screen.py','support.py','measure.py'):
        script['../shelter/'+path]=digest(HERE.parent/'shelter'/path)
    record.update(study=study,inputs=script)
    record['viewer']=digest(HERE/'compare.html')
    if save:
        record['plates']=plates
        record['plots']={p.name:digest(p) for p in sorted(out.glob('*.png')) if p.name in ('plan.png','grille.png','reading.png')}
        dump(out/'evidence.json',record)
    return record


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=SCRATCH,type=Path)
    p.add_argument('--waves',default=WAVES,type=Path)
    p.add_argument('--out',default=HERE,type=Path)
    p.add_argument('--save',action='store_true')
    a=p.parse_args()
    evidence=build(a.root,a.out,a.save,a.waves)
    print(evidence['runtime'])
