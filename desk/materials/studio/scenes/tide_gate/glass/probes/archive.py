"""Read all T4 review receipts. Explicit --save writes only the selected evidence."""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image

from .measure import Camera, Y, digest, jewel_masks, measure, plate, read
from .spectrum import spectra

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT/'review'
JOINT = Path('D:/Constellate-render-cache/TideGate/joint')
ANALYSIS = ['optics.py',*('probes/'+p for p in (
    'archive.py','beam.py','contact.py','measure.py','rays.py','read.cjs','sockets.py','spectrum.py'))]


def get(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def tidy(obj):
    if isinstance(obj,dict):
        return {k:tidy(v) for k,v in obj.items()}
    if isinstance(obj,(list,tuple)):
        return [tidy(x) for x in obj]
    if isinstance(obj,float):
        return float(format(obj,'.9g'))
    return obj


def store(path,data):
    text = json.dumps(tidy(data),indent=2,ensure_ascii=False,allow_nan=False)
    path.write_text(text+'\n',encoding='utf-8')


def series():
    return get(REVIEW/'series.json')


def commands():
    print('$previousDevice = $env:NOCTURNE_DEVICE')
    print('try {')
    for batch in series():
        print("  $env:NOCTURNE_DEVICE = '"+batch.get('device','CUDA')+"'")
        flags = ' '.join('--'+k+' '+str(batch[k]) for k in ('samples','seed','scale') if k in batch)
        if batch.get('centre'):
            flags += ' --centre'
        print('  & $python -B -u -m cycles_device -m scenes.tide_gate.glass.probes.run',
              '"$rev/'+batch['dir']+'"',' '.join(batch['cases']),flags)
        print("  if ($LASTEXITCODE) {throw 'Check the render receipt'}")
    print('} finally { $env:NOCTURNE_DEVICE = $previousDevice }')


def save_print(folder,stem,dest):
    """Match the exact 8-bit RGB samples used by the print meter."""
    dest.parent.mkdir(parents=True,exist_ok=True)
    pixels = Image.open(folder/(stem+'.png')).convert('RGB')
    pixels.save(dest,lossless=True,method=5)
    assert Image.open(dest).convert('RGB').tobytes()==pixels.tobytes()
    return digest(dest)


def verify_sources(receipt,source):
    for k,v in receipt['source'].items():
        assert k not in source or v==source[k], 'Two versions of '+k
        assert digest(ROOT/k)==v, k
        source[k] = v


def validate(rec,batch,master):
    mood,name = rec['case'].split('.')
    bench = rec['host']=='chart'
    scale = batch.get('scale',1)
    tight = batch.get('centre',False)
    assert rec['width']==(544 if bench else 128 if tight else 288)*scale
    assert rec['version']=='5.2.6 LTS' and rec['exposure']==0
    assert rec['seed']==batch.get('seed',173 if bench else 1827)
    assert rec['samples']==batch.get('samples',32 if bench else 36)
    assert rec['paths']==([14,6,12,2] if bench else [17,6,14,5])
    assert rec['clamp']==([0,0] if bench else [0,36])
    shell = rec['shell']
    assert shell['drops']==15 and shell['emitters']==0 and shell['state']=='field'
    assert shell['outer_m']==.398 and shell['inner_m']==.382
    if bench:
        assert rec['camera']['angle']=={'front':0,'angle':35}[mood]
        assert shell['mood']=='dawn'
        return
    assert shell['mood']==mood
    assert rec['full']==[d*scale for d in master['size']]
    assert rec['offset']==[p*scale for p in ((164,122) if tight else (84,40))]
    assert master['view']=='inlet'
    for k in ('device','version','camera','lights','natural','objects','faces','exposure'):
        assert rec[k]==master[k], (k,rec[k],master[k])
    assert rec['frozen']==master['source'] and rec['jewel']==master['parts']['signal']
    assert rec['jewel']['active']==(mood!='day')
    if name=='original':
        assert shell==master['parts']['glass']
    if mood=='day':
        assert sorted(rec['groups'])==sorted(rec['lights']) and not any(rec['lights'].values())
    else:
        assert rec['groups']==['Star'] and all(rec['lights'].values())


def match_master(meta,folder,masters):
    """Same rays as the full parent frame. OIDN may change near a crop edge."""
    w = meta['width']
    x,y = meta['offset']
    mood = meta['case'].split('.')[0]
    ref = read(masters/(mood+'.exr'),*meta['full'])[y:y+w,x:x+w]
    crop = read(folder/(meta['case']+'.exr'),w)
    delta = abs((crop-ref)@Y)
    m = jewel_masks(Camera.from_record(meta))[0]
    rel = abs(np.median(crop[m]@Y)/np.median(ref[m]@Y)-1)
    return dict(p95DeltaY=float(np.percentile(delta,95)),meanAbsDeltaY=float(delta.mean()),
                roseMedianRelativeDelta=float(rel))


def match_chart(previous,repeat):
    a,_,one,p = plate(previous)
    b,_,two,q = plate(repeat)
    for k in ('camera','width','samples','seed','device','version'):
        assert a[k]==b[k],k
    change = abs(p-q)
    return dict(firstReceipt=digest(previous),
                meanAbsDeltaRGB=float(abs(one-two).mean()),
                maxAbsDeltaRGB=float(abs(one-two).max()),
                changedPrintPixels=int(np.any(change>0,axis=2).sum()),
                maxPrintChange=int(change.max()))


def compare_profiles(cuts,ticks):
    """Keep actual ink hits and red-minus-blue tests on the same scan lines."""
    for side,target in ticks.items():
        direct = cuts['direct'][side]
        assert target['doubles']['scans']==direct['scans']
        ray = set(direct['splitProfiles'])
        for key in ('30','40','50'):
            printed = target['doubles'][key]
            bands = set(printed['splitProfiles'])
            printed['alsoDirect'] = len(ray & bands)
            printed['printOnly'] = len(bands - ray)
            printed['directOnly'] = len(ray - bands)


def archive(args):
    batches = series()
    contact = get(args.root/'contact.json')
    regions = contact.pop('regions')
    clear = np.asarray(Image.open(args.root/'light/day.finish-ar.png').convert('RGB')).astype(float)
    frozen = args.joint/'hatch-3/code/scenes/tide_gate'
    masters = args.joint/'model-3'
    master = {m:get(masters/(m+'.json')) for m in ['day','dawn','night']}
    for item in master.values():
        assert item['source']==master['day']['source']
    baseline = master['day']['source']
    for k,v in baseline.items():
        assert digest(frozen/k)==v, k
    source,views,runs,results,proof = {},{},{},{},{}
    for batch in batches:
        folder = args.root/batch['dir']
        for case in batch['cases']:
            mood,name = case.split('.')
            ident = batch['dir']+'/'+case
            file = folder/(case+'.json')
            rec = get(file)
            assert rec['case']==case and ident not in runs
            validate(rec,batch,master.get(mood))
            verify_sources(rec,source)
            if batch.get('device')=='CPU':
                assert case.startswith('front.grades-')
                assert rec['device']=={'backend':'CPU','device':'CPU'}
            else:
                assert rec['device']==master['day']['device']
            w = rec['width']
            view = ('unit' if rec['shell'].get('unityMeter') else mood)+str(w)
            shot = {k:rec[k] for k in ('host','width','camera','paths','clamp','exposure','groups',
                                       'full','offset','lights','natural','jewel','objects','faces') if k in rec}
            assert views.setdefault(view,shot)==shot, view
            runs[ident] = dict(view=view,device=rec['device'],shell=rec['shell'],samples=rec['samples'],seed=rec['seed'],
                               receipt=digest(file),files=rec['hashes'],inputs=list(rec['source']))
            reference = clear if mood=='day' else None
            refcase = {'grades-b':'front.grades-b0','grades-f':'front.grades-f0',
                       'grades-l':'front.grades-f0'}.get(name)
            if refcase:
                other = get(folder/(refcase+'.json'))
                assert other['shell']['ior']==rec['shell']['ior']
                assert other['shell']['sigma']==[0,0,0]
                for k in ('camera','width','samples','seed','device','version','source'):
                    assert rec[k]==other[k]
                reference = np.asarray(Image.open(folder/(refcase+'.png')).convert('RGB')).astype(float)
            metrics = measure(file,regions,reference)
            if refcase:
                metrics['matchedPrint']['reference'] = batch['dir']+'/'+refcase
            if mood=='angle' and name in contact['cases']:
                compare_profiles(contact['cases'][name],metrics['ticks'])
            original = args.root.parent/'proof/angle-field.json'
            if case=='angle.original' and rec['seed']==173 and original.exists():
                metrics['repeat'] = match_chart(original,file)
            if mood in master and name=='original' and rec['seed']==1827 and w==288:
                metrics['fullFrameCheck'] = match_master(rec,folder,masters)
            if mood in ('dawn','night'):
                star = read(folder/(case+'-Star.exr'),w)@Y
                active,flank = jewel_masks(Camera.from_record(rec))[:2]
                metrics['starPass'] = dict(rose=float(np.median(star[active])),
                                           flank=float(np.median(star[flank])))
                assert metrics['starPass']['rose']>0
            results[ident] = metrics
            if args.save and case not in batch.get('numbersOnly',[]):
                path = 'plates/'+ident.replace('/','-')+'.webp'
                proof[ident] = dict(file=path,sha256=save_print(folder,case,REVIEW/path))
            print('Checked',ident,flush=True)
    if args.save or args.match:
        sockets = get(args.root/'sockets.json')
        for key,value in sockets['frozen'].items():
            assert digest(args.joint/'model-5/code/scenes/tide_gate'/key)==value
        metadata=dict(version=master['day']['version'],harbourDevice=master['day']['device'],
                      analysis={k:digest(ROOT/k) for k in ANALYSIS},
                      hatch3=baseline,source=source,views=views,runs=runs)
        outputs=dict(measurements=results,spectra=spectra(args.root/'cie'),
                     contact=contact,sockets=sockets)
        if args.save:
            assert proof
            store(REVIEW/'receipts.json',dict(metadata,prints=proof))
            for name,data in outputs.items():
                store(REVIEW/(name+'.json'),data)
            (REVIEW/'regions.json').write_text(json.dumps(regions,separators=(',',':'))+'\n',encoding='utf-8')
        else:
            log=get(REVIEW/'receipts.json')
            for tag,item in log.pop('prints').items():
                png=args.root/(tag+'.png')
                webp=REVIEW/item['file']
                assert digest(webp)==item['sha256']
                assert Image.open(png).convert('RGB').tobytes()==Image.open(webp).convert('RGB').tobytes()
            assert tidy(metadata)==log and regions==get(REVIEW/'regions.json')
            for name,data in outputs.items():
                assert tidy(data)==get(REVIEW/(name+'.json')), name
            print('Confirmed raw readings and exact RGB samples against the saved review.')
    print('Matched',len(runs),'frames over',len(views),'views on',sorted({r['device']['backend'] for r in runs.values()}))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path,nargs='?',default=JOINT.parent/'glass/r2')
    p.add_argument('--joint',type=Path,default=JOINT)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--save',action='store_true')
    mode.add_argument('--match',action='store_true',help='compare the original cache to the saved review')
    mode.add_argument('--commands',action='store_true')
    args = p.parse_args()
    if args.commands:
        commands()
    else:
        archive(args)
