"""Read the host's map statistics and check the flat water limit separately."""
from hashlib import sha256
import json
from math import cos, radians, sin, sqrt, tau
from pathlib import Path
import sys

from transfer import literal


def flat(altitude, diameter, index, rings=32):
    """Mean unpolarised power transmission, uniform solid angle on the solar disc.

    Match the solver's per-ray normalization to a horizontal receiving plane.
    No extinction, occluders, return paths, or camera response enter this limit.
    """
    el = radians(altitude)
    radius = radians(diameter/2)
    assert el > radius and index > 1
    total = 0.
    for i in range(rings):
        z = 1 - (1-cos(radius))*(i+.5)/rings
        rho = sqrt(1-z*z)
        for j in range(2*rings):
            c = sin(el)*z + cos(el)*rho*cos(tau*j/(2*rings))
            t = sqrt(index*index-1+c*c)
            rs = (c-t)/(c+t)
            rp = (index*index*c-t)/(index*index*c+t)
            total += 1-(rs*rs+rp*rp)/2
    return total/(2*rings*rings)


def measure(folder):
    digests = {}

    def fetch(tag):
        data = (folder/(tag+'.json')).read_bytes()
        digests[tag] = sha256(data).hexdigest()
        return json.loads(data)

    accuracy = fetch('accuracy')
    index = literal('water/module.py', 'IOR')
    result = dict(ior=index, receipts=digests)
    for mood in ('day','dawn'):
        d = {k:fetch(mood+'-'+k) for k in ('flat','swell','fine','again')}
        source = d['fine']
        for k,r in d.items():
            for attr in ('key','step_m','sub','rays'):
                assert r[attr] == source[attr]
            assert r['seed'] == (907 if k=='again' else 609)
            for s,(_,depth) in zip(r['levels'], literal('water/module.py','STAIRS'), strict=True):
                assert s['depth'] == depth and abs(s['mean']-1)<1e-6
        assert d['flat']['waves']==[]
        assert d['swell']['waves']==source['waves'][:len(d['swell']['waves'])]
        assert source['waves']==d['again']['waves']
        key = source['key']
        limit = flat(key['elevation'], key['angle'], index)
        assert abs(limit-flat(key['elevation'],key['angle'],index,64)) < 1e-8
        rows = []
        for i,r in enumerate(accuracy[mood]):
            for tag,keyRms in zip(d,('flatRms','broadRms','fineRms','secondRms')):
                assert abs(d[tag]['levels'][i]['rms']-r[keyRms]) < 1e-6
            f = source['levels'][i]
            rows.append(dict(depth=f['depth'],flatMean=d['flat']['levels'][i]['prior'],
                             fineMean=f['prior'],fineP95=f['percentiles'][3],**r))
        result[mood] = dict(key=key, flatLimit=limit, cells_m=source['step_m'],
                            rays=source['rays'], sub=source['sub'], levels=rows)
    return result


if __name__ == '__main__':
    if len(sys.argv)>1:
        print(json.dumps(measure(Path(sys.argv[1])), indent=2))
    else:
        saved = json.loads(Path(__file__).with_name('ripples.json').read_text(encoding='utf-8-sig'))
        for mood in ('day','dawn'):
            m=saved[mood]
            key=m['key']
            limit=flat(key['elevation'], key['angle'], saved['ior'])
            assert abs(limit-m['flatLimit']) < 1e-10
            print(mood, 'flat prediction', round(limit,7), 'largest mean difference',
                  '%.6g'%max(abs(v['flatMean']-limit) for v in m['levels']))
