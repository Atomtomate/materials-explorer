"""Read the frozen hatch and the matched cropped light passes, with no display transform."""
import argparse
import csv
from pathlib import Path
import struct
import numpy as np

from .measure import ROOT, CACHE, digest, dump, load
from .transition import blocks, meter

PARENT = CACHE.parent/'joint'/'hatch-3'
OUT = CACHE/'fit'
BOX = (496,64,1344,656)
GROUPS = ('Natural','Star','Pilot','Cabin','Buoys','Beam','Near','Far','Watch')
SURVEY = load(PARENT/'survey.json')
SEEDS = (1827,948)
POINTS = [s for s in SURVEY['clumps'] if s['visible']]
COLOUR = np.array([.2126,.7152,.0722])
SEPARATIONS = np.array([min(np.linalg.norm(np.subtract(p['xy'],q['xy']))
                        for q in SURVEY['clumps'] if p['id']!=q['id']) for p in POINTS])


def exr(file):
    """Only Studio's uncompressed, 32-bit, single-part Linear scanlines."""
    raw = file.read_bytes()
    assert struct.unpack_from('<II',raw)==(20000630,2)
    header = {}
    i = 8
    while raw[i]:
        j = raw.index(0,i)
        name = raw[i:j].decode()
        i = raw.index(0,j+1)+1
        size, = struct.unpack_from('<I',raw,i)
        header[name] = raw[i+4:i+4+size]
        i += 4+size
    assert header['compression']==b'\0'
    fields = header['channels']
    ch = []
    pos = 0
    while fields[pos]:
        end = fields.index(0,pos)
        ch.append(fields[pos:end].decode())
        kind,_,x,y = struct.unpack_from('<iiii',fields,end+1)
        assert kind==2 and (x,y)==(1,1)
        pos = end+17
    x,y,x1,y1 = struct.unpack('<4i',header['dataWindow'])
    assert (x,y)==(0,0) and header['displayWindow']==header['dataWindow']
    w,h = x1+1,y1+1
    offsets = np.frombuffer(raw,'<u8',h,i+1)
    out = np.empty((h,w,3),np.float32)
    rgb = [ch.index('Linear.'+k) for k in 'RGB']
    rows = set()
    for ptr in offsets.tolist():
        row,n = struct.unpack_from('<ii',raw,ptr)
        assert 0<=row<h and n==w*len(ch)*4
        rows.add(row)
        values = np.frombuffer(raw,'<f4',w*len(ch),ptr+8).reshape(len(ch),w)
        out[row] = values[rgb].T
    assert len(rows)==h and np.isfinite(out).all()
    return out


def image(tag,group='',parent=False):
    base = PARENT if parent else OUT
    prefix = ('dawn-' if parent else '')+tag
    meta = load(base/(prefix+'.json'))
    f = base/(prefix+('-'+group if group else '')+'.exr')
    assert digest(f)==meta['files'][f.name]
    assert meta['source']==SURVEY['source'] and meta['camera']==SURVEY['camera']
    assert meta['lights']=={name:True for name in GROUPS[1:]}
    assert meta['seed']==(948 if 'repeat' in tag else 1827)
    assert meta['samples']==112 and meta['volumeBounces']==5 and meta['exposure']==1.75
    assert meta['size']==[1440,810] and meta['device']==SURVEY['device']
    assert meta['natural']==load(PARENT/'dawn-field.json')['natural']
    assert meta['parts']['dust']['shutter']==('closed' if tag.startswith(('shut','closed')) else 'open')
    assert meta['parts']['dust']['motes']==(0 if tag.endswith('air') else 234)
    a = exr(f)
    x,y,b,d = BOX
    if parent:
        assert a.shape==(810,1440,3)
        return a[y:d,x:b].copy()
    assert tuple(meta['fit']['box'])==BOX and meta['fit']['runner']==digest(ROOT/'fit_render.py')
    assert a.shape==(d-y,b-x,3)
    if tag.startswith('shut'):
        assert tuple(meta['lightgroups'])==GROUPS
    if tag.startswith('graded'):
        assert meta['fit']['variant']==digest(ROOT/'sorted_lint.py')
    return a


def category(p):
    return 'direct' if p['sun'] else 'edge' if p['rim'] else 'shade'


def locations():
    x,y,b,d = BOX
    pos = np.array([p['xy'] for p in SURVEY['clumps']])
    def away(px,py):
        return np.min(np.hypot(pos[:,0]-px,pos[:,1]-py))>6
    centres = [np.subtract(p['xy'],(x,y)) for p in POINTS]
    blanks = []
    for p in POINTS:
        if p['sun']:
            a,h = p['xy']
            blanks.extend((u-x,v-y) for u,v in ((a-9,h),(a,h+9),(a+9,h),(a,h-9)) if away(u,v))
    assert len(blanks)==111
    return np.array(centres+blanks)


def disks(a,scale=1):
    if scale==2:
        a = blocks(a)
    y = a@COLOUR
    result = []
    for u,v in locations()/scale:
        l,t = int(u)-3,int(v)-3
        assert t>=0 and l>=0 and t+7<=y.shape[0] and l+7<=y.shape[1]
        yy,xx = np.mgrid[t:t+7,l:l+7]+.5
        result.append(float(y[t:t+7,l:l+7][(xx-u)**2+(yy-v)**2<=2.25**2].sum()))
    return np.array(result)


def compare(a,b):
    e = np.abs(a.astype(np.float64)-b)
    rmse = lambda x: float(np.sqrt(np.mean(x.astype(np.float64)**2)))
    return dict(max=float(e.max()),p99=float(np.percentile(e,99)),rmse=rmse(e),
                fractionExact=float((e==0).mean()),
                minOnePixelRMSE=min(rmse(a[1:-1,1:-1]-np.roll(b,t,axis=k)[1:-1,1:-1])
                                    for k in (0,1) for t in (1,-1)))


def group_pair(repeat=False):
    identifier = 'shut-repeat' if repeat else 'shut'
    tags = (identifier,identifier+'-air')
    errors = {}
    results = {1:{},2:{}}
    for i,tag in enumerate(tags):
        combined = image(tag)
        full = image('closed'+('-air' if i else ''),parent=True)
        s = np.zeros_like(combined,dtype=np.float64)
        for group in ('Combined',*GROUPS):
            a = combined if group=='Combined' else image(tag,group)
            if group!='Combined':
                s += a
            for scale,buf in results.items():
                values = disks(a,scale)
                if i==0:
                    buf[group] = values
                    buf[group+'With'] = values.copy()
                else:
                    buf[group] -= values
                    buf[group+'Without'] = values.copy()
        errors[tag] = dict(rawRGB=compare(s,combined))
        if not repeat:
            errors[tag]['archive'] = compare(combined,full)
    return errors,results


def summary(buf,mask):
    total = buf['Combined'][mask].sum()
    assert total>.025
    gains = {g:float(buf[g][mask].sum()) for g in ('Combined',*GROUPS)}
    powered = sum(gains[k] for k in GROUPS[1:])
    lit = buf['Combined'][mask]
    return dict(centres=int(mask.sum()),above=int((lit>.025).sum()),negative=int((lit<0).sum()),
                withLint=float(buf['CombinedWith'][mask].sum()),noLint=float(buf['CombinedWithout'][mask].sum()),
                signed=gains,powered=powered,median=float(np.median(lit)),naturalFraction=gains['Natural']/total,
                poweredFraction=powered/total,closure=float(total-gains['Natural']-powered),
                naturalMedian=float(np.median(buf['Natural'][mask])),
                poweredMedian=float(np.median(sum(buf[g][mask] for g in GROUPS[1:]))))


def grouped(repeat):
    errors,scales = group_pair(repeat)
    ids = np.array([s['id'] for s in POINTS])
    groups = np.array([category(s) for s in POINTS])
    n = len(POINTS)
    joint = set(load(ROOT/'transition.json')['joint']['common'])
    result = dict(errors=errors)
    table = []
    for scale,buf in scales.items():
        name = 'native' if scale==1 else 'angular720'
        residual = buf['Combined']-sum(buf[g] for g in GROUPS)
        summary0 = dict(maxApertureError=float(abs(residual).max()))
        for key in ('Combined',*GROUPS):
            a = np.abs(buf[key][n:])
            summary0.setdefault('blank',{})[key] = dict(n=len(a),above=int((a>.025).sum()),
                                                       p99=float(np.percentile(a,99)),max=float(a.max()))
        direct = groups=='direct'
        for key,sel in [('direct',direct),('edge',groups=='edge'),('shade',groups=='shade'),
                        ('separated',direct&(SEPARATIONS>6*scale)),('common',np.isin(ids,list(joint)))]:
            summary0[key] = summary(buf,np.r_[sel,np.zeros(len(residual)-n,dtype=bool)])
        if not repeat:
            baseline = disks(image('closed',parent=True),scale)-disks(image('closed-air',parent=True),scale)
            d = baseline[:n][direct]-buf['Combined'][:n][direct]
            summary0['archive'] = dict(sum=float(baseline[:n][direct].sum()),above=int((baseline[:n][direct]>.025).sum()),
                                       maxAbsDiskDelta=float(abs(d).max()),medianAbsDiskDelta=float(np.median(abs(d))))
        result[name] = summary0
        for i,p in enumerate(POINTS):
            row = dict(id=p['id'],scale=name,group=category(p),nearest=float(SEPARATIONS[i]/scale))
            row.update({g:buf[g][i] for g in ('Combined',*GROUPS)})
            row.update(powered=sum(buf[g][i] for g in GROUPS[1:]),residual=residual[i])
            table.append(row)
    return result,table


def write_csv(path,rows):
    with path.open('w',encoding='utf8',newline='') as h:
        w = csv.DictWriter(h,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:'%.9g'%v if isinstance(v,float) else v for k,v in row.items()})


def run(collect=False,repeat=False):
    data = dict(box=BOX,meter=digest(Path(__file__)),runner=digest(ROOT/'fit_render.py'),
                survey=digest(PARENT/'survey.json'),device=SURVEY['device'])
    data['seed1827'],rows = grouped(False)
    if repeat:
        data['seed948'],more = grouped(True)
        rows = [dict(seed=seed,**r) for seed,lst in ((1827,rows),(948,more)) for r in lst]
    # Compare with the original 25° close-up in a 720-wide gate using the same disks.
    same = set(load(ROOT/'transition.json')['joint']['common'])
    with (ROOT/'witnesses.csv').open(encoding='utf8') as f:
        base = [float(r['shut']) for r in csv.DictReader(f) if int(r['id']) in same]
    assert len(base)==len(same)==19
    data['isolated19'] = dict(n=len(base),above=sum(v>.025 for v in base),median=float(np.median(base)),signed=sum(base))
    data['source'] = SURVEY['source']
    data['frames'] = {}
    for tag in (('shut','shut-air','shut-repeat','shut-repeat-air') if repeat else ('shut','shut-air')):
        m = load(OUT/(tag+'.json'))
        data['frames'][tag] = {k:m[k] for k in ('seed','samples','natural','lights','view','size','camera','volumeBounces',
                                                'clampIndirect','version','exposure','lightgroups','fit','files')}
    print(data['seed1827']['errors'])
    for k in ('native','angular720'):
        print(k,data['seed1827'][k]['direct'])
    dest = ROOT if collect else OUT
    dump(dest/'fit_light.json',data)
    write_csv(dest/'fit_light.csv',rows)


if __name__=='__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--collect',action='store_true')
    args.add_argument('--repeat',action='store_true')
    run(**vars(args.parse_args()))
