"""Verify the archive without Blender. Add --raw for the complete original pass audit."""
import argparse
from hashlib import sha256
from pathlib import Path
import math
import re
import numpy as np
from PIL import Image
from paths import (HERE,SCRATCH,Surface,read,strip_mask,project,EYE,strips,escape,
                   unit,dot,pixel_ray)
from screen import split,hull,assess,test_solar,safe,top_slope,reach
from measure import digest,luminance,masked,separation,sliding,plate,exr
from compare import regions,band,plate_stats,change,solar_summary,shadow,skyline
from aircheck import screen_site
from banks import envelopes,alternatives
from access import obstructions,projected_claim,per_pixel,vertical_sails


def equal(a,b,path='root'):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),(path,a.keys(),b.keys())
        for k,v in a.items():
            equal(v,b[k],path+'/'+k)
    elif isinstance(a,(list,tuple,np.ndarray)):
        np.testing.assert_allclose(a,b,rtol=1.e-6,atol=2.e-8,err_msg=path)
    elif isinstance(a,(str,type(None),bool)):
        assert a==b,(path,a,b)
    else:
        assert math.isclose(a,b,rel_tol=1.e-6,abs_tol=2.e-8),(path,a,b)


def archive(root=HERE):
    report=read(root/'report.json')
    assert set(report)==set('id ready status title control field held result limits next plates sources'.split())
    assert report['id']=='water-shelter' and report['ready'] and report['status']=='verified'
    assert all(v for v in report.values())
    assert [x['file'] for x in report['plates']]==['open.webp','ship.webp']
    assert len({x['label'] for x in report['plates']})==2
    assert len(report['sources'])>=2
    assert all(i['url'].startswith('https://') and i['title'] and i['use'] for i in report['sources'])
    ev=read(root/'evidence.json')
    for section in ('tools','images'):
        for name,h in ev[section].items():
            assert Path(name).name==name and digest(root/name)==h,(section,name)
    assert 'aerostat.py' in ev['tools'] and 'access.py' in ev['tools']
    assert len(ev['images'])>=10
    f=ev['frame']
    assert ev['assembly']=='joint/model-9/code'
    assert len(f['source'])==70
    assert f['source']['expose.py']=='d802f4555938f3261b56b4508b2e12ca1e828dda6ad7dac9781d59dda56cce05'
    for k in ('module','turned','smalt','shoal','optics'):
        name=k+'.py'
        assert digest(root.parent/name)==f['source']['water/'+name],name
    assert f['clip']==[544,396,1024,576] and f['fullSize']==[1024,576]
    assert f['view']=='inlet' and f['mood']=='day'
    assert f['camera']==[[0,-3.4,1.64],[0,15,1.8608],32]
    assert f['device']['backend']=='CUDA' and 'GTX 980 Ti' in f['device']['device']
    assert f['version']=='5.2.6 LTS' and f['seed']==1827 and f['samples']==40
    assert not any(f['lights'].values())
    assert f['natural']['azimuth']==38 and f['natural']['elevation']==37
    assert ev['focus']['mode']=='chord' and ev['focus']['spectrum']=='quiet'
    assert len(ev['focus']['harmonics'])==26 and ev['sub']==4
    water=ev['water']
    assert water['smalt'] and water['mode']=='turned' and water['moving'] and water['seconds']==0
    assert water['staff']==[4.2,4.614] and water['treads_m']==[.14,.35,.61,.93]
    assert water['ior']==1.333 and water['absorption_m_inv']==[.76,.145,.081]
    assert water['scattering_m_inv']==[.025,.064,.1] and water['g']==.52
    assert ev['boundary']['tide']=='0badfe830043e5073885576bcfc04b4893fd9d258e69b48c3dc7b6bb0b35b67b'
    assert ev['boundary']['distribution']=='MULTI_GGX' and abs(ev['boundary']['roughness']-.032)<1.e-7
    assert ev['originalObjects']==287 and ev['totalObjects']==289
    assert ev['totalFaces']-ev['originalFaces']==8572
    counts=ev['geometryAudit']
    assert counts['runner']==ev['tools']['counts.py']
    assert counts['device']==f['device']
    assert counts['before']==counts['restored'] and counts['before']['dataFaces']==1050277
    for k in ('byObject','linkedFaces','dataFaces'):
        assert counts['installed'][k]-counts['before'][k]==8572
    assert counts['installed']['byObject']==ev['totalFaces']
    assert counts['before']['byObject']==ev['originalFaces']
    prop=ev['prop']
    assert prop==ev['airshipInspection']['prop']
    assert prop['source']==ev['tools']['aerostat.py']
    assert prop['skyMargin_px']>7.8 and prop['aperture'][1][1]<-7.8
    best=hull(150.,48.,.405)
    assert safe(best)
    equal(test_solar(best),prop['sun'])
    equal(solar_summary(),ev['disk'])
    equal(obstructions(),ev['access']['flat'])
    for k in ('22.5','21.0'):
        sun=ev['disk'][k]
        assert 0<min(sun['x']) and max(sun['x'])<1024
        assert 0<min(sun['y']) and max(sun['y'])<576
    q=ev['search']['quiet']
    assert q['samples']==414720 and ev['search']['eligible']==146
    assert q['rightOrTop']['40']['right']['count']==0
    assert 0.<q['rightOrTop']['inf']['right']['F']<.0001
    assert .14<q['rightOrTop']['150']['top']['F']<.145
    hits=ev['actualIntersections']['clear']
    assert hits['samples']==103680 and hits['hits']==12796 and abs(hits['fresnelShare']-.0741)<.00001
    assert ev['calibration']['calibration']['openVsOriginal']['maxAbsoluteRGB']<.000003
    assert ev['calibration']['calibration']['normal']['quiet']['degrees'][2]<.6
    assert ev['calibration']['footprint']['results']['face4']['weighted'][1]==0.
    assert ev['access']['wide']['flightPixels']==ev['calibration']['footprint']['flightPixels']
    d=ev['day']
    assert d['positionDrift']<1.e-5 and d['normalDrift']<1.e-5
    def load(name,size):
        with Image.open(root/(name+'.webp')) as im:
            assert im.size==size
            return np.asarray(im.convert('RGB')).astype(float)
    frames=[load(k,(480,180)) for k in ('open','ship')]
    assert np.any(frames[0]!=frames[1])
    for key,image in zip(('control','airship'),frames):
        Y=luminance(image)
        equal(separation(Y,f['clip']),d[key]['displaySeparators'])
        for shift in (-1,0,1):
            equal(sliding(Y,f['clip'],shift),d[key]['displaySliding'][str(shift)])
        equal(masked(Y,f['clip']).mean((-1,-2)),d[key]['display'])
        equal([separation(Y,f['clip'],shift)['above05'] for shift in (-1,1)],d[key]['displayNudge'])
        arr=d[key]
        for k in ('raw','gloss','trans','display'):
            assert np.asarray(arr[k]).shape==(4,3)
        equal(np.array(arr['gloss'])/arr['raw'],arr['glossShare'])
        equal(np.array(arr['raw'])-arr['gloss']-arr['trans'],arr['residual'])
    all_pixels=np.ones((180,480),bool)
    equal(band(*frames,all_pixels,f['clip'][:2]),d['fullBand'])
    equal(change(*frames,all_pixels),d['regions']['full']['display'])
    views=[load(k,(736,66)) for k in ('shadow-open','shadow')]
    y,x=np.mgrid[286:352,240:976]
    support=(x>=255)&(x<954)&(y>=312)&(y<321)
    equal(band(*views,support,(240,286)),ev['distance']['band'])
    equal(change(*views,support),ev['distance']['display'])
    interior=np.zeros_like(support)
    interior[10:-10,10:-10]=True
    edge=ev['distance']['peaks']['interior']['band']
    equal(band(*views,interior,(240,286)),edge)
    assert edge['worstWindow']==ev['banks']['registered']['core']
    assert ev['banks']['registered']['profile']['rawCorrelation']>.9
    assert ev['banks']['clear']['original']['number']==11
    skies=[load(k,(304,120)) for k in ('air-open','air')]
    core=np.zeros((120,304),bool)
    core[10:-10,10:-10]=True
    equal(band(*skies,core,(656,72)),ev['air']['band'])
    equal(change(*skies,core),ev['air']['zones']['interior']['display'])
    assert ev['airCheck']['nonzero']['22.5']==ev['airCheck']['nonzero']['21.0']==[]
    assert ev['access']['wide']['correlations']['direct']>.75
    for label in ('flight','majority','none','touched'):
        t=ev['access']['wide']['regions'][label]
        assert abs(t['directLoss']+t['indirectLoss']+t['glossDelta'])<1.e-7
    load('inspection',(720,320))
    print('Archive verified. Matched daylight plates, shadow, sun openings, path test, source hashes and 5 held water files.')
    return ev


def raw(ev,src):
    model=src/'model-9'
    for file,h in ev['frame']['source'].items():
        assert digest(model/'code'/'scenes'/'tide_gate'/file)==h,file
    for name in ('day.exr','day.png'):
        assert digest(model/name)==ev['originals'][name],name
    for file,h in ev['airshipInspection']['files'].items():
        assert digest(src/file)==h
    s=Surface(src)
    m=np.load(src/'boundary.npz')
    identity=sha256(b''.join(m[k].tobytes() for k in ['xyz','normals','triangles'])).hexdigest()
    assert identity==ev['boundary']['tide']
    before,one=plate(src,'open')
    after,two=plate(src,'ship')
    for k,r in [('open',before),('ship',after)]:
        assert r['files']==ev['files'][k]
        for name,value in ev['frame'].items():
            assert r[name]==value,name
        assert r['parts']['water']==ev['water']
        assert r['runner']==ev['tools']['harbour.py']
    for k,A in [('control',one),('airship',two)]:
        equal(plate_stats(A,before['clip']),ev['day'][k])
    x,y,X,Y=before['clip']
    diff=np.abs(exr(model/'day.exr')[y:Y,x:X]-one['raw'])
    assert diff.max()<.000003 and diff.mean()<.00000003
    for k,mask in regions(s,before,one).items():
        for label,target in ev['day']['regions'][k].items():
            equal(change(one[label],two[label],mask),target)
    for k in ('position','normal'):
        equal(np.max(np.abs(one[k]-two[k])),ev['day'][k+'Drift'])
    equal(shadow(src,after,False),ev['distance'])
    equal(skyline(src,after,False),ev['air'])
    for k,item in screen_site(src).items():
        assert item==ev['airCheck'][k]
    equal(envelopes(src,before),ev['banks']['registered'])
    more=alternatives(src)
    for name in more:
        assert more[name]['number']==ev['banks']['clear'][name]['number']
        for a,b in zip(more[name]['bestBySize'],ev['banks']['clear'][name]['bestBySize'],strict=True):
            equal(a,b)
    directional=strips(s,8)
    equal(reach(directional),ev['search']['quiet'])
    for c in ev['search']['best']:
        equal(assess(directional,c['hull']),c['geometry'])
    equal(projected_claim(s,before,one,two),ev['access']['registered'])
    equal(vertical_sails(s),ev['access']['sails'])
    wide,px=per_pixel(s,before,one,two)
    equal(wide,ev['access']['wide'])
    masks=np.load(src/'masks.npz')
    for k,a in px.items():
        np.testing.assert_allclose(a,masks[k],rtol=1.e-6,atol=1.e-9)
    print('Raw verification passed. All 70 model sources, daylight passes, boundary, masks and 414720 ray estimates.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',action='store_true')
    parser.add_argument('--root',type=Path,default=SCRATCH)
    args=parser.parse_args()
    evidence=archive()
    if args.raw:
        raw(evidence,args.root)
