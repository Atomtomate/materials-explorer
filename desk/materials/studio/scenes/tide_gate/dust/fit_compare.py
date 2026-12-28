"""Identify the same integrated witnesses at each print size. No mapping to blind IDs."""
import argparse
from pathlib import Path
import numpy as np

from .denoise import Denoiser
from .fit_meter import BOX, OUT, PARENT, POINTS, ROOT, SEPARATIONS, SEEDS, SURVEY, blocks, category
from .fit_meter import compare, digest, disks, dump, image, load, COLOUR, write_csv
from .transition import CONTRAST, SIGNAL


def arms(crop=False):
    # The archived arm may only be used after the grouped/crop equivalence check.
    if not crop:
        agreement = load(ROOT/'fit_light.json')['seed1827']['errors']
        assert all(m['archive']['rmse']<.00001 and m['archive']['p99']<.00001
                   for m in agreement.values())
    original = [image(t,parent=not crop) for t in (('standard','standard-repeat') if crop else ('field','repeat'))]
    air = [image(t,parent=not crop) for t in ('air','repeat-air')]
    graded = [image(t) for t in ('graded','graded-repeat')]
    return dict(original=original,graded=graded,air=air)


def subset(point):
    if point['rim']==197 and point['sun']:
        return 'full'
    return 'partial' if point['sun'] else category(point)


def samples():
    x,y,_,_ = BOX
    points = [dict(id=p['id'],group=subset(p),x=p['xy'][0]-x,y=p['xy'][1]-y) for p in POINTS]
    pos = np.array([s['xy'] for s in SURVEY['clumps']])
    for h in range(224,454,18):
        for u in range(560,1262,18):
            if np.min(np.hypot(pos[:,0]-u,pos[:,1]-h))>14:
                points.append(dict(id=-len(points),group='blank',x=u-x,y=h-y))
    return points


def local_contrast(rgb,points,div):
    # The uppermost shaded anchor sits 5.78 quarter-size pixels from the border.
    # Bound the patch but keep the entire 4.2-pixel background annulus.
    im = rgb@COLOUR
    result = []
    for p in points:
        x,y = p['x']/div,p['y']/div
        assert min(x,y,im.shape[1]-x,im.shape[0]-y)>4.2
        h = slice(max(int(y)-6,0),min(int(y)+7,im.shape[0]))
        w = slice(max(int(x)-6,0),min(int(x)+7,im.shape[1]))
        yy,xx = np.mgrid[h,w]+.5
        d2 = (xx-x)**2+(yy-y)**2
        a = im[h,w]
        weight = np.exp(-d2/(2*.69**2))
        result.append(float((a*weight).sum()/weight.sum()-a[(d2>=2.5**2)&(d2<=4.2**2)].mean()))
    return np.array(result)


def evaluate(views):
    points = samples()
    groups = np.array([s['group'] for s in points])
    result = {}
    rows = []
    for div in (1,2,4):
        if div!=1:
            views = {k:[blocks(a) for a in v] for k,v in views.items()}
        contrast = {k:np.array([local_contrast(a,points,div) for a in v]) for k,v in views.items()}
        report = {}
        direct = np.isin(groups,('partial','full'))
        isolated = direct.copy()
        isolated[:len(POINTS)] &= SEPARATIONS>6*div
        for key in ('direct','separated','full','partial','edge','shade','blank'):
            sel = direct if key=='direct' else isolated if key=='separated' else groups==key
            entry = dict(n=int(sel.sum()))
            first = None
            for tag,a in contrast.items():
                values = a[:,sel]
                hits = (values>CONTRAST).sum(axis=0)
                entry[tag] = dict(both=int((hits==2).sum()),split=int((hits==1).sum()),
                                  meanContrastP10_50_90=np.percentile(values.mean(axis=0),[10,50,90]).tolist(),
                                  medianAbsDelta=float(np.median(abs(values[1]-values[0]))))
                if tag=='original':
                    first = hits==2
                if tag=='graded':
                    entry['gain'] = int(np.sum((hits==2)&~first))
                    entry['lost'] = int(np.sum((hits!=2)&first))
            report[key] = entry
        for i,p in enumerate(points):
            if p['id']>=0:
                row = dict(gate=1440//div,id=p['id'],group=p['group'])
                for tag,a in contrast.items():
                    row.update({tag+str(seed):float(a[j,i]) for j,seed in enumerate(SEEDS)})
                rows.append(row)
        result[str(1440//div)] = report
    return result,rows


def run(crop,collect):
    scenes = arms(crop)
    data = dict(program=digest(Path(__file__)),variant=digest(ROOT/'sorted_lint.py'),
                reader=digest(ROOT/'fit_meter.py'),baseline='crop' if crop else 'archive',
                source=load(PARENT/'survey.json')['source'],seeds=SEEDS,threshold=CONTRAST)
    data['records'] = {}
    for tag in ('graded','graded-repeat','standard','standard-repeat','air','repeat-air'):
        p = OUT/(tag+'.json') if crop or tag.startswith('graded') else PARENT/('dawn-'+tag.replace('standard-repeat','repeat').replace('standard','field')+'.json')
        f = load(p)
        data['records'][tag] = {k:f[k] for k in ('files','version','camera','device','seed','exposure','samples',
                                                  'natural','lights','volumeBounces','clampIndirect','lightgroups')}
        data['records'][tag]['fit'] = f.get('fit')
    data['raw'],rows = evaluate(scenes)
    if crop:
        archive = arms_from_archive()
        data['check'] = {name:[compare(a,b) for a,b in zip(scenes[name],old)] for name,old in archive.items()}
        same = dict(original=scenes['original'],graded=archive['original'],air=scenes['air'])
        data['archiveCheck'] = {gate:dict(sameCount=r['direct']['n']-r['direct']['gain']-r['direct']['lost'],
                                          n=r['direct']['n'],archiveOnly=r['direct']['gain'],cropOnly=r['direct']['lost'])
                                for gate,r in evaluate(same)[0].items()}
    den = Denoiser()
    data['denoiser'] = den.version
    clean = {k:[den(a) for a in v] for k,v in scenes.items()}
    den.close()
    data['clean'],second = evaluate(clean)
    for label,q in [('raw',data['raw']),('clean',data['clean'])]:
        print(label)
        for k,r in q.items():
            print(k,r['direct'],'nulls',r['blank']['air'])
    n = len(POINTS)
    mask = np.array([p['sun'] for p in POINTS])
    data['paired'] = {}
    for div in (1,2):
        report = {}
        for tag in ('original','graded'):
            delta = np.array([disks(a,div)-disks(b,div) for a,b in zip(scenes[tag],scenes['air'])])
            bright = delta[:,:n][:,mask]
            report[tag] = dict(n=int(mask.sum()),both=int((bright.min(axis=0)>SIGNAL).sum()),
                blankAbs99=float(np.percentile(abs(delta[:,n:]),99)),
                medians=np.median(bright,axis=1).tolist())
        data['paired'][str(1440//div)] = report
    dst = ROOT if collect else OUT
    dump(dst/'fit_open.json',data)
    write_csv(dst/'fit_open.csv',[dict(mode=k,**r) for k,lst in [('raw',rows),('clean',second)] for r in lst])


def arms_from_archive():
    return dict(original=[image(k,parent=True) for k in ('field','repeat')],
                air=[image(k,parent=True) for k in ('air','repeat-air')])


if __name__=='__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--crop',action='store_true')
    args.add_argument('--collect',action='store_true')
    run(**vars(args.parse_args()))
