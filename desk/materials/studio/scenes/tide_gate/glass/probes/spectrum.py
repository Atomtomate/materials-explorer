"""Direct first-pass spectrum at the smooth crown's pole. No Blender dependencies."""
import argparse
from hashlib import md5
import json
from pathlib import Path
import numpy as np
from .grades import DATA, predicted
from ..optics import A, B, F, N, coating, interface

# Selected rows in SCHOTT's three catalog tables. Internal transmission, 25 mm.
WL = [380,390,400,405,420,436,460,500,546,580,620,660,700]
TAU = {
    'b': [.983,.989,.992,.993,.993,.992,.993,.994,.996,.995,.994,.994,.996],
    'f': [.120,.390,.600,.670,.810,.870,.920,.953,.978,.984,.981,.981,.985],
    'l': [.814,.878,.916,.928,.952,.964,.976,.989,.993,.992,.992,.993,.994],
}
LINES = [404.7,435.8,480.,486.1,546.1,587.6,632.8,656.3,706.5,852.1]
INDICES = {
    'b': [1.53024,1.52668,1.52283,1.52238,1.51872,1.51680,1.51509,1.51432,1.51289,1.50980],
    'f': [1.84235,1.82533,1.80841,1.80651,1.79192,1.78472,1.77860,1.77596,1.77119,1.76182],
    'l': [1.81657,1.80882,1.80056,1.79960,1.79195,1.78800,1.78454,1.78301,1.78019,1.77434],
}
CHECK = {
    'CIE_xyz_1931_2deg.csv':'17cca777db64b17170f06f67ce9d3ab7',
    'CIE_std_illum_D65.csv':'03d4eb9b837c60671627c946fb534deb',
    'CIE_std_illum_A_1nm.csv':'ed0e4effb55d82b950c0912b6278a9d1'
}


def observer(folder,wl):
    tables = []
    for name,value in CHECK.items():
        path = folder / name
        assert md5(path.read_bytes(),usedforsecurity=False).hexdigest()==value
        a = np.loadtxt(path,delimiter=',')
        b = a[(a[:,0]>=wl.min())&(a[:,0]<=wl.max())]
        assert np.array_equal(wl,b[:,0])
        tables.append(b[:,1:])
    xyz,d65,a = tables
    return {'D65':xyz*d65,'A':xyz*a}


def lab(ratio):
    f = np.where(ratio>(6/29)**3,np.cbrt(ratio),841/108*ratio+4/29)
    return np.array([116*f[1]-16,500*(f[0]-f[1]),200*(f[1]-f[2])])


def white(ref,T):
    ratio = (ref*T[:,None]).sum(axis=0)/ref.sum(axis=0)
    color = lab(ratio)
    # Use the same illuminant as the unfiltered white reference. Equal-Y
    # distance expresses a colour cast after removing scalar dimming.
    cast = lab(ratio/ratio[1])
    return dict(transmissionY=ratio[1],Lab=color.tolist(),
                deltaE76=float(np.linalg.norm(color-[100,0,0])),
                equalYCast=float(np.linalg.norm(cast-[100,0,0])))


def film_power(wl,f,s):
    """Air ↔ coating ↔ 1.52. Reciprocity allows the same test from glass."""
    if not f:
        return np.broadcast_to(np.square(interface(1,N,s)),(len(wl),2))
    a = np.array(interface(1,f,s))
    b = np.array(interface(f,N,s/f))
    d = 550/(4*f)
    phase = np.exp(4j*np.pi*f*d*np.sqrt(1-(s/f)**2)/wl[:,None])
    return abs((a+b*phase)/(1+a*b*phase))**2


def windows(wl,observer):
    """Smooth patch and one extra internal round trip. No bulk absorption."""
    test = np.array([450.,550.,650.])
    assert np.allclose(film_power(test,F,.5).mean(axis=1),[coating(30,w) for w in test])
    y = observer[:,1]/observer[:,1].sum()
    result = {}
    for label,outer,inner in [('bare',0,0),('original',F,0),('both',F,F),('low',1.23,1.23)]:
        values = {}
        for b in (0.,.135,.164,.3):
            # b is a ray offset, not the camera orbit. A window on either
            # face is assumed locally present for this material-only check.
            first = film_power(wl,outer,b/A)
            second = film_power(wl,inner,b/B)
            beam = (1-first)*(1-second)
            echo = beam*first*second
            values[str(round(1000*b))] = dict(
                R550=first[wl==550].mean(),firstY=y@first.mean(axis=1),
                throughY=y@beam.mean(axis=1),extraRoundTripY=y@echo.mean(axis=1))
        result[label] = values
    return result


def spectra(folder):
    wl = np.arange(380,781)
    observers = observer(folder,wl)
    results = predicted()
    for key,(name,nd,vd,ne,tau) in DATA.items():
        assert tuple(TAU[key][WL.index(w)] for w in (620,546,460)) == tau
        assert ne==INDICES[key][4] and nd==INDICES[key][5]
        n = np.interp(wl,LINES,INDICES[key])
        alpha = np.interp(wl,WL,-np.log(TAU[key])/.025)
        reflectance = ((1-n)/(1+n))**2
        for lamp,ref in observers.items():
            report = {}
            for walls in (1,2):
                bulk = np.exp(-.016*walls*alpha)
                surface = (1-reflectance)**(2*walls)
                values = {k:white(ref,t) for k,t in
                          [('bulk',bulk),('interfaces',surface),('firstBeam',bulk*surface)]}
                # Restrict to the shared catalog band. This sensitivity check
                # is not an uncertainty bound on glass manufacturing.
                covered = (wl>=405)&(wl<=700)
                check = white(ref[covered],(bulk*surface)[covered])
                values['bandCheckDeltaE76'] = float(np.linalg.norm(
                    np.subtract(check['Lab'],values['firstBeam']['Lab'])))
                report[str(walls)] = values
            results[name][lamp] = report
    return dict(cie=CHECK,intervalNm=[380,780,1],wavelengthsRGB=[620,546,460],
                glass=results,coatingsD65=windows(wl,observers['D65']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tables',type=Path)
    parser.add_argument('dest',type=Path)
    args = parser.parse_args()
    data = spectra(args.tables)
    args.dest.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    for name,val in data['glass'].items():
        for lamp in ('D65','A'):
            for walls,case in val[lamp].items():
                print(name,lamp,walls,'Y, cast, total DE76',
                      ' '.join(f"{key} {case[key]['transmissionY']:.4f} "
                               f"{case[key]['equalYCast']:.3f} {case[key]['deltaE76']:.3f}"
                               for key in ('bulk','interfaces','firstBeam')),
                      'band shift',round(case['bandCheckDeltaE76'],4))
