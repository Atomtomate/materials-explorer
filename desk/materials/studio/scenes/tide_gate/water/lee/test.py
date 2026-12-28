"""Portable and D-cache validation. No Blender imports or renderer calls."""
import argparse
from contextlib import redirect_stdout
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import tempfile

import numpy as np
from PIL import Image

import archive
import continuity
import corridor
import phase_meter
import readout
import route_meter
import sweep
import wind
from optical import ROOT,HERE,Profile,digest,read
from highlights import rgb16

TAGS=readout.TAGS
WET='0badfe830043e5073885576bcfc04b4893fd9d258e69b48c3dc7b6bb0b35b67b'
GRAPH='21e9b8697caaa4995f044d5ac809e728dba8ed90879f87329d36fd4c5123a319'


class Gallery(HTMLParser):
    def __init__(self):
        super().__init__()
        self.buttons={}
        self.labels=[]
        self.pictures={}
        self.links=[]

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='input':
            assert a['type']=='radio' and a['id'] not in self.buttons
            self.buttons[a['id']]='checked' in a
        if tag=='label':
            self.labels.append(a['for'])
        if tag=='img':
            assert a.get('alt','').strip()
            self.pictures[a['src']]=(int(a['width']),int(a['height']))
        if tag=='a':
            self.links.append(a['href'])


def documents():
    report=read(HERE/'report.json')
    assert set(report)==set('id ready status title control field held result limits next plates sources'.split())
    assert report['id']=='water-lee' and report['ready'] and report['status']=='verified'
    assert all(report[k] for k in report)
    assert {q['file'] for q in report['plates']}=={'day-'+k+'.webp' for k in TAGS}
    assert len(report['plates'])==4 and all(q['label'] for q in report['plates'])
    assert len(report['sources'])>=6
    assert all(q['title'] and q['url'].startswith('https://') and q['use'] for q in report['sources'])
    html=(HERE/'compare.html').read_text(encoding='utf-8')
    view=Gallery()
    view.feed(html)
    view.close()
    assert set(view.buttons)=={'d0','d1','d2','d3','s0','s1'}
    assert sorted(view.labels)==sorted(view.buttons)
    assert {k for k,on in view.buttons.items() if on}=={'d1','s1'}
    assert all('#'+id+':checked' in html for id in view.buttons)
    allplates={p.name for p in HERE.glob('*.webp')}
    assert len(allplates)==7 and set(view.pictures)==allplates
    for name,size in view.pictures.items():
        expected=(1024,576) if name=='day-inlet.webp' else (424,156) if name.startswith('later-') else (476,196)
        assert Image.open(HERE/name).size==size==expected
    for name in ('plan.png','gaps.png','phase.png','routes.png'):
        with Image.open(HERE/name) as f:
            assert f.width>1300 and f.height>490
            f.verify()
    targets=list(view.links)
    for paper in HERE.glob('*.md'):
        targets+=re.findall(r'\]\(([^ )]+)',paper.read_text(encoding='utf-8'))
    for t in targets:
        if not t.startswith(('https://','#')):
            assert (HERE/t.split('#')[0]).is_file(),t
    print('Four registered report plates, seven lossless views, four plots, six choices and local links OK')


def inspect(r):
    assert r['local']==archive.files()
    host=r['host']
    assert archive.index(host['sources'])==archive.INDEX==host['sourceIndex']
    assert len(host['sources'])==95
    assert host['mesh']['tide']==WET and host['originalGraph']['sha']==GRAPH
    assert host['originalGraph']['count']==226 and host['originalGraph']['links']==278
    assert host['settings']==dict(linearPrint=True,waterBend=True,sub=4,fluxSeed=609,dawnKey=[21.,8.2])
    assert host['natural']['azimuth']==38 and host['natural']['elevation']==37
    assert host['reference']['dawn']['inspection']==dict(lit=True,budget=68.)
    assert host['reference']['dawn']['natural']['azimuth']==21
    assert host['reference']['dawn']['natural']['elevation']==8.2
    assert not any(host['lights'].values())
    assert host['view']=='inlet' and host['clip']==[548,380,1024,576]
    assert host['fullSize']==[1024,576] and host['volumeBounces']==5
    assert host['seed']==1827 and host['samples']==40 and host['exposure']==0.
    assert host['device']['backend']=='CUDA' and 'GTX 980 Ti' in host['device']['device']
    assert host['water']['mode']=='turned' and host['water']['treads_m']==[.14,.35,.61,.93]
    assert host['water']['ior']==1.333 and host['water']['smalt']
    assert host['held']['film']['surface']=='BSDF_GLASS'
    assert all(energy==0 for group,energy in host['held']['fixtures'].values() if group!='Natural')
    assert len(r['runs'])==8 and sum(len(q['files']) for q in r['runs'].values())==64
    for name,q in r['runs'].items():
        assert q['elapsedExcludingQueue_s']>0.
        assert all(r['local'][k]==v for k,v in q['inputs'].items())
        if name.startswith('passes/'):
            assert q['clip']==[744,432,952,576] and q['graph']==r['runs'][name[7:]]['graph']
        elif name.startswith('second/'):
            assert q['clip']==[600,420,1024,576] and q['graph']['sha']!=r['runs'][name[7:]]['graph']['sha']
        else:
            assert q['clip']==host['clip']
    assert r['registration']['staticStarts']==r['registration']['sharedStarts']==list(range(758,975,18))
    assert r['registration']['ref']['files']['raw']['maximum']<1.e-6
    assert len(r['geometry']['whole']['phase_s'])==12
    assert r['geometry']['whole']['selected']==37741
    assert r['geometry']['central']['num']==2160
    assert abs(r['geometry']['central']['dryHitPower'][-1]-.158514)<1.e-6
    assert r['wind']['floor']==.80 and len(r['wind']['trials'])==7
    c=r['corridor']
    assert .1895<c['tipOmissionFraction']<.1897 and c['largestChange']<1.e-6
    assert [z['n'] for z in c['translated']]==[44520]*3
    assert np.allclose(c['completeCombinedRange'],[.04426448,.05137118],atol=1.e-7)
    a=r['heldPhase']
    assert [a[k]['change']['nodes'] for k in TAGS]==[0,11,229,16]
    assert [a[k]['display']['fixed']['six']['above05'] for k in TAGS]==[5,1,5,5]
    assert [a[k]['display']['fixed']['slide']['above05'] for k in TAGS]==[71,5,88,58]
    assert [a[k]['display']['broad']['counts'][1] for k in TAGS]==[5,3,4,5]
    assert [a[k]['display']['aligned']['counts'][1] for k in TAGS]==[6,3,6,5]
    for k in TAGS:
        case=a[k]
        z=r['rays'][k]
        assert z['totalRays']==819472 and z['normalErrorDeg'][2]<.8 and z['maxPositionShift']==0.
        assert z['hash']==r['cache'][z['cache']]
        assert case['change']['lights']==case['change']['objects']==0
        assert case['regions']['all']['ceiling']['after']==0
        assert case['regions']['all']['Buoys']['mae']==0.
        assert case['regions']['flight']['n']==37649 and case['regions']['flight']['position']==0.
        assert case['regions']['channel']['normals'][-1]<1.e-4
        assert case['regions']['causeway']['normals'][-1]<1.e-4
        assert case['regions']['channel']['display']['mae']<.51
        assert r['overlap']['registered'][k]['broad']['18']['n']==217
        assert r['overlap']['registered'][k]['broad']['13']['minimumPopulation']>=6
    for key,count,robust in [('quiet',3,1),('bound',16,12)]:
        q=r['light'][key]
        e=q['explanation']
        assert e['overturnedByGloss']==e['loss']==count and e['lostTransmission']==0
        assert q['drift']['raw']['peak']<1.e-6
        m=q['parts']
        T,G,V=[np.asarray(m[k]['gaps']) for k in ('Transmission','Glossy','total')]
        assert np.all(T>0) and T.size==70 and ((T>.05)&(V<-.05)).sum()==robust
        assert np.max(np.abs(T+G-V))<3.e-8 and m['residual']['absMean']<2.21e-8
        assert m['Transmission']['relative']['above05']==10
    c=r['secondPhase']['phase']
    assert np.argmin(np.abs(c['correlation']))==c['step']==11 and abs(c['seconds']-1.507)<1.e-9
    pair=('quiet','pocket')
    assert [r['shifted'][k]['display']['broad']['counts'][1] for k in pair]==[5,3]
    assert [r['shifted'][k]['display']['aligned']['counts'][1] for k in pair]==[5,5]
    assert [r['shifted'][k]['display']['fixed']['six']['above05'] for k in pair]==[6,6]
    for role,original,second in [('broad',[73,89],[75,62]),('aligned',[98,95],[91,88])]:
        for label,counts in [('registered',original),('shifted',second)]:
            assert [r['overlap'][label][k][role]['18']['passing'][1] for k in pair]==counts
    for k,case in r['shifted'].items():
        assert case['maxInWater']==0. and case['display']['broad']['count']==13
        z=r['laterRays'][k]
        assert z['totalRays']==819472 and z['normalErrorDeg'][2]<.8 and z['maxPositionShift']==0.
        assert z['hash']==r['cache']['second/'+z['cache']]
        assert r['overlap']['shifted'][k]['aligned']['18']['n']==217
    for key,folder,num in [('first','',8),('second','second/',4)]:
        deck=r['blind'][key]
        assert len(deck)==num and len({m['name'] for m in deck})==num
        for m in deck:
            assert r['runs'][folder+m['render']]['files'][m['render']+'.png']==m['sha']
        readings=read(HERE/'blind.json')['registered' if key=='first' else 'shifted']
        assert len(readings)==2
        for reviewer in readings:
            assert max(reviewer['certain'].values())<4
            assert set(reviewer['sequence'])==set(reviewer['certain'])
            for letter in reviewer['sequence']:
                name=str(reviewer['reader'])+'-'+letter+'.png'
                assert sum(m['name']==name for m in deck)==1
    print('Model 13, daylight, controls, geometry, registration, path reversals and shifted clock OK')


def canonical(data):
    return json.loads(json.dumps(data,allow_nan=False,default=lambda v:v.tolist()))


def compare(actual,expected,path):
    if actual==expected:
        return
    if isinstance(expected,dict):
        assert actual.keys()==expected.keys(),path
        for k,b in expected.items():
            compare(actual[k],b,path+'/'+k)
    elif isinstance(expected,list):
        assert len(actual)==len(expected),path
        for i,b in enumerate(expected):
            compare(actual[i],b,path+'/'+str(i))
    elif isinstance(expected,float):
        assert np.isclose(actual,expected,rtol=1.e-9,atol=1.e-11),(path,actual,expected)
    else:
        raise AssertionError((path,actual,expected))


def photos(src,evidence):
    paths={'day-inlet':'model-13/day',**{'day-'+k:'day-'+k for k in TAGS},
           **{'later-'+k:'second/day-'+k for k in ('quiet','pocket')}}
    count=0
    for name,tag in paths.items():
        reference=rgb16(src/(tag+'.png'))>>8
        archived=np.array(Image.open(HERE/(name+'.webp')).convert('RGB'))
        assert np.array_equal(reference,archived),name
        count+=archived.size
    for key,sub in (('first','cards'),('second','second/cards')):
        for card in evidence['blind'][key]:
            assert digest(src/sub/card['name'])==card['sha']
    print('Exact RGB high bytes in all seven WebPs,',count,'channel values. Twelve anonymous PNGs verified.')


def replay(src,evidence):
    assert archive.assemble(src)==evidence
    photos(src,evidence)
    print('Eight crops, 64 raw outputs, original hosts, queue times and private data hashes OK')
    def check(name,value):
        compare(canonical(value),read(src/(name+'.json')),name)
        print(name,'recomputed')
    def quiet(f,*args):
        with redirect_stdout(io.StringIO()):
            return f(*args)
    check('meter',quiet(readout.fields,src,'day',TAGS))
    check('routes',{k:route_meter.measure(src,k) for k in ('quiet','bound')})
    check('second',quiet(phase_meter.evaluate,src))
    check('continuity',continuity.evaluate(src))
    check('wind',wind.evaluate(src))
    check('corridor',corridor.evaluate(src))
    check('phases',dict(central=sweep.support(Profile(src)),whole=quiet(sweep.forecast,src,TAGS)))
    with tempfile.TemporaryDirectory(prefix='validate-',dir=src) as tmp:
        entries=[('',k) for k in TAGS]+[('second/',k) for k in ('quiet','pocket')]
        for folder,mode in entries:
            generated=sweep.registration(src,mode,out=Path(tmp),shifted=bool(folder))
            tag=folder+'rays-'+mode
            stored=read(src/(tag+'.json'))
            with np.load(Path(tmp)/generated['cache']) as product,np.load(src/folder/stored['cache']) as original:
                assert product.files==original.files
                for field in product.files:
                    assert np.array_equal(product[field],original[field]),(tag,field)
            # Archive metadata may vary with the installed Zip implementation.
            assert digest(src/folder/stored['cache'])==stored['hash']
            generated['hash']=stored['hash']
            check(tag,generated)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=ROOT,type=Path)
    p.add_argument('--raw',action='store_true')
    a=p.parse_args()
    evidence=read(HERE/'evidence.json')
    documents()
    inspect(evidence)
    if a.raw:
        replay(a.root,evidence)
    print('PASS')
