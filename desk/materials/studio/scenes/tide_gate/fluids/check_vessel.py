"""Receipt and plate verification without starting Blender or touching the archive."""
from hashlib import sha256
import json
from pathlib import Path
from check_evidence import check as earlier

HERE=Path(__file__).resolve().parent


def read(name):
    def bad(s):
        raise ValueError(s)
    return json.loads((HERE/name).read_text(encoding="utf-8"),parse_constant=bad)


def check():
    earlier()
    report=read('vessel-report.json')
    assert set(report)==set(read('report.json'))
    assert report['id']=='fluids' and report['ready'] and report['status']=='verified'
    data=read('vessel.json')
    ref=read('host-measurements.json')
    for key in ('hostSources','device','seed','samples','size','omitted','version'):
        assert data[key]==ref[key]
    assert data['revision']==ref['host']=='hatch-3/code'
    assert data['samples']==24 and data['seed']==1827 and data['size']==[480,608]
    for rev,samples,dawn in [('model-4',36,22.5),('model-13',40,21)]:
        for mood in ('day','night','dawn'):
            r=data['harbour'][rev+'-'+mood]
            assert r['source']['fluids/candidate.py']==ref['source']['candidate.py']
            assert r['size']==[1024,576] and r['samples']==samples
            assert r['seed']==1827 and r['device']==ref['device']
            assert (r['peakPilotRGB']==0)==(mood=='day')
            assert mood!='dawn' or r['azimuth']==dawn
            for k in ('Oil','Aqua'):
                assert (r[k]['wetPilotY']==0)==(mood=='day')
    for name,value in data['sources'].items():
        assert sha256((HERE/name).read_bytes()).hexdigest()==value,name
    assert set(data['fixed'])=={'Oil','Oil arc','Aqua','Aqua arc'}
    plates=set()
    for name,row in {**data['frames'],**data['spots'],**data['nativeFrames']}.items():
        assert all(key in data['sources'] for key in row['files'])
        p=row['plate']
        path=(HERE/p['file']).resolve()
        assert path.is_relative_to(HERE)
        assert sha256(path.read_bytes()).hexdigest()==p['sha256'],name
        assert p['file'] not in plates
        plates.add(p['file'])
        for key in ('png','raw'):
            assert len(row[key])==64 and int(row[key],16)
        arc=ref['frames'][row['arc']]
        if name in data['frames']:
            assert row['power']==arc['model']['readback'],name
            assert row['lamps']==arc['model']['emitters'],name
            assert (row['power']==0)==name.startswith('day-')
            if name==row['arc']:
                assert row['raw']==arc['raw'] and row['png']==arc['png']
            for key in ('detail','gate1600','gate1024'):
                assert 0<=row['meter'][key]['passed']<=6
            if 'phase' in row:
                for width,g in zip((1024,1600),row['phase'],strict=True):
                    assert g['width']==width
                    assert g['grid'][0][0]==row['meter']['gate'+str(width)]['passed']
                    assert len(g['grid'])==5 and all(len(r)==5 for r in g['grid'])
                    scores=sum(g['grid'],[])
                    assert all(0<=n<=6 for n in scores)
                    assert sum(scores)==g['total']==sum(g['each'].values())
                    assert g['complete']==scores.count(6)
        elif name in data['spots']:
            assert row['gate']==[40960,23040] and row['size']==[304,224] and row['samples']==64
            assert row['model']['fixedMeshes']==data['fixed']
            assert row['model']['readback']==arc['model']['readback']
            assert row['model']['emitters']==arc['model']['emitters']
        else:
            assert (row['gate'],row['size'],row['samples']) in (
                ([1600,900],[192,224],24),([1024,576],[144,160],36))
            assert row['model']['fixedMeshes']==data['fixed']
            assert row['model']['readback']==arc['model']['readback']
            assert row['model']['emitters']==arc['model']['emitters']
            for kind in ('ticks','inward'):
                r=row[kind]
                assert len(r['ticks'])==6
                assert r['passed']==sum(t['distinct'] for t in r['ticks'].values())
    assert {p.relative_to(HERE).as_posix() for p in (HERE/'vessel-plates').glob('*.webp')}=={
        s for s in plates if s.startswith('vessel-plates/')}
    assert len(set(p['label'] for p in report['plates']))==len(report['plates'])>=2
    assert all(p['file'] in plates for p in report['plates'])
    assert all(p['url'].startswith('https://') for p in report['sources'])
    # Keep the counterexample. A small edge error alone does not ensure the
    # oil returns enough colour, and a brighter blue patch can conceal the level.
    h=data['horizon']
    assert h['threshold']==-.006
    for label in ('Oil','Aqua'):
        assert max(h[label]['repairedDirectionZ'])<-.08
        assert h[label]['initial']['medianAbsError_px']<3
    assert h['Oil']['initial']['medianBlueDrop']>=50
    assert abs(h['Oil']['repaired']['medianBlueDrop'])<=2
    bad=data['frames']['day-right-polished']['meter']
    repaired=data['frames']['day-right-barrel']['meter']
    assert not bad['Oil']['distinct'] and bad['Oil']['colourFraction']==0
    assert repaired['Oil']['distinct'] and repaired['Oil']['colourFraction']==0
    for view in ('front','left'):
        heel=data['heel'][view]
        assert .20<heel['combined']['fraction']<.22 and heel['deltaAt16x']<.0004
        wing=data['wing'][view]
        assert wing['deltaAt16x']<.002
        row=data['rimTest'][f'night-{view}-polished']
        assert abs(row['seal']['area_px']-heel['combined']['area_px'])<1e-5
        assert abs(row['wing']['area_px']-wing['combined_px'])<1e-5
        physical=data['wingMesh'][view]
        assert abs(row['formed']['area_px']-physical['denseCommon_px'])<1e-5
        assert physical['denseCommon_px']==physical['compactCommon_px']
        floor=data['groove'][view]
        assert abs(floor['sealArea_px']-heel['combined']['area_px'])<1e-5
        assert all(g['afterPitch_px']<2.7 for g in floor['sweep'])
        assert .74<floor['sweep'][2]['occludedShare']<.79
        louvres=data['louvre'][view]
        assert 0<louvres['shielded_px']<louvres['open_px']
        assert louvres['difference_px']<.02
        assert louvres['fine']['right']['aspect']<louvres['circle']['right']['aspect']
        fit=data['rimTest'][f'night-{view}-cove']
        assert abs(fit['wing']['dL']-fit['formed']['dL'])<.4
        assert fit['formed']['dL']>7 and abs(fit['surround']['dL'])<1.3
        for g in fit['support']:
            assert len(g['counts'])==25 and g['counts'][0]==g['original']['up']
        inlay=data['scaleTest'][f'night-{view}']
        assert inlay['base']==f'night-{view}-cove'
        assert inlay['coarse']['inlay']['fixed']['passed']==6
        assert data['frames'][f'night-{view}-stamp']['phase'][0]['total']==150
    faces=data['louvre']['background']
    assert len(faces)==14 and max(r['open']['peakRow'] for r in faces)>.5
    assert max(r['shielded']['peakRow'] for r in faces)==0
    for label in ('Oil','Aqua'):
        full,compact=(data['press'][label][k] for k in ('dense','compact'))
        assert full['positions']==compact['positions']==120000
        assert full['faces']==15712 and compact['faces']==5780
        assert compact['weightError']['peak']<.014<full['weightError']['peak']
    choice=data['recommended']
    assert data['geometry'][choice]['crownFaces']=={'Oil':5780,'Aqua':5780}
    for key in ('wings','divisions','heel'):
        assert data['geometry'][choice][key]==data['geometry']['stamp'][key]
    scores=[0,0,0]
    for mood in ('night','dawn','day'):
        for view in ('front','left','right'):
            row=data['frames'][f'{mood}-{view}-{choice}']
            m=row['meter']
            for k in ('Oil','Aqua'):
                assert m[k]['distinct'],(mood,view,k)
                assert abs(m[k]['strongestEdge_mm'])<=5
            for i,key in enumerate(('detail','gate1600','gate1024')):
                scores[i]+=m[key]['passed']
    for view in ('front','left'):
        shot='night-'+view
        arc=data['frames'][shot+'-arc']['meter']
        slots=data['frames'][shot+'-light']['meter']
        m=data['frames'][shot+'-'+choice]['meter']
        for k in ('Oil','Aqua'):
            assert m[k]['sustained']<slots[k]['sustained']
            assert m[k]['heelPeakOverBody']>arc[k]['heelPeakOverBody']
            assert m[k]['colourFraction']>.94
        ray=data['projected'][view]
        assert ray['projectionError_px']<.001 and ray['deltaTIRat16x']<.001
        assert .53<ray['tirFraction']<.54
        assert data['foldEstimate'][view]['returnClear']['totalReflection']==1.
    print('Verified',len(plates),'referenced plates and',len(data['sources']),'source hashes.')
    print('All nine chosen views identify both fluid levels.',choice,'tick totals',scores)
    for kind in ('arc',choice):
        chosen=[v for k,v in data['frames'].items() if k.endswith('-'+kind)]
        assert len(chosen)==9
        print(kind,'all tick positions at 1024 and 1600',
              [sum(row['phase'][i]['total'] for row in chosen) for i in (0,1)])
        for width in (1024,1600):
            small=[data['nativeFrames'][f'native-{width}-night-{v}-{kind}'] for v in ('front','left')]
            print(kind,width,'native pairs, fixed and inward ticks',
                  [(r['ticks']['passed'],r['inward']['passed']) for r in small])


if __name__=='__main__':
    check()
