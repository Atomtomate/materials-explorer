"""Numerical checks of flat incidence, ray conservation and map sampling."""
from argparse import ArgumentParser
from pathlib import Path
import json
from time import monotonic
from math import sin,cos,radians,sqrt
import numpy as np
from PIL import Image
from . import photons as P
from .. import vault
from ..water import module as water


def check():
    for elevation in [8.2,37.,90.]:
        c = radians(elevation)
        (dx,dy),weight = P.refract((cos(c),0.,sin(c)),(0.,0.),water.IOR)
        assert abs(dx-cos(c)/sqrt(water.IOR**2-cos(c)**2))<1e-7
        assert abs(dy)<1e-8
        if elevation==90:
            assert abs(1.-((water.IOR-1)/(water.IOR+1))**2-weight)<1e-8
    test = np.zeros((31,37))
    P.splat(test,np.array([P.X0+5.,P.X0+7.82]),np.array([P.Y0+6.,P.Y0+6.01]),
            np.array([3.,4.]),1.)
    assert abs(test.sum()-7.)<1e-9 and abs(P.smooth(test).sum()-7.)<1e-9


def intensity(dest,mood,suffix,seed,n,little=P.RIPPLES,large=water.SWELL,shelf=water):
    t = monotonic()
    a,e,_,diameter,_ = vault.KEY[mood]
    key = dict(azimuth=a,elevation=e,angle=diameter)
    data,report = P.solve(key,large+little,shelf.STAIRS,shelf.SKEW,water.IOR,sub=n,seed=seed,
                          layout=P.footprint(shelf))
    assert np.isfinite(data).all() and (data>=0.).all()
    for layer in report['levels']:
        assert abs(layer['mean']-1.)<1.e-6
    frame = np.zeros(data.shape[1:],'f')
    for mask,layer in zip(P.masks(shelf.STAIRS,shelf.SKEW,layout=P.footprint(shelf)),data):
        frame[mask]=layer[mask]
    path = dest/(mood+'-'+suffix)
    # Diagnostic image. Middle grey is the mean of each stair. Values from
    # zero through a gain of four are shown with square-root compression.
    Image.fromarray((127.5*np.minimum(2.,np.sqrt(frame[::-1]))).astype('uint8')).save(path.with_suffix('.png'))
    report.update(key=key,stairs=shelf.STAIRS,skew=shelf.SKEW,layout=P.footprint(shelf),waves=list(large+little),time_s=round(monotonic()-t,3))
    path.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(path.name,report['rays'],report['time_s'],[(round(row['prior'],3),round(row['rms'],3),
        round(float(row['percentiles'][4]),3)) for row in report['levels']],flush=True)
    return data


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--sub',type=int,default=3)
    parser.add_argument('--modes',nargs='+',choices=vault.KEY,default=['day','dawn'])
    flight=parser.add_mutually_exclusive_group()
    flight.add_argument('--shoal',action='store_true')
    flight.add_argument('--turned',action='store_true')
    P.spectrum(parser)
    args = parser.parse_args()
    shelf = water
    if args.shoal:
        from ..water import shoal as shelf
    if args.turned:
        from ..water import turned as shelf
    small = P.PROFILES[args.spectrum]
    args.dest.mkdir(exist_ok=True,parents=True)
    check()
    stats = {}
    for mood in args.modes:
        plain = intensity(args.dest,mood,'flat',609,args.sub,little=(),large=(),shelf=shelf)
        broad = intensity(args.dest,mood,'swell',609,args.sub,little=(),shelf=shelf)
        first = intensity(args.dest,mood,args.spectrum,609,args.sub,little=small,shelf=shelf)
        again = intensity(args.dest,mood,'again',907,args.sub,little=small,shelf=shelf)
        rows = []
        for j,mask in enumerate(P.masks(shelf.STAIRS,shelf.SKEW,layout=P.footprint(shelf))):
            x,y = first[j][mask],again[j][mask]
            rows.append(dict(flatRms=float(plain[j][mask].std()),broadRms=float(broad[j][mask].std()),
                             fineRms=float(x.std()),secondRms=float(y.std()),
                             meanAbs=float(np.abs(x-y).mean()),corr=float(np.corrcoef(x,y)[0,1])))
        stats[mood] = rows
        print(mood,'repeated correlations',[round(row['corr'],4) for row in rows])
    (args.dest/'accuracy.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
