"""Audit the archived review without Blender or its scratch cache."""
from PIL import Image
import numpy as np
from .archive import ROOT, REVIEW, digest, get, series
from .measure import Camera, Y, background_masks, decode
from .pairs import build


def reports():
    public = get(ROOT/'report.json')
    review = get(REVIEW/'report.json')
    keys = {'id','ready','status','title','control','field','held','result','limits','next','plates','sources'}
    for folder,doc in [(ROOT,public),(REVIEW,review)]:
        assert set(doc)==keys
        assert doc['id']=='glass' and doc['ready'] is True and doc['status']=='verified'
        assert all(doc.values())
        labels = [p['label'] for p in doc['plates']]
        assert len(set(labels))==len(labels)>=2
        for p in doc['plates']:
            assert (folder/p['file']).is_file()
        assert all(s['url'].startswith('https://') and s['title'] and s['use'] for s in doc['sources'])
    ledger = get(ROOT/'measurements.json')
    assert len(ledger['webp'])==len(public['plates'])==8
    for p in public['plates']:
        file = ROOT/p['file']
        assert digest(file)==ledger['webp'][file.stem]
    for k,v in ledger['source'].items():
        assert digest(ROOT/k)==v
    return review


def archive():
    review=reports()
    log = get(REVIEW/'receipts.json')
    table = get(REVIEW/'measurements.json')
    assert log['version']=='5.2.6 LTS' and log['harbourDevice']['backend']=='CUDA'
    for k,v in {**log['source'],**log['analysis']}.items():
        assert digest(ROOT/k)==v, k
    assert log['hatch3']['glass/module.py']==log['source']['module.py']
    assert log['hatch3']['signal/module.py'].startswith('ef3deeba')
    assert log['hatch3']['expose.py'].startswith('66c21da0')
    all_cases = {d['dir']+'/'+k for d in series() for k in d['cases']}
    omit = {d['dir']+'/'+k for d in series() for k in d.get('numbersOnly',[])}
    assert set(log['runs'])==all_cases==set(table)
    assert set(log['prints'])==all_cases-omit
    assert {p.name for p in (REVIEW/'plates').glob('*.webp')}=={
        v['file'].split('/')[-1] for v in log['prints'].values()}
    assert {p['file'] for p in review['plates']} <= {p['file'] for p in log['prints'].values()}
    for name,row in log['runs'].items():
        view = log['views'][row['view']]
        expect = {'backend':'CPU','device':'CPU'} if '/front.grades-' in name else log['harbourDevice']
        assert row['device']==expect
        bench = view['host']=='chart'
        assert row['seed']==(317 if name.startswith('grades2/') else 173 if bench else 1827)
        meter=row['view']=='unit544'
        assert row['samples']==(4 if meter else 32 if bench else 36)
        assert meter==bool(row['shell'].get('unityMeter'))
        if '/front.grades-' in name:
            sample = row['shell']
            assert sample['boundaryShaders']==(2 if name.endswith('splitf') else 1)
            assert sample['maxCornerNormalChange']<1e-6 and sample['wetFaces']==360
            assert sample['sharpFacets']==576 and sample['film_nm']==0
            assert sample['minLightBounces']==4 and sample['minTransparentBounces']==6
        assert (name=='light/day.open-air')==bool(row['shell'].get('omittedForReference'))
        assert row['shell']['emitters']==0 and row['shell']['drops']==15
        if name not in omit:
            entry = log['prints'][name]
            file = REVIEW/entry['file']
            assert digest(file)==entry['sha256']
            with Image.open(file) as image:
                assert image.size==(view['width'],)*2
                image.verify()
        if view['host']=='chart':
            continue
        if row['view']=='day288':
            assert not view['jewel']['active'] and not any(view['lights'].values())
            assert set(view['lights'])==set(table[name]['zeroDayGroups'])
            assert len(view['lights'])==8
        else:
            assert view['jewel']['active'] and table[name]['starPass']['rose']>0
        if 'fullFrameCheck' in table[name]:
            assert table[name]['fullFrameCheck']['roseMedianRelativeDelta']<1e-5
    assert (REVIEW/'pairs.js').read_text(encoding='utf-8')==build()
    print('Matched',len(all_cases),'frames and',len(log['prints']),'review plates to their receipts.')
    return table


def geometry():
    fits = get(REVIEW/'contact.json')['cases']
    sockets = get(REVIEW/'sockets.json')['cases']
    assert len({v['waterSha256'] for v in fits.values()})==1
    assert len({v['patches'] for v in sockets.values()})==1
    assert sockets['pick-ar']['finish']==sockets['finish-ar']['finish']
    assert len({sockets[k]['geometry'] for k in ('plus5','pick-ar','quiet-soft','quiet-blue','quiet-fine')})==1
    for item in sockets.values():
        assert not any(item['checks']['intersections'].values())
        assert len(item['assembly']['seats'])==4 and item['assembly']['openings']==0
    for item in fits.values():
        assert item['contactEdges']==360 and item['outerWaterMm']<=409
        assert min(item['waterVolumeMl'])>0 and len(item['waterVolumeMl'])==15
        assert item['minCosToRadial']>.98 and item['minCosShadingToTriangle']>.99
        assert item['closestCavityMm']>381.8 and item['maxExteriorVertexMm']<398.001
        gaps=item['clearanceLowerMm']
        assert gaps['T0 · Polar mounts']['dryMm']>1.99
        assert gaps['T0 · Meridians']['wetMm']>17.
        assert gaps['Signal · Polar wires']>8.81
        assert item['outline']['rose']=={'Wind rose':705}
        assert item['outline']['flank']=={'Beyond':495}
        assert item['direct']['left']['split']==0
    assert fits['original']['direct']['right']['split']>0
    assert fits['finish-cut']['direct']['right']['split']>0
    for k in ('plus5','plus10','pick-ar','trim-clear'):
        assert fits[k]['direct']['right']['single']==151
        assert fits[k]['orbit']['35']['hits']==80
    assert fits['trim-clear']['key']['dawn']['return']['metalToSunMm'] is None
    assert fits['trim-clear']['key']['dawn']['smooth']['metalToSunMm']>0
    reg=get(REVIEW/'regions.json')
    areas={k:int(mask.sum()) for k,mask in decode(reg)}
    assert areas==dict(left=1649,right=1845,dew=56)
    assert sum(reg['directDewPixels'])==56 and min(reg['directDewPixels'])>0
    print('The polar contacts, direct rays and four bonded seats pass.')


def optics(t):
    old=t['bench/angle.original']['ticks']
    assert old['right']['visible']==10 and old['left']['visible']==15
    for row,hits,shared in [('bench/angle.original',25,23),('bench/angle.finish-cut',21,21)]:
        profiles=t[row]['ticks']['right']['doubles']['40']
        assert profiles['split']==hits and profiles['alsoDirect']==shared
        assert profiles['printOnly']==hits-shared
    for name in ('shift/angle.smooth','shift/angle.plus5','shift/angle.plus10',
                 'bench/angle.pick-ar','bench/angle.trim-clear'):
        for k in ('left','right'):
            marks=t[name]['ticks'][k]
            assert marks['visible']==15 and marks['doubles']['40']['split']==0
    assert t['light/day.finish-ar']['display']['blueSeparation']>t['shift/day.original']['display']['blueSeparation']
    assert t['light/day.finish-satin']['display']['edge']['contrast']<t['light/day.finish-ar']['display']['edge']['contrast']
    assert t['bench/dawn.trim-clear']['returns']['dawn']['above235']>0
    for row in ('light/dawn.original','bench/dawn.pick-ar','bench/dawn.trim-clear'):
        assert t[row]['visible']['dew']['above220']==0
    satin=t['light/day.finish-satin']['rearGradient']['meridians']
    for name in ('soft','blue','fine'):
        trial=t['gentle/day.quiet-'+name]
        assert {k:m['pixels'] for k,m in trial['background'].items()}==dict(tips=439,canopy=558,ledge=254)
        edge=trial['rearGradient']['meridians']
        assert all(edge[k]['widthPx']>2*satin[k]['widthPx'] for k in satin)
    assert t['bench/angle.original']['repeat']['changedPrintPixels']<=100
    spectra=get(REVIEW/'spectra.json')
    grades=spectra['glass']
    assert abs(grades['N-SF11']['n_e']-grades['N-LAF21']['n_e'])<.00004
    assert grades['N-BK7']['tau_i_16mm'][2]>.995
    assert grades['N-SF11']['tau_i_16mm'][2]<.949
    assert grades['N-BK7']['D65']['1']['bulk']['equalYCast']<.2
    for key in ('b0','b','f0','f','l'):
        frame=t['grades/front.grades-'+key]
        beam=frame['smoothBeam']
        assert beam['ice']['pixels']==frame['icePixels']==2710
        assert beam['ink']['pixels']==frame['darkPixels']==8848
        for sample in beam.values():
            assert sample['smallestGapMm']>3.98 and 16.<sample['meanLengthMm']<16.5
            assert (sample['meanInternal']==[1,1,1])==key.endswith('0')
    for batch in ('grades','grades2'):
        x=t[batch+'/front.grades-b0']
        y=t[batch+'/front.grades-b']
        diff=y['matchedPrint']['ice']
        assert -.2 < diff['meanDeltaRGB'][2] < 0 and diff['sameRGB']>2000
        assert diff['aboveOne']==0 and y['matchedPrint']['ink']['aboveOne']==0
        assert abs(y['iceRGB'][2]/x['iceRGB'][2]-.9955)<.0005
    assert .49<t['grades/front.grades-b0']['glare']['contrast']<.5
    assert .33<t['grades/front.grades-f0']['glare']['contrast']<.34
    assert t['grades/front.grades-f']['matchedPrint']['ice']['meanDeltaRGB'][2]<-1
    assert t['grades/front.grades-f']['iceRGB'][2]<t['grades/front.grades-l']['iceRGB'][2]
    for name in ('b','f','l'):
        trial=t['meter4/front.grades-meter'+name]
        for window in ('near','through'):
            assert trial[window]['maxAbsMeanError']<.00002
    broken=t['meter4/front.grades-splitf']
    assert broken['near']['maxAbsMeanError']>.5 and broken['through']['maxAbsMeanError']>.5
    print('Checked separate exposures for glass grade, interface, thickness and glare.')


def foliage(t):
    """Recalculate local detail from the archived prints using direct box means."""
    log=get(REVIEW/'receipts.json')
    masks=background_masks(Camera.from_record(log['views']['day288']))
    exclusions=get(REVIEW/'regions.json')['backgroundExclusions']
    for mask in masks.values():
        mask.flat[exclusions]=False

    def samples(luma,key,size,trim):
        y,x = np.nonzero(masks[key])
        keep = ((x>=x.min()+trim)&(x<=x.max()-trim)&
                (y>=y.min()+trim)&(y<=y.max()-trim))
        y,x = y[keep,None,None],x[keep,None,None]
        def box(width):
            i = np.arange(width)-width//2
            return luma[y+i[:,None],x+i].mean((1,2))
        return box(3)-box(size)

    clear='light/day.finish-ar'
    satin='light/day.finish-satin'
    blue='gentle/day.quiet-blue'
    fine='gentle/day.quiet-fine'
    names=(clear,satin,blue,fine)
    colors,values={},{}
    for name in names:
        image=Image.open(REVIEW/log['prints'][name]['file']).convert('RGB')
        rgb=np.asarray(image).astype(float)
        red,green,b=rgb[masks['tips']].T
        colors[name]=np.array([np.sum(b-np.maximum(red,green)>k) for k in (5,10,15)])
        assert colors[name][1]==t[name]['background']['tips']['blueAbove10']
        values[name]=rgb@Y
    assert np.all(colors[fine]>colors[clear])
    for key in ('canopy','ledge'):
        ratios,correlations={k:[] for k in names},{k:[] for k in names}
        for width in (7,9,11):
            for trim in (0,1,2):
                ref=samples(values[clear],key,width,trim)
                for name in names:
                    test=samples(values[name],key,width,trim)
                    ratios[name].append(test.std()/ref.std())
                    correlations[name].append(np.corrcoef(ref,test)[0,1])
                    if trim==0 and width==9:
                        m=t[name]['background'][key]
                        assert abs(m['relativeSD']-ratios[name][-1])<1e-7
                        assert abs(m['correlation']-correlations[name][-1])<1e-7
        for measure in (ratios,correlations):
            assert np.all(np.array(measure[fine])>measure[blue])
            if key=='ledge':
                assert np.all(np.array(measure[fine])>measure[satin])
        print(f"Cool .080 {key} | Relative detail {min(ratios[fine]):.3f}–{max(ratios[fine]):.3f}"
              f" | r {min(correlations[fine]):.3f}–{max(correlations[fine]):.3f}")


if __name__=='__main__':
    data=archive()
    geometry()
    optics(data)
    foliage(data)
