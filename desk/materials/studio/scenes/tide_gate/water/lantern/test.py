"""Verify the archive from Studio with Python -B. Add --raw for the full cache."""
import argparse
import contextlib
import io
import json
from html.parser import HTMLParser
from pathlib import Path
import numpy as np
from survey import HERE,SCRATCH,read,dump,digest
from meter import levels,Image
from sight import WAVES


def equivalent(a,b,loc='data'):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),(loc,set(a.keys())^set(b.keys()))
        for k,v in a.items():
            equivalent(v,b[k],loc+'.'+str(k))
    elif isinstance(a,(list,tuple)):
        assert len(a)==len(b),loc
        for i,v in enumerate(a):
            equivalent(v,b[i],loc+'['+str(i)+']')
    elif isinstance(a,(int,float)):
        assert np.isclose(a,b,atol=2.e-8,rtol=2.e-7),(loc,a,b)
    else:
        assert a==b,(loc,a,b)


def plain(t):
    return json.loads(json.dumps(t,allow_nan=False,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else v.item()))


def check_viewer(project,q):
    class Parse(HTMLParser):
        def __init__(self):
            super().__init__()
            self.radios={}
            self.used=set()
            self.shots={}
        def handle_starttag(self,tag,attrs):
            a=dict(attrs)
            assert tag not in ('script','iframe','video','audio')
            if tag=='input':
                assert a['type']=='radio' and a['id'] not in self.radios
                self.radios[a['id']]=(a['name'],'checked' in a)
            if tag=='label':
                self.used.add(a['for'])
            if tag=='a':
                assert (project/a['href']).is_file()
            if tag=='img':
                assert a['src'] in q['plates']
                assert a['alt'] and a['height'] and a['width']
                with Image.open(project/a['src']) as im:
                    assert im.size==(int(a['width']),int(a['height']))
                if 'class' in a:
                    self.shots[a['class']]=a['src']
    assert digest(project/'compare.html')==q['viewer']
    v=Parse()
    text=(project/'compare.html').read_text(encoding='utf-8')
    v.feed(text)
    assert set(v.radios)==v.used==set(v.shots) and len(v.shots)==7
    for k in v.radios:
        assert '#'+k+':checked ~ figure .'+k in text
    for mood in ('night','dawn'):
        assert sum(r[0]==mood and r[1] for r in v.radios.values())==1


def audit(project):
    rec=read(project/'report.json')
    q=read(project/'evidence.json')
    check_viewer(project,q)
    assert set(rec)==set('id ready status title control field held result limits next plates sources'.split())
    assert rec['id']=='water-lantern' and rec['ready'] and rec['status']=='verified'
    assert len({p['label'] for p in rec['plates']})==len(rec['plates'])==7
    assert {p['file'] for p in rec['plates']}==set(q['plates'])-{'inspection.webp','broad-inspection.webp'}
    assert len(q['plates'])==9 and len(set(q['plates'].values()))==9
    for p in rec['plates']:
        assert p['file'] in q['plates']
        with Image.open(project/p['file']) as im:
            assert im.size==(520,176)
    assert all(r['url'].startswith('https://') and r['use'] for r in rec['sources'])
    for family in ('plates','plots','inputs'):
        for name,value in q[family].items():
            assert digest(project/name)==value,name
    assert q['plates']['night-dark.webp']!=q['plates']['night-lit.webp']
    assert q['plates']['dawn-dark.webp']!=q['plates']['dawn-lit.webp']
    host=q['host']
    assert host['fullSize']==[1024,576] and host['clip']==[504,400,1024,576]
    assert host['camera']==[[0,-3.4,1.64],[0,15,1.8608],32]
    assert host['source']['expose.py']=='4bbb411d811c19a48ff5abcce40dcf6c2d99e81606915fe9f07cc2a103d2d334'
    assert len(host['source'])==76 and host['restored'][0]==host['objects']==298
    assert {g['tag'] for g in host['groupCheck']}=={'night','dawn'}
    assert all(g['relativeError']<1.e-6 and g['receipt']==host['originals'][g['tag']+'.json']
               for g in host['groupCheck'])
    assert host['restored'][3]==host['materials']==247
    assert host['device']['backend']=='CUDA' and 'GTX 980 Ti' in host['device']['device']
    assert host['focusing']['spectrum']=='quiet' and host['sub']==4
    assert host['water']['smalt'] and host['water']['seconds']==0
    assert host['water']['staff']==[4.2,4.614] and host['water']['treads_m']==[.14,.35,.61,.93]
    assert host['water']['ior']==1.333 and host['water']['g']==.52
    assert host['water']['absorption_m_inv']==[.76,.145,.081]
    assert host['water']['scattering_m_inv']==[.025,.064,.1]
    build=q['build']
    assert build['waveMargin_m']>.00799 and build['staffPlanGap_m']>3.
    assert build['contacts']=={'Water · Stair core':4,'Water · Limestone':4}
    assert max(map(abs,build['cheekGap'].values()))<2.e-6
    assert build['minVertexSeparation']['Water · Sounding 11.6 m']>.17
    assert np.isclose(build['apertureArea'],.047*.012,atol=1.e-7)
    assert len(build['fingerprints'])==2
    day=q['day']
    assert len(day['switches'])==12 and not any(day['lights'].values())
    assert not day['lamp']['lit'] and day['lamp']['strength']==0 and day['lamp']['budget']==0
    assert day['inspection']['lamp']==day['lamp'] and day['inspection']['size']==[384,224]
    assert day['paths']['rays']==36*32*24
    assert day['paths']['clear']+sum(day['paths']['firstHit'].values())==day['paths']['rays']
    exposed=day['exposed']
    assert exposed['planOffsets']==[.46,.52,.63] and exposed['raysPerTarget']==36
    valid=np.array(exposed['accepted'])
    assert min(valid)>20 and exposed['retainedRays']==valid.sum()*36
    assert np.all(valid+exposed['nearJointOrBevel']+exposed['obscuredEndpoint']==96)
    for design in ('broad','grille'):
        info=exposed[design]
        assert np.all(np.sum(list(info['byRole'].values()),0)==valid*36)
        assert np.allclose(info['byRole']['clear']/(valid*36),info['clearShare'])
    assert np.all(np.array(exposed['grille']['clearShare'])<=exposed['broad']['clearShare'])
    with Image.open(project/'inspection.webp') as im:
        assert list(im.size)==day['inspection']['size']
    for mood,active,mode,strength in day['switches']:
        assert (strength>0.)==(active and mode=='field' and mood in ('dawn','night'))
    beam=q['study']
    assert len(beam['sites'])*beam['perSite']==1440 and beam['westTrials']==405
    assert beam['challenge']['otherTrials']==324
    assert beam['challenge']['atEqualBudget']['staff']['clear'][2:4]==[0,0]
    assert beam['selected']['origin']==[.49,4.86,-.1]
    assert beam['selected']['beam']==[79,-34,41,1.3,-26] and beam['selected']['budget']==68
    assert beam['challenge']['poseProfiles']==beam['challenge']['poseWithinScreen']==21
    wide=q['broad']
    assert wide['build']['faces']==1843 and build['faces']>wide['build']['faces']
    assert wide['build']['bounds']==build['bounds']
    assert wide['day']['paths']['meshClearByRole'][0]==0.
    assert wide['day']['switches']==day['switches']
    for data in (wide['day'],day):
        diag=data['inspection']
        assert diag['totalChannels']==258048 and diag['activeChannels']==diag['maximum']==0.
        assert diag['meanAbsScene']>0.
    assert wide['sight']==beam['sight']
    grille=beam['grille']
    assert grille['tests']==343 and grille['slot']['count']==56
    assert max(np.abs(np.array(grille['robustness'][0]['withSlot'])-grille['robustness'][-1]['withSlot']))<.007
    assert .39<grille['flux'][-1]['ofBroad'][2]<.40 and grille['flux'][-1]['upward'][2]<.006
    assert np.isclose(grille['flux'][-1]['integral'][0],beam['distribution']['integral'],atol=.00005)
    initial=np.asarray(grille['initial'][0])
    assert np.allclose(initial,wide['day']['paths']['notStoppedByHousing'],atol=.0005)
    assert np.allclose(initial*grille['slot']['selected']['central'],
                       day['paths']['notStoppedByHousing'],atol=.0005)
    response=beam['response']
    for k in ('sameLiftNeutralEstimate','sameLiftBlueEstimate','grilleGroupOnly'):
        assert np.isclose(response['cases'][k]['added'][0],response['matchedMean'])
    assert response['cases']['broadActual']['relative']==wide['pairs']['night']['lit']['rawSeparation']['above05']
    assert response['cases']['grilleActual']['relative']==q['pairs']['night']['lit']['rawSeparation']['above05']
    for k,d in response['grilleLift'].items():
        assert d['increasing'][1:]==[10,10,10],k
    assert response['darkDifference']['meanAbsolute']<.01
    for tag in ('dark','lit'):
        with Image.open(project/('broad-night-'+tag+'.webp')) as im:
            data=np.array(im.convert('RGB')).astype(float)
        check=levels({'display':data})['display']
        equivalent(wide['pairs']['night'][tag]['displayY'],plain(check['Y']))
        equivalent(wide['pairs']['night'][tag]['separation'],plain(check['separators']))
    assert beam['sight']['boundaryIdentity']==beam['registration']['boundary']==host['boundary']['Water · Open tide']
    for key,v in beam['sight']['results'].items():
        assert v['paths']==377712 and v['unprotectedHits']>0
        assert v['hitsFromFront']==v['throughMouth']==0
        assert v['maxNormalTilt_deg']<beam['sight']['minimumTiltForRefraction_deg']
    assert beam['registration']['normalErrorDeg']['p95']<1.
    for mood,pair in q['pairs'].items():
        assert mood in ('night','dawn')
        par=pair['params']
        assert par['seed']==1827 and par['samples']==40 and par['volumeBounces']==5
        assert par['lights']['Buoys'] and par['exposure']==0 and 'Buoys' in par['lightgroups']
        assert pair['lamp']['lit'] and pair['lamp']['lightgroup']=='Buoys' and pair['lamp']['lights']==0
        assert pair['lamp']['origin']==beam['selected']['origin']
        assert pair['lamp']['colour']==grille['control']['projectedColor']
        assert pair['lamp']['shutter']['slot']==grille['slot']['selected']['profile']
        assert pair['lamp']['shutter']['cap']+pair['lamp']['shutter']['blade']==grille['accepted']['profile']
        assert pair['lamp']['axis']==beam['selected']['beam']
        assert abs(pair['lamp']['strength']*pair['lamp']['aperture_m2']-pair['lamp']['budget'])<.001
        assert pair['drift']['Position']<1.e-5 and pair['drift']['Normal']<.0001
        for tag,key in zip(pair['tags'],('dark','lit')):
            with Image.open(project/(tag+'.webp')) as im:
                photo=np.array(im.convert('RGB')).astype(float)
            check=levels({'display':photo})['display']
            card=pair[key]
            equivalent(card['displayY'],plain(check['Y']))
            equivalent(card['displayRGB'],plain(check['rgb']))
            equivalent(card['absolute'],plain(check['absolute']))
            equivalent(card['separation'],plain(check['separators']))
            for name,sha in pair['files'][tag].items():
                assert q['raw'][name]==sha
            for name,sha in pair['inputs'][tag].items():
                assert q['inputs'][name]==sha
            assert np.isclose(q['runtime'][tag]['total_s'],pair['seconds'][tag])
        assert pair['registration']['count']>30000
        assert pair['regions']['flight']['n']>30000
        for row in pair['regions'].values():
            assert row['rawAbs']>=abs(row['rawDelta'])-1.e-9
            assert row['groupAbs']>=abs(row['groupDelta'])-1.e-9
            assert row['residualAbs']>=abs(row['residual'])-1.e-9
        scale=pair['graduations']
        assert [r['labelCM'] for r in scale['rows']]==[0,15,30,45,60]
        assert all(min(r['inkPixels'],r['sleevePixels'])>=3 for r in scale['rows'])
        for state in ('dark','lit'):
            assert all(v>0. for v in scale[state]['enamelSteps'])
            assert all(r[state]['contrast']>0. for r in scale['rows'])
        for key,row in pair['highlights'].items():
            for kind in ('ceiling','allChannels','over200','over240'):
                clip=row[kind]
                assert clip['before']+clip['new']==clip['after']+clip['lost']
        assert pair['highlights']['all']['n']==520*176
        night=mood=='night'
        assert par['natural']['azimuth']==(119 if night else 22.5)
        assert par['natural']['elevation']==(29 if night else 8.2)
        print(mood,'mean flight codes',np.round(pair['regions']['flight']['Y'],2),
            'new full-scale pixels',pair['highlights']['all']['ceiling']['new'])
    low=q['standby']['pair']
    high=q['pairs']['dawn']
    equivalent(low['dark'],high['dark'])
    assert low['files']['dawn-dark']==high['files']['dawn-dark']
    assert low['inputs']==high['inputs']
    assert low['params']==high['params'] and low['lamp']['budget']==8.5
    assert low['lamp']['strength']==high['lamp']['strength']/8
    for key in ('origin','axis','hood','seat','colour','emitter','aperture_m2','lightgroup','shutter'):
        assert low['lamp'][key]==high['lamp'][key]
    with Image.open(project/'dawn-low.webp') as im:
        check=levels({'display':np.array(im.convert('RGB')).astype(float)})['display']
    equivalent(low['lit']['displayY'],plain(check['Y']))
    equivalent(low['lit']['separation'],plain(check['separators']))
    night=q['pairs']['night']
    assert 40<night['dark']['displayY'][3][0]<41 and 72<night['lit']['displayY'][3][0]<73
    assert 20<night['lit']['displayY'][3][2]<21
    assert night['highlights']['all']['ceiling']==dict(before=0,after=0,new=0,lost=0)
    assert [night[k]['separation']['above05'] for k in ('dark','lit')]==[8,9]
    assert [night[k]['rawSeparation']['above05'] for k in ('dark','lit')]==[7,7]
    assert high['highlights']['all']['ceiling']==dict(before=2572,after=2585,new=16,lost=3)
    assert low['highlights']['all']['ceiling']==dict(before=2572,after=2573,new=2,lost=1)
    assert 10<low['highlights']['all']['peaks'][1]['delta']<12
    assert 58<high['highlights']['all']['peaks'][1]['delta']<60
    for pair in (high,low):
        assert pair['highlights']['beyondEnvelope']['ceiling']['after']==0
        assert pair['highlights']['all']['bounds']==[[853,400,909,537]]*2
        assert all(r['lit']['contrast']>0 for r in pair['graduations']['rows'])
    assert low['drift']['Position']<1.e-5 and low['drift']['Normal']<.0001
    assert low['lamp']['lightgroup']=='Buoys' and low['lamp']['lights']==0
    print('Dawn at one eighth. Peak increase over 12 × 8 pixels',
          round(low['highlights']['all']['peaks'][1]['delta'],2),'codes.')
    print('Archive verified.',len(q['plates']),'plates,',len(q['inputs']),'analysis and model inputs.')
    return q


def raw(q,src,waves):
    from archive import build
    from sight import evaluate
    from survey import assert_frozen
    for label,info,place in (('broad',q['broad'],src),('grille',q,src/'visor'),('standby',q['standby'],src/'standby')):
        for family in ('raw','records','cache'):
            for name,h in info[family].items():
                assert digest(place/name)==h,(label,name)
    for name,h in q['numerical'].items():
        assert digest(src/name)==h,name
    for rel,h in q['host']['originals'].items():
        assert digest(src/'model-10'/rel)==h
    for mood in ('dawn','night'):
        assert_frozen(src,mood)
    with contextlib.redirect_stdout(io.StringIO()):
        saved=plain(build(src,waves=waves))
        check=plain(evaluate(src,waves))
    equivalent(q['study']['sight'],check)
    for k,v in saved.items():
        equivalent(q[k],v,k)
    print('Raw checks passed.',len(q['raw'])+len(q['broad']['raw'])+len(q['standby']['raw']),
          'measured files, both original fields and the frozen model-10 sources.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=SCRATCH,type=Path)
    p.add_argument('--waves',default=WAVES,type=Path)
    p.add_argument('--archive',default=HERE,type=Path)
    p.add_argument('--raw',action='store_true')
    args=p.parse_args()
    evidence=audit(args.archive)
    if args.raw:
        raw(evidence,args.root,args.waves)
