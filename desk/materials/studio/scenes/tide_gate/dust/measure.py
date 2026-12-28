"""Meter the scene-linear camera images, then collect the display plates."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

import numpy as np
from PIL import Image


ROOT = Path(__file__).parent
CACHE = Path("D:/Constellate-render-cache/TideGate/dust")
KEYS = ('control','field','closed','air','closed-air','closed-clear','repeat','repeat-air','drum')


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def dump(path,d):
    path.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf8')


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def validate(folder,keys,info):
    records,ys = {},{}
    for k in keys:
        d = records[k] = load(folder/(k+'.json'))
        assert d['case']==k and d['module']==info['module']==digest(ROOT/'module.py')
        assert d['runner']==digest(ROOT/'study.py') and d['device']==info['adapter']
        assert d['linear']==digest(folder/(k+'.npy')) and d['image']==digest(folder/(k+'.png'))
        assert d['seed']==(881 if 'repeat' in k else 173)
        assert bool(d['sigma'])==(k not in ('control','closed-clear'))
        assert bool(d['motes'])==(k in ('field','repeat','closed','drum'))
        assert d['shut']==('closed' in k)
        assert k=='drum' or d['lens']==info['camera']
        assert d['sun']==info['sun'] and d['sky']==info['sky']
        assert d['width']==info['width'] and d['height']==info['height']
        a = np.load(folder/(k+'.npy'))
        assert a.shape==(d['height'],d['width'],3) and np.isfinite(a).all()
        ys[k] = a @ np.array([.2126,.7152,.0722])
    for key in ('blender','samples','width','height','module','runner'):
        assert len({d[key] for d in records.values()})==1
    return records,ys


def strips(ys,info):
    (x0,y0),(x1,y1) = info['strip']
    y,x = np.indices(ys['field'].shape,dtype=float)+.5
    scale = info['width']/720
    dy = y-y0-(x-x0)*(y1-y0)/(x1-x0)
    result = {}
    for label,offset in [('shaft',0),('above',-116)]:
        region = (x>x0)&(x<x1)&(np.abs(dy-offset*scale)<=9*scale)
        d = {k:float(v[region].mean()) for k,v in ys.items() if k!='drum'}
        d['pixels'] = int(region.sum())
        d['netOpen'] = d['air']-d['control']
        d['netShut'] = d['closed-air']-d['closed-clear']
        d['interaction'] = d['netOpen']-d['netShut']
        result[label] = d
    return result


def disks(ys,info):
    h,w = ys['field'].shape
    specs = info['clumps']
    pts = np.array([s['xy'] for s in specs])
    def away(x,y):
        return np.min((pts[:,0]-x)**2+(pts[:,1]-y)**2)>6**2
    def flux(x,y,a):
        i,j = int(y),int(x)
        l,t = slice(i-3,i+4),slice(j-3,j+4)
        yy,xx = np.mgrid[l,t]+.5
        mask = (yy-y)**2+(xx-x)**2<=2.25**2
        return float(a[l,t][mask].sum())
    changes = [ys['field']-ys['air'],ys['closed']-ys['closed-air'],
               ys['repeat']-ys['repeat-air']]
    records = []
    blanks = []
    for p in specs:
        x,y = p['xy']
        if not (p['visible'] and 4<x<w-4 and 4<y<h-4):
            continue
        if p['sun']:
            for dx,dy in ((0,-9),(0,9),(-9,0),(9,0)):
                if 4<x+dx<w-4 and 4<y+dy<h-4 and away(x+dx,y+dy):
                    blanks.extend(abs(flux(x+dx,y+dy,a)) for a in changes)
        nearest = float(np.partition(np.hypot(pts[:,0]-x,pts[:,1]-y),1)[1])
        records.append(dict(id=p['id'],x=x,y=y,nearestPx=nearest,
                            lengthMM=p['lengthMM'],widthMM=p['widthMM'],
                            areaPx=p['areaPx'],centreSun=int(p['sun']),rimHits=p['rim'],
                            **dict(zip(('open','shut','repeat'),[flux(x,y,a) for a in changes]))))
    direct = [p for p in records if p['centreSun']]
    floor = max(.025,float(np.percentile(blanks,99)))
    def stats(rows):
        if not rows:
            return dict(n=0)
        return dict(n=len(rows),medianOpen=median(p['open'] for p in rows),
                    medianShut=median(p['shut'] for p in rows),
                    medianRepeat=median(p['repeat'] for p in rows),
                    medianAbsoluteSeedDelta=median(abs(p['repeat']-p['open']) for p in rows),
                    both=sum(min(p['open'],p['repeat'])>floor for p in rows),
                    bothThenBelow=sum(min(p['open'],p['repeat'])>floor>=p['shut'] for p in rows),
                    onlyOne=sum((p['open']>floor)!=(p['repeat']>floor) for p in rows),
                    shut=sum(p['shut']>floor for p in rows))
    data = dict(threshold=floor,blankP99=float(np.percentile(blanks,99)),blankTests=len(blanks),
                allVisible=len(records),direct=stats(direct),
                isolated=stats([p for p in direct if p['nearestPx']>6]),
                thresholdCheck=[dict(limit=floor*k, both=sum(min(p['open'],p['repeat'])>floor*k
                                                               for p in direct)) for k in (.5,1,2)],
                large=stats([p for p in direct if p['areaPx']>=.5]),
                small=stats([p for p in direct if p['areaPx']<.5]),
                shadow=stats([p for p in records if not p['centreSun'] and not p['rimHits']]))
    return data,records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder')
    parser.add_argument('--collect',action='store_true')
    args = parser.parse_args()
    folder = (CACHE/args.folder).resolve()
    assert CACHE.resolve() in folder.parents
    info = load(CACHE/'survey.json')
    records,ys = validate(folder,KEYS,info)
    d,rows = disks(ys,info)
    clumps = info['clumps']
    def span(k):
        a = [r[k] for r in clumps]
        return [min(a),median(a),max(a)]
    counts = {k:sum(r[k] for r in clumps) for k in ('visible','sun','shut','day')}
    counts['all'] = len(clumps)
    reference = records['field']
    ledger = {k:reference[k] for k in ('width','height','samples','blender','device','module','runner','sun','sky','sigma','g')}
    ledger.update(builds=info['builds'],strips=info['strip'],Y=strips(ys,info),disks=d,
                  meter=digest(ROOT/'measure.py'),survey=digest(ROOT/'survey.py'),
                  lengthsMM=span('lengthMM'),widthsMM=span('widthMM'),lengthsAt1920=span('lengthAt1920'),
                  centreRays=counts)
    print(json.dumps(ledger,indent=2))
    if args.collect:
        plates = ROOT/'plates'
        plates.mkdir(exist_ok=True)
        for k,r in records.items():
            dest = plates/(k+'.webp')
            with Image.open(folder/(k+'.png')) as im:
                im.save(dest,lossless=True,method=5)
                with Image.open(dest) as out:
                    assert out.convert('RGB').tobytes()==im.convert('RGB').tobytes()
            r['plate'] = digest(dest)
        ledger['frames'] = {k:{p:d[p] for p in ('seed','shut','motes','sigma','plate','linear','elapsedWithQueue')}
                            for k,d in records.items()}
        dump(ROOT/'meter.json',ledger)
        dump(ROOT/'camera.json',dict(close=info['camera'],overview=records['drum']['lens'],
                                     pixels=[info['width'],info['height']]))
        with (ROOT/'witnesses.csv').open('w',encoding='utf8',newline='') as f:
            writer = csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
            writer.writeheader()
            for row in rows:
                writer.writerow({k:round(v,7) for k,v in row.items()})


if __name__ == '__main__':
    main()
