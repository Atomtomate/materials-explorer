"""Verify the comparison plates, the local profile and the paired render settings.

The default mode needs only the supplied files. Use --record only in a clean
working copy after producing every named render with the documented commands.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from PIL import Image
from ..measure import sample,luma,inspect

HERE=Path(__file__).resolve().parent
PRIMARY=HERE.parent/'plates'
PLATES=HERE/'plates'
RECORD=HERE/'evidence.json'
SERIES={
    'patch': ('meniscus','opal','curved','vault','desk','linen','polish'),
    'macro': ('meniscus','opal','curved'),
    'one': ('control','refit','curved'),
    'glance': ('strip','polish','precision'),
    'dial': ('precision',),
    'whole': ('precision',),
    'room': ('precision',),
    'blade': ('blade',),
}
FIELDS=('backend','device','active','renderer','rig','clock','lamp','seed','denoise','exposure',
        'look','transform','transmission','glossy','bounces','clamp')
GATE=('view','samples','resolution','sensor','shift','focal','matrix','guard')
PRIMARY_VIEWS={'patch':'flinque','macro':'macro','dial':'enamel-dial','whole':'whole','room':'room'}
SAMPLES={'patch':32,'room':28,'whole':40}
PROFILE=HERE.parent/'profile-data.js'


def plate(view,trial):
    return PLATES/f'{trial}-{view}.webp'


def read(path):
    with Image.open(path) as image:
        return image.convert('RGB')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pick(data,keys):
    return {k:data[k] for k in keys}


def check_profile():
    line=PROFILE.read_text(encoding='utf-8').split('window.VitreousProfile=')[-1].strip()
    trace=json.loads(line.rstrip(';'))
    assert trace['angle']==42.55 and trace['stepUm']==20 and trace['originUm']==-7995
    radii=np.array(trace['rows'])
    assert radii.shape==(783,3)
    z=np.arange(len(radii))*20-7995
    backing,colour=np.diff(radii,axis=1).T
    depth=colour[(z>=-7820)&(z<=7470)]
    assert np.allclose([depth.min(),depth.max(),colour[0],colour[-1]],[426.4,691.2,254.4,254.4],atol=.2)
    assert np.allclose([backing.min(),backing.max()],[435.,795.6],atol=.2)
    print('Section. Face, ends and substrate in microns',
          np.round([depth.min(),depth.max(),colour[0],colour[-1],backing.min(),backing.max()],1))


def record():
    # The study package is six subdirectories below Studio.
    live=HERE.parents[5]/'.work/study-star_glass/vitreous/live'
    PLATES.mkdir(exist_ok=True)
    evidence={'assembly':'flinque','profile':digest(PROFILE),'cameras':{},'control':{},'images':{}}
    jobs=[]
    for view,trials in SERIES.items():
        count=SAMPLES.get(view,64)
        entries=('flinque',)+trials if view in PRIMARY_VIEWS else trials
        for trial in entries:
            name=f'{trial}-{view}-{count}'
            info=json.loads((live/(name+'.json')).read_bytes())
            assert info['stage']==trial and info['view']==view
            common=pick(info,FIELDS)
            assert evidence.setdefault('common',common)==common
            optics=pick(info,GATE)
            assert evidence['cameras'].setdefault(view,optics)==optics
            assert info['samples']==count
            image=read(live/(name+'.png'))
            assert sha256(image.tobytes()).hexdigest()==info['rgb']
            assert list(image.size)==[dim-2*info['guard'] for dim in info['resolution']]
            counts=info['intactEquator']
            summary={'triangles':sum(counts.values()),'face':counts['equator.face'],
                'figures':sum(n for key,n in counts.items() if key.startswith('equator.number'))}
            if trial=='flinque':
                original=PRIMARY/(PRIMARY_VIEWS[view]+'.webp')
                reference=read(original)
                assert reference.size==image.size
                if view not in ('whole','room'):
                    assert reference.tobytes()==image.tobytes()
                entry=json.loads((PRIMARY.parent/'evidence.json').read_bytes())['frames'][original.stem]
                assert digest(original)==entry['sha256']
                evidence['control'][view]={'sha256':digest(original),'rawRGB':info['rgb'],**summary}
                raw=image
                continue
            if trial=='precision' and view in ('dial','whole','room'):
                difference=np.abs(luma(raw)-luma(image))
                evidence['control'][view]['newComparison']={
                    'meanAbsoluteLumaChange':round(float(difference.mean()),4),
                    'percentAboveTen':round(float(np.mean(difference>10)*100),4)}
                if view=='dial':
                    phone=image.resize((390,284),Image.Resampling.LANCZOS)
                    jobs.append((trial,'phone',phone,info['settings'],summary))
            jobs.append((trial,view,image,info['settings'],summary))
    for trial,view,image,parameters,summary in jobs:
        path=plate(view,trial)
        image.save(path,lossless=True,method=6,format='WEBP')
        assert read(path).tobytes()==image.tobytes()
        evidence['images'][path.stem]={'view':view,'trial':trial,'changes':parameters,
            'sha256':digest(path),'dimensions':list(image.size),**summary}
    RECORD.write_text(json.dumps(evidence,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def verify():
    e=json.loads(RECORD.read_bytes())
    common=e['common']
    assert common['backend']=='CUDA' and common['device']=='GPU' and common['seed']==23
    assert common['clock']=='06:15' and common['lamp']=='off' and common['exposure']==1.
    assert common['active'][0][0]=='CUDA' and common['denoise']
    assert digest(PROFILE)==e['profile']
    check_profile()
    for view,name in PRIMARY_VIEWS.items():
        original=e['control'][view]
        assert original['sha256']==digest(PRIMARY/(name+'.webp'))
        assert original['triangles']==2000006
    expect={plate(view,key).stem for view,keys in SERIES.items() for key in keys}
    expect.add('precision-phone')
    assert set(e['images'])==expect=={p.stem for p in PLATES.glob('*.webp')}
    shape={}
    for name,item in e['images'].items():
        path=plate(item['view'],item['trial'])
        assert path.stem==name and digest(path)==item['sha256']
        assert list(read(path).size)==item['dimensions']
        if item['view']=='phone':
            down=read(plate('dial','precision')).resize((390,284),Image.Resampling.LANCZOS)
            assert read(path).tobytes()==down.tobytes()
        else:
            camera=e['cameras'][item['view']]
            assert camera['samples']==SAMPLES.get(item['view'],64)
            assert [x-2*camera['guard'] for x in camera['resolution']]==item['dimensions']
        sig=pick(item,('triangles','face','figures','changes'))
        assert shape.setdefault(item['trial'],sig)==sig
    assert shape['refit']['face']==shape['curved']['face']==1029260
    assert shape['meniscus']['figures']==shape['opal']['figures']==538954
    assert shape['precision']['triangles']==shape['refit']['triangles']==2301640
    print(len(expect),'secondary plates and',len(e['control']),'shared controls verified')


def reading():
    for view in ('dial','phone'):
        mask=read(PRIMARY/('coat-'+view+'.webp'))
        x0,y0,x1,y1=np.rint(np.array([650,244,880,430])*mask.width/1584).astype(int)
        core=luma(mask)[y0:y1,x0:x1]>=155.
        for key,image in [('flinque',read(PRIMARY/('enamel-'+view+'.webp'))),
                          ('precision',read(plate(view,'precision')))]:
            p10=np.percentile(luma(image)[y0:y1,x0:x1][core],10)
            region=inspect(image)
            difference=p10-region[5]
            print(view,key,'margin, field SD, lower return',np.round([difference,region[6],region[9]-region[8]],1))
            assert difference>90 and region[9]-region[8]>15


def lip():
    for trial in ['flinque','vault','desk','linen']:
        im=read(PRIMARY/'flinque.webp' if trial=='flinque' else plate('patch',trial))
        values=sample(luma(im),(562,152),45,10,(0,0))
        centreline=np.median(values,axis=1)
        print(trial,'peak median, offsets above 100',round(centreline.max(),1),
              int(np.count_nonzero(centreline>=100)))


def changes():
    # Pixel coordinates are relative to the lossless RGB files. Each test
    # follows one numeral. The patch excludes the moving vernier below it.
    for view,rect in [('patch',(288,225,506,410)),('macro',(270,54,888,582)),
                      ('one',(366,53,844,746))]:
        original=PRIMARY/(PRIMARY_VIEWS[view]+'.webp') if view in PRIMARY_VIEWS else plate(view,'control')
        base=luma(read(original).crop(rect))
        for trial in SERIES[view]:
            if trial not in ('meniscus','opal','curved','refit'):
                continue
            delta=abs(luma(read(plate(view,trial)).crop(rect))-base)
            print(view,trial,'absolute luma change mean, P95, P99, percent over ten',
                  np.round([np.mean(delta),*np.percentile(delta,[95,99]),100*np.mean(delta>10)],3))


def stem():
    # The longest straight of the 1. This band misses the serifs and zero.
    # Measure only the relative movement under the locked oblique camera.
    yy=np.arange(172,546)
    for trial in SERIES['one']:
        y=luma(read(plate('one',trial)))[yy,382:538]
        ink=y>106
        lengths=ink.sum(axis=1)
        assert np.all((lengths>19)&(lengths<62))
        assert not np.any(ink[:,0]|ink[:,-1])
        left=382+ink.argmax(axis=1)
        right=537-ink[:,::-1].argmax(axis=1)
        assert np.array_equal(right-left+1,lengths)
        mid=(left+right)*.5
        if trial=='control':
            initial=mid
        shift=mid-initial
        centre=np.median(shift[(yy>=330)&(yy<370)])
        print(trial,'stroke movement in pixels. Middle, min, max and median width',
              np.round([centre,shift.min(),shift.max(),np.median(lengths)],2))


def reflection():
    # Both patches miss the 40, the lozenge and the divisions. The first
    # crosses the boundary of the warm reflection and the second is in blue.
    for view,regions,trials in [
            ('glance',((360,537,485,640),(60,537,185,640)),('strip','polish','precision')),
            ('patch',((529,253,640,309),),('flinque','polish'))]:
        for trial in trials:
            image=read(PRIMARY/'flinque.webp' if trial=='flinque' else plate(view,trial))
            for region in regions:
                y=luma(image.crop(region))
                gradient=np.abs(y[:,4:]-y[:,:-4])
                print(view,trial,region,'luma median, SD, four-pixel change P95',
                      np.round([np.median(y),np.std(y),np.percentile(gradient,95)],2))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true',help='Encode fresh local renders into the study.')
    if parser.parse_args().record:
        record()
    verify()
    reading()
    lip()
    changes()
    stem()
    reflection()
