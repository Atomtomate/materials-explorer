"""Bound cloud interception over the actual sunbed-2 launch envelopes.

From studio run python -B -m scenes.tide_gate.synthesis.clearance PATH_TO_JOINT.
The module reads the Blender study's bank data. It does not construct a scene.
"""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
import json
from math import radians
from pathlib import Path
import numpy as np
from ..sky import spire, tight
from ..sky.followup import cone


HERE = Path(__file__).resolve().parent
RADIUS = .35       # degrees, larger than the physical half-angle of .325
NORMAL = .351      # safety margin for checking the direction of the normal


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def prove(bank, bounds, azimuth, elevation):
    """Provide one separating plane per ellipsoid, using all eight origin corners."""
    axis, horizontal, vertical = cone.frame(azimuth, elevation)
    corners = np.array(list(product(*bounds)))
    angle = np.arange(720) * np.pi/360
    side = horizontal*np.cos(angle[:, None]) + vertical*np.sin(angle[:, None])
    normals = axis*np.sin(radians(NORMAL)) + side*np.cos(radians(NORMAL))
    assert np.min(normals @ axis) > np.sin(radians(RADIUS))
    # For any origin p in the box and direction d in the enlarged disc,
    # n.(p + t*d) >= min_corner n.corner, t >= 0. For a cloud centred on
    # c with diagonal radii A, the maximum n.x equals n.c + length(A*n).
    start = (corners @ normals.T).min(axis=0)
    indices, gaps = [], []
    for row in bank:
        radius = np.linalg.norm(normals*row[3:], axis=1)
        separation = start - normals @ row[:3] - radius
        best = int(separation.argmax())
        indices.append(best)
        gaps.append(float(separation[best]))
    assert min(gaps) > 0, 'No certificate for one or more billows'
    return dict(boundaryIndex=int(np.argmin(gaps)), minMetres=round(min(gaps), 7),
                halfDegreeIndices=indices)


def inspect(joint):
    bank = tight.ledge(spire.BANK)
    assert len(bank) == 42
    rows = []
    code = {}
    for trial in json.loads((HERE/'bearings.json').read_text())['results']:
        file = joint/'sunbed-2'/(trial['file']+'.json')
        assert digest(file) == trial['meta']
        receipt = json.loads(file.read_text(encoding='utf-8'))
        assert receipt['fit']['sky'] == 'ledge'
        assert sum(name.startswith('sky') for name in receipt['omitted']) == len(bank)
        for key in ('sky/module.py','sky/cumulus.py','sky/spire.py','sky/tight.py'):
            assert digest(HERE.parent/key) == receipt['source'][key]
            code[key] = receipt['source'][key]
        sun, shore = receipt['natural'], receipt['envelope']
        az, el = sun['azimuth'], sun['elevation']
        assert [az, el, sun['angle']] == [trial['azimuth'], trial['elevation'], .65]
        x0,x1,y0,y1 = shore['box']
        h = shore['amplitude']
        assert abs(sum(abs(v[0]) for v in receipt['harmonics'])-h) < 1e-10
        bounds = [[x0,x1], [y0,y1], [-h,h]]
        result = prove(bank, bounds, az, el)
        rows.append(dict(file=trial['file'], meta=trial['meta'], azimuth=az, elevation=el,
                         bounds=bounds, **result))
    return dict(code=code, bank=bank, discRadius=RADIUS, normalTilt=NORMAL, results=rows)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('joint', type=Path)
    print(json.dumps(inspect(parser.parse_args().joint), indent=2, allow_nan=False))
