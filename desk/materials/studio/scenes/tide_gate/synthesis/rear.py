"""Audit the completed model-9 globe after unblinding. No key required.

Run with Python -B -m scenes.tide_gate.synthesis.rear from Studio.
Uses the original laboratory on this workstation. Writes to stdout only.
"""
import json
import numpy as np
from ..glass.blind9 import measure as m
from ..glass.blind9 import seal


def inspect():
    seal.validate()
    masks = m.read(m.LAB / 'sites.json')
    reports = m.read(m.LAB / 'metrics.json')
    cases = ['clear', 'cool', 'octant', 'paired']
    assert set(cases) == set(m.RECIPES)
    inputs = {(h, c): m.receipt(h, c) for h in m.HOURS for c in cases}
    audit = m.audit(inputs, masks)
    for k in ('frames', 'sitesSha256', 'supplementSha256', 'portableSha256'):
        assert audit[k] == reports['validation'][k]
    regions = dict(m.decode(masks['rows']))
    data = {'measurements': m.digest(m.LAB / 'metrics.json'), 'sites': audit['sitesSha256'],
            'frames': audit['frames'], 'hours': {}}
    for hour in m.HOURS:
        group = data['hours'][hour] = {}
        for case in cases:
            folder = m.PRIVATE / case
            ref = reports['hours'][hour][case]
            assert m.digest(folder / (hour+'.json')) == ref['receipt']
            rgb = m.display(folder / (hour+'.png'))
            y = rgb @ m.Y
            region = lambda key: y[regions[key]]
            def difference(prefix=''):
                return float(region(prefix+'inner').mean() - region(prefix+'outer').mean())
            br = rgb[regions['blueBeyond']].mean(axis=0).tolist()
            local = region('eastReturn')
            row = group[case] = dict(receipt=ref['receipt'], png=inputs[hour, case]['files'][hour+'.png'],
                inside=float(region('inner').mean()), outside=float(region('outer').mean()),
                edge=difference(), arms=[difference(k+'.') for k in m.DIRECTIONS],
                rimRGB=br, rimBR=br[2]-br[0], glint=float(local.max()), extent=len(local))
            expected = [ref['edge']['riseY'], ref['display']['blueBeyond']['meanBR'],
                        ref['reflection']['eastReturn']['peak']]
            np.testing.assert_allclose([row['edge'], row['rimBR'], row['glint']], expected, rtol=0, atol=1e-8)
    return data


if __name__ == '__main__':
    print(json.dumps(inspect(), indent=2))
