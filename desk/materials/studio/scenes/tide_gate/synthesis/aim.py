"""Read the completed model-12 proof and the earlier accepted print without overwriting either.

Run from Studio with Python -B -m scenes.tide_gate.synthesis.aim on the original cache.
"""
import json
from pathlib import Path
import numpy as np
from ..glass.aim12 import audit as a
from ..glass.blind9 import measure as old


def inspect():
    report = a.geometric()
    report['crop'] = a.observation()
    report['reader'] = a.digest(Path(a.__file__))
    assert report == a.read(a.LAB / 'proof.json')
    assert report['legacyReturnMaskUnchanged']
    tests = a.read(a.LAB / 'paths.json')['dawn']['tests']
    survey = {}
    for trial in ('1280/8', '1280/12', '1024/8'):
        model = tests[trial]
        high, low = (model['byAzimuth'][az] for az in ('22.5', '21.0'))
        assert low['installed']['meridianBlocked'] == high['installed']['meridianBlocked'] == 0
        survey[trial] = dict(rays=low['allRays'], angles=low['angleDeg'],
             clear=[d['installed']['visibleFraction'] for d in (high, low)],
             relative=low['installed']['response']/high['installed']['response'])
    folder = old.PRIVATE / 'paired'
    frame = old.receipt('dawn', 'paired')
    assert frame['clip'][:2] == [60, 0]
    before = old.display(folder / 'dawn.png') @ old.Y
    linear = old.exr(folder / 'dawn.exr', old.W, old.H) @ old.Y
    uv = np.array(a.read(a.LAB / 'regions.json')['returnPixels'])
    x, y = uv.T
    rows = np.array(report['crop']['returnFace']['byPixel'])
    assert np.array_equal(rows[:, :2], uv)
    views = {}
    for name, raw, codes in [('paired9', linear[y, x-60], before[y, x-60]),
                              ('mounted12', rows[:, 2], rows[:, 4])]:
        views[name] = dict(display=codes.tolist(), raw=raw.tolist(), median=float(np.median(raw)),
            peak=float(np.max(raw)), clipped=int((codes > 254.999).sum()),
            centres=uv[codes > 220].tolist())
    matched = set(map(tuple, views['paired9']['centres'])) & set(map(tuple, views['mounted12']['centres']))
    return {'receipt': report['crop']['receipt'], 'prior': a.digest(folder/'dawn.json'),
            'sites': uv.tolist(), 'shared': len(matched), 'views': views, 'tests': survey,
            'surround': {k: report['crop']['neighbours'][k] for k in ('count', 'above220', 'rawAbove2')}}


if __name__ == '__main__':
    print(json.dumps(inspect(), indent=2))
