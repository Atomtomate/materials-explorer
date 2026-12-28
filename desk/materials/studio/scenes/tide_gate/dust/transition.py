"""Meter changes at matched framing, before display conversion. No Blender run."""
import argparse
import csv
from pathlib import Path
from statistics import median

import numpy as np

from .denoise import Denoiser
from .measure import CACHE, ROOT, digest, dump, load, validate, KEYS

DST = CACHE/'resolution'
LEFT,TOP,RIGHT,BOTTOM = BOX = (224,16,688,352)
CONTRAST, SIGNAL = .010,.025
SEEDS = (173,881)
JOINT = CACHE.parent/'joint'/'hatch-3'/'survey.json'


def reconcile(info):
    j = load(JOINT)
    assert info['module']==j['source']['dust/module.py'] and j['width']==info['width']*2
    old = {r['id'] for r in info['clumps'] if r['sun']}
    new = {r['id'] for r in j['clumps'] if r['sun']}
    assert len(old)==j['priorAngle']['centre']['open'] and len(new)==j['dawn']['centre']['open']
    summary = dict(sha256=digest(JOINT),module=j['source']['dust/module.py'],
                   expose=j['source']['expose.py'],device=j['device'],common=sorted(old&new),
                   lost=sorted(old-new),gained=sorted(new-old),xy203=j['clumps'][203]['xy'])
    for k in ('priorAngle','dawn'):
        d = j[k]
        summary[k] = {key:d[key] for key in ('centre','samples','diameter','anyPart','sunlit','full','otherBlockers')}
        summary[k]['203'] = next(p for p in d['byFleck'] if p['index']==203)
        summary[k]['cabinet'] = sum(p['cabinet'] for p in d['byFleck'])
        summary[k]['clear'] = sum(p['clear'] for p in d['byFleck'])
    summary['shut'] = j['shut']
    frames = JOINT.with_name('measure.json')
    fibres = JOINT.with_name('fibres.csv')
    m = load(frames)
    assert m['source']==j['source'] and m['size']==[j['width'],j['height']]
    summary['integrated'] = dict(measure=digest(frames),fibres=digest(fibres),size=m['size'],
         seeds=[m['frames'][tag]['seed'] for tag in ('field','repeat')],samples=m['samples'],
         energy=m['sun']['energy'],disks=m['disks'],strips=m['strips'])
    for path,closed,label in [(ROOT/'witnesses.csv','shut','isolated19'),(fibres,'closed','integrated19')]:
        with path.open(encoding='utf8') as f:
            data = list(csv.DictReader(f))
        shared = [r for r in data if int(r['id']) in old&new]
        assert len(shared)==len(old&new)
        rel = [1-float(r[closed])/float(r['open']) for r in shared]
        summary[label] = dict(n=len(shared),medianFractionLost=median(rel),positive=sum(x>0 for x in rel),
                              witnesses=[r for r in data if int(r['id']) in (132,203)])
    return summary


def cohort(p):
    if p['sun']:
        return 'full' if p['rim']==12 else 'partial'
    return 'rim' if p['rim'] else 'shadow'


def patches(info):
    points = []
    pos = np.array([s['xy'] for s in info['clumps']])
    def local(index,group,x,y):
        return dict(id=index,group=group,x=x-LEFT,y=y-TOP)
    for s in info['clumps']:
        if s['visible']:
            points.append(local(s['id'],cohort(s),*s['xy']))
    # Fixed grid inside the backboard silhouette. No centre within 7 px.
    for y in range(112,227,9):
        for x in range(280,631,9):
            if np.min(np.hypot(pos[:,0]-x,pos[:,1]-y))>7:
                points.append(local(-len(points),'blank',x,y))
    return points


def blocks(rgb,shift=(0,0)):
    # Move the bin origin, never the material. Trim the unmatched trailing row or column.
    dx,dy = shift
    h,w,_ = rgb.shape
    a = rgb[dy:h-dy,dx:w-dx]
    return a.reshape(a.shape[0]//2,2,a.shape[1]//2,2,3).mean(axis=(1,3))


def meter(rgb,points,k,shift):
    y = rgb @ np.array([.2126,.7152,.0722])
    samples = []
    for p in points:
        x0,y0 = (p['x']-shift[0]/2)*k,(p['y']-shift[1]/2)*k
        r = max(6,int(np.ceil(2.25*k))+1)
        ix,iy = int(x0),int(y0)
        q,t = slice(iy-r,iy+r+1),slice(ix-r,ix+r+1)
        yy,xx = np.mgrid[q,t]+.5
        d2 = (xx-x0)**2 + (yy-y0)**2
        a = y[q,t]
        assert a.shape==d2.shape
        # First test asks what can be seen locally in ONE frame. Fixed pixel footprint.
        kernel = np.exp(-d2/(2*.69**2))
        core = np.sum(a*kernel)/np.sum(kernel)
        background = a[(d2>=2.5**2)&(d2<=4.2**2)].mean()
        # Second test integrates over a fixed angular footprint (720-wide pixel units).
        total = a[d2<=(2.25*k)**2].sum()/(k*k)
        samples.append((core-background,total))
    return np.array(samples)


def exposures(points,fields,air,k,shift):
    raw = np.array([meter(a,points,k,shift) for a in fields])
    empty = np.array([meter(a,points,k,shift) for a in air])
    contrast,absent = raw[:,:,0],empty[:,:,0]
    change = raw[:,:,1]-empty[:,:,1]
    result = {}
    groups = np.array([p['group'] for p in points])
    for name in ['direct','full','partial','rim','shadow','blank']:
        active = np.isin(groups,('full','partial')) if name=='direct' else groups==name
        c,a,v = contrast[:,active],absent[:,active],change[:,active]
        hits = (c>CONTRAST).sum(axis=0)
        result[name] = dict(n=int(active.sum()),seenBoth=int((hits==2).sum()),
                            seenOnce=int((hits==1).sum()),pairedBoth=int((v.min(axis=0)>SIGNAL).sum()),
                            noLintAny=int((a.max(axis=0)>CONTRAST).sum()),
                            noLintBoth=int((a.min(axis=0)>CONTRAST).sum()),
                            contrastP10_50_90=np.percentile(c.mean(axis=0),[10,50,90]).tolist(),
                            medianChange=float(np.median(v)),
                            medianAbsSeedDelta=float(np.median(np.abs(c[0]-c[1]))),
                            maxNull=float(a.max()))
    rows = []
    for i,p in enumerate(points):
        rows.append(dict(id=p['id'],group=p['group'],contrast173=contrast[0,i],contrast881=contrast[1,i],
                         absent173=absent[0,i],absent881=absent[1,i],paired173=change[0,i],paired881=change[1,i]))
    return result,rows


def _grain(fields,air):
    # Fixed rectangular portion of the lit aperture. Contains clumps and interstitial space.
    roi = np.s_[105-TOP:284-TOP,280-LEFT:639-LEFT]
    a,b = [(f-n)[roi] @ np.array([.2126,.7152,.0722]) for f,n in zip(fields,air)]
    result = {}
    for pixels in (1,4,12,24):
        h,w = a.shape
        def pool(x):
            return x[:h//pixels*pixels,:w//pixels*pixels].reshape(h//pixels,pixels,w//pixels,pixels).mean(axis=(1,3))
        x,y = pool(a),pool(b)
        s = (x+y)*.5
        # Cross-seed covariance discounts seed-specific noise.
        cov = float(((x-x.mean())*(y-y.mean())).mean())
        result[str(pixels)] = dict(mean=float(s.mean()),p999=float(np.percentile(s,99.9)),
                                  sharedRMS=np.sqrt(max(0,cov)),max=float(s.max()))
    return result


def collect(mode,save):
    info = load(CACHE/'survey.json')
    points = patches(info)
    records,ys = validate(CACHE/'plates',KEYS[:8],info)
    def base(tag):
        return np.load(CACHE/'plates'/(tag+'.npy'))[TOP:BOTTOM,LEFT:RIGHT].copy()
    f = [base(t) for t in ('field','repeat')]
    air = [base(t) for t in ('air','repeat-air')]
    den = Denoiser()
    result = dict(module=info['module'],study=digest(ROOT/'study.py'),joint=reconcile(info),
                  denoiser=den.version,visibleContrast=CONTRAST,pairedFloor=SIGNAL,
                  box=BOX,frames={},scores={},grain={},source={})
    for name in ('resolution.py','transition.py','treatment.py','denoise.py'):
        result['source'][name] = digest(ROOT/name)
    def fresh(tag):
        items = []
        for seed in SEEDS:
            label = tag+'-'+str(seed)
            meta = load(DST/(label+'.json'))
            assert meta['module']==info['module'] and meta['base']==result['study']
            assert meta['runner']==digest(ROOT/'resolution.py') and meta['layout']==727
            assert meta['seed']==seed and meta['device']==info['adapter'] and tuple(meta['box'])==BOX
            assert meta['scale']**2*meta['samples']==128
            if tag in ('tuft','fibre'):
                assert meta['treatment']==digest(ROOT/'treatment.py')
            path = DST/(label+'.npy')
            assert meta['linear']==digest(path)
            a = np.load(path)
            assert np.isfinite(a).all()
            items.append(a)
            result['frames'][label] = meta
        return items
    rows = []
    def evaluate(key,lit,null,k=1,shift=(0,0)):
        result['scores'][key],r = exposures(points,lit,null,k,shift)
        rows.extend(dict(view=key,**item) for item in r if item['id']>=0)
        if k==1 and shift==(0,0):
            result['grain'][key] = _grain(lit,null)
        group = result['scores'][key]
        print(key,[(label,d['n'],d['seenBoth'],d['seenOnce'],d['pairedBoth'],d['noLintAny'])
                   for label,d in group.items()])
    evaluate('native',f,air)
    evaluate('half',[blocks(a) for a in f],[blocks(a) for a in air],.5)
    nf,na = [[den(a) for a in pair] for pair in (f,air)]
    np.save(DST/'native-oidn.npy',nf[0])
    evaluate('native-oidn',nf,na)
    if mode!='base':
        high,ha = fresh('double'),fresh('double-air')
        evaluate('double',high,ha,2)
        low,la = [[blocks(a) for a in pair] for pair in (high,ha)]
        np.save(DST/'reduced.npy',low[0])
        evaluate('reduced',low,la)
        for offset in ((1,0),(0,1),(1,1)):
            evaluate('phase'+''.join(map(str,offset)),[blocks(a,offset) for a in high],
                     [blocks(a,offset) for a in ha],1,offset)
        df,da = [[den(a) for a in pair] for pair in (high,ha)]
        evaluate('double-oidn',df,da,2)
        evaluate('oidn-before-reduction',[blocks(a) for a in df],[blocks(a) for a in da])
        evaluate('oidn-after-reduction',[den(a) for a in low],[den(a) for a in la])
        np.save(DST/'oidn-before-reduction.npy',blocks(df[0]))
    if mode=='all':
        for name in ('tuft','fibre'):
            rgb = fresh(name)
            evaluate(name,rgb,air)
            evaluate(name+'-half',[blocks(a) for a in rgb],[blocks(a) for a in air],.5)
            evaluate(name+'-oidn',[den(a) for a in rgb],na)
    den.close()
    dst = ROOT if save else DST
    dump(dst/'transition.json',result)
    with (dst/'transition.csv').open('w',encoding='utf8',newline='') as h:
        w = csv.DictWriter(h,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in row.items()})


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('mode',choices=('base','double','all'))
    args.add_argument('--collect',action='store_true')
    ns = args.parse_args()
    assert ns.mode=='all' or not ns.collect
    collect(ns.mode,ns.collect)
