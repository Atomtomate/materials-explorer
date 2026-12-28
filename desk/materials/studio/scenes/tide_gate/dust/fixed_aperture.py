"""Compare the shutter pair through the same circular window on the 1440 and 720 gates.

Run with -m scenes.tide_gate.dust.fixed_aperture. NumPy only for the meter.
Each reduced cell covers four native pixel areas. Keep all signed light terms.
"""
import argparse
import csv
from math import pi
from pathlib import Path

import numpy as np

from .measure import ROOT, dump, digest, load

RADII = (2.25, 4.5)
GRIDS = (('native', 1, (0, 0)), ('00', 2, (0, 0)), ('10', 2, (1, 0)),
         ('01', 2, (0, 1)), ('11', 2, (1, 1)))
FLOOR = .025
GUARD = 16


def corner(x, y, r):
    """Oriented area inside a circle from the origin to a rectangle corner."""
    a, b = np.minimum(abs(x), r), np.minimum(abs(y), r)
    # Integrate min(b, sqrt(r²-t²)) from 0 to a in the first quadrant.
    cut = np.minimum(a, np.sqrt(np.maximum(0., r*r-b*b)))
    def arc(t):
        return .5*(t*np.sqrt(np.maximum(0., r*r-t*t)) + r*r*np.arcsin(t/r))
    return np.sign(x)*np.sign(y)*(cut*b + arc(a)-arc(cut))


def areas(x, y, r):
    """Exact unit-square intersections. x and y are cell boundaries relative to the centre."""
    a = corner(x, y, r)
    w = np.diff(np.diff(a, axis=-1), axis=-2)
    assert w.min() >= -1e-12 and w.max() <= 1+1e-12
    return np.clip(w, 0., 1.)


def reduce2(a, phase):
    """Shift the origin of 2×2 averaging. Trim unmatched edges only."""
    dx, dy = phase
    h, w, c = a.shape
    assert h%2 == w%2 == 0
    b = a[dy:h-dy, dx:w-dx]
    return b.reshape(b.shape[0]//2, 2, b.shape[1]//2, 2, c).mean(axis=(1,3))


def integrate(a, xy, radius, scale=1, phase=(0,0)):
    """Input is already at the stated scale. Coordinates and output areas stay native."""
    p = (np.asarray(xy)-phase)/scale
    r = radius/scale
    steps = np.arange(-int(np.ceil(r)), int(np.ceil(r))+2)
    ix = np.floor(p[:,0]).astype(int)[:,None,None] + steps[None,None,:]
    iy = np.floor(p[:,1]).astype(int)[:,None,None] + steps[None,:,None]
    assert ix.min() >= 0 and iy.min() >= 0 and ix.max() <= a.shape[1] and iy.max() <= a.shape[0]
    x, y = ix-p[:,0,None,None], iy-p[:,1,None,None]
    pixel = a[iy[:,:-1],ix[:,:,:-1]]
    w = areas(x,y,r)*scale**2
    exact = np.einsum('ijk,ijkd->id', w, pixel)
    # Historical binary pixel-centre selection, with no area multiplier.
    keep = (x[:,:,:-1]+.5)**2+(y[:,:-1]+.5)**2 <= r*r
    binary = np.einsum('ijk,ijkd->id', keep, pixel)
    return exact, binary, w.sum(axis=(1,2))


def points(survey, box):
    """Choose local controls by geometry alone. Integer-even translations preserve pixel phase."""
    sites = np.array([s['xy'] for s in survey['clumps']])
    direct = [s for s in survey['clumps'] if s['visible'] and s['sun']]
    assert len(direct)==31 and len(sites)==234
    shift = np.array(box[:2])
    lo, hi = shift+10, np.array(box[2:])-10
    offsets = [(18*i,18*j) for i in range(-3,4) for j in range(-3,4) if i or j]
    offsets.sort(key=lambda t: t[0]**2+t[1]**2)
    blanks = []
    matched = []
    for s in direct:
        p = np.array(s['xy'])
        distance = np.linalg.norm(sites-p,axis=1)
        matched.append(('direct',s['id'],p,float(np.partition(distance,1)[1])))
        for d in offsets:
            q = p+d
            if np.any(q<lo) or np.any(q>hi):
                continue
            sep = np.linalg.norm(sites-q,axis=1).min()
            if sep>GUARD and all(np.linalg.norm(q-b[2])>GUARD for b in blanks):
                blanks.append(('local',s['id'],q,float(sep)))
                break
        else:
            raise ValueError(f'No clear offset for {s["id"]}')
    # Same dark grid as the open comparison. Do not pool it with the local controls.
    grid = []
    for y in range(224,454,18):
        for x in range(560,1262,18):
            sep = np.linalg.norm(sites-(x,y),axis=1).min()
            if sep>14:
                grid.append(('grid',len(grid),np.array((x,y)),float(sep)))
    assert len(grid)==283
    meta = matched + blanks + grid
    return meta, np.array([s[2] for s in meta])-shift


def load_pair():
    from .fit_meter import BOX, COLOUR, GROUPS, OUT, PARENT, SURVEY, image
    old = load(ROOT/'fit_light.json')
    assert old['survey']==digest(PARENT/'survey.json')
    assert old['meter']==digest(ROOT/'fit_meter.py') and list(BOX)==old['box']
    for tag in ('shut','shut-air'):
        assert load(OUT/(tag+'.json'))['files']==old['frames'][tag]['files']
    # The EXR reader verifies the two input digests for every linear pass.
    def y(tag, group=''):
        return image(tag,group) @ COLOUR
    bright, empty = y('shut'), y('shut-air')
    names = ('withLint','noLint','Combined',*GROUPS)
    buf = np.empty((*bright.shape,len(names)), dtype=np.float64)
    buf[:,:,0], buf[:,:,1], buf[:,:,2] = bright, empty, bright-empty
    for i, g in enumerate(GROUPS,3):
        buf[:,:,i] = y('shut',g)-y('shut-air',g)
    return names, buf, points(SURVEY, BOX), old, OUT

def evidence(meta, names, v):
    signed = v[:,2]
    sums = dict(zip(names,map(float,v.sum(axis=0))))
    return dict(n=len(v), above=int((signed>FLOOR).sum()),
                misses=[s[1] for s,t in zip(meta,signed) if t<=FLOOR],
                naturalAbove=int((v[:,3]>FLOOR).sum()),
                median=float(np.median(signed)),
                minMargin=float(np.min(abs(signed-FLOOR))),
                totals=sums, powered=sum(sums[name] for name in names[4:]),
                naturalFraction=sums['Natural']/sums['Combined'],
                absolutePowered=float(abs(v[:,4:]).sum()),
                thresholds={str(t):int((signed>t).sum()) for t in (.020,.025,.030,.100)})


def nulls(meta, v):
    a = abs(v[:,2])
    return dict(n=len(a), above=int((a>FLOOR).sum()), p99=float(np.percentile(a,99)),
                maximum=float(a.max()), maxAnyPass=float(abs(v[:,2:]).max()),
                minSeparation=min(s[3] for s in meta))


def constant_test():
    """Uniform input has an independent answer from its area alone."""
    xy = np.array([[16.,16.],[17.5,23.5],[21.183,19.71],[18.75,16.125]])
    level = .125
    uniform = np.full((40,44,1),level)
    answers = {}
    for r in RADII:
        expected = level*pi*r*r
        errors = []
        for _,scale,phase in GRIDS:
            a = uniform if scale==1 else reduce2(uniform,phase)
            exact,_,_ = integrate(a,xy,r,scale,phase)
            errors.extend(abs(exact[:,0]-expected))
        assert max(errors)<1e-12
        answers[str(r)] = dict(level=level,expected=expected,tests=len(errors),
                               maxError=float(max(errors)))
    return answers


def collect():
    names, native, (meta,xy), old, out = load_pair()
    sample = meta[:31]
    close = np.array([s[3]>GUARD for s in sample])
    isolated = [s for s,c in zip(sample,close) if c]
    result = dict(script=digest(Path(__file__)),fitLight=digest(ROOT/'fit_light.json'),
                  survey=old['survey'],seed=1827,box=old['box'],signedFloor=FLOOR,
                  units='signed linear delta Y times native pixel area',
                  constant=constant_test(),radii={})
    table = []
    for grid,scale,phase in GRIDS:
        a = native if scale==1 else reduce2(native,phase)
        for r in RADII:
            v,b,areas0 = integrate(a,xy,r,scale,phase)
            residual = v[:,2]-v[:,3:].sum(axis=1)
            err = float(abs(areas0-pi*r*r).max())
            assert err < 1e-10 and abs(residual).max() < 1e-6
            record = dict(scale=scale,phase=phase,radiusOutput=r/scale,
                          areaError=err,maxClosure=float(abs(residual).max()),
                          direct=evidence(sample,names,v[:31]),
                          isolated=evidence(isolated,names,v[:31][close]),
                          local=nulls(meta[31:62],v[31:62]),grid=nulls(meta[62:],v[62:]),
                          binaryUnscaled=evidence(sample,names,b[:31]),
                          binaryNativeArea=evidence(sample,names,b[:31]*scale**2))
            if (grid,r) in (('native',2.25),('00',4.5)):
                k = 'native' if grid=='native' else 'angular720'
                prior = old['seed1827'][k]['direct']
                check = record['binaryUnscaled']
                assert check['above']==prior['above']
                err = max(abs(check['totals'][n]-prior['signed'][n]) for n in names[2:])
                assert err<1e-6
                record['maxHistoricalTotalError'] = err
            result['radii'].setdefault(str(r),{})[grid] = record
            for i,(kind,idx,p,sep) in enumerate(meta[:62]):
                row = dict(radiusNative=r,grid=grid,kind=kind,id=idx,x=p[0],y=p[1],nearest=sep,
                           area=areas0[i],binaryUnscaled=b[i,2],**dict(zip(names,v[i])),
                           powered=v[i,4:].sum(),closure=residual[i])
                table.append(row)
    return result,table,out


def run(publish):
    result,table,out = collect()
    dest = ROOT if publish else out
    dump(dest/'aperture.json',result)
    with (dest/'aperture.csv').open('w',encoding='utf8',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=table[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)
    for r,vals in result['radii'].items():
        for grid,row in vals.items():
            direct = row['direct']
            print(r,grid,direct['thresholds'],direct['misses'],
                  direct['totals']['Combined'],direct['naturalFraction'],
                  row['local']['maximum'],row['grid']['maximum'])


if __name__=='__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--collect',action='store_true',help='write the new tables in the topic folder')
    run(args.parse_args().collect)
