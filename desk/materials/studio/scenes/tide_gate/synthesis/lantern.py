"""Read the matched night prints using the frozen wave registration.

Run from Studio with Python, NumPy and Pillow. Pass the original visor folder.
No file is written. One-column offsets are sensitivity checks, not new scenes.
"""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1] / 'water' / 'lantern'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(folder):
    archive = json.loads((ROOT / 'evidence.json').read_text('utf-8'))
    reg = archive['pairs']['night']['registration']
    file = folder / 'registration.npz'
    assert digest(file) == archive['cache'][file.name]
    with np.load(file, allow_pickle=False) as data:
        x, y, labels = (data[key] for key in ('x', 'y', 'labels'))
    assert reg['droppedPixels'] == 0
    assert (labels > 0).sum() == reg['count']
    assert 504 <= x.min() <= x.max() < 1024 and 400 <= y.min() <= y.max() < 576
    result = {'registration': digest(file), 'plates': {}, 'rows': {}}
    readings = []
    for state in ('dark', 'lit'):
        frame = ROOT / ('night-' + state + '.webp')
        assert digest(frame) == archive['plates'][frame.name]
        result['plates'][state] = digest(frame)
        values = np.asarray(Image.open(frame).convert('RGB'))[y-400, x-504] @ np.array([.2126, .7152, .0722])
        readings.append(values)

    def windows(width):
        # Match the study's minimum of six samples for each of the eight surfaces.
        lefts, cells, minimum = [], [], []
        for left in range(614, 1024 - width + 1):
            ids = np.flatnonzero((x >= left) & (x < left+width) & (labels > 0))
            groups = [ids[labels[ids] == k] for k in range(1, 9)]
            if min(map(len, groups)) < 6:
                continue
            lefts.append(left)
            minimum.append(min(map(len, groups)))
            cells.append([[np.median(image[indices]) for indices in groups] for image in readings])
        return np.asarray(lefts), np.asarray(cells), np.asarray(minimum)

    result['widths'] = {}
    for width in [12, 24, 36, 18]:
        lefts, data, populations = windows(width)
        result['widths'][str(width)] = {'eligible': int(len(lefts))}
        for i, state in enumerate(('dark', 'lit')):
            t, f = data[:, i, :4], data[:, i, 4:]
            gaps = np.column_stack((t-f, t[:, 1:]-f[:, :-1]))
            passed = (gaps.min(1) > 12) & (t.min(1) > 55)
            result['widths'][str(width)][state] = {
                'left': lefts[passed].tolist(),
                'minPixels': int(populations[passed].min()) if passed.any() else None,
            }
    # Recompare at the original 18-pixel width and phase.
    assert width == 18
    fixed = (lefts - 614) % 18 == 0
    result['all'] = int(len(lefts))
    result['fixed'] = lefts[fixed].tolist()
    for i, state in enumerate(('dark', 'lit')):
        levels = data[:, i]
        t, f = levels[:, :4], levels[:, 4:]
        gaps = np.column_stack((t-f, t[:, 1:]-f[:, :-1]))
        edge, floor = gaps.min(1), t.min(1)
        original = reg[state]['sections']
        assert result['fixed'] == original['left']
        assert ((t-f)[fixed] > 12).sum(0).tolist() == original['levelsWithOwnGap12']
        for values, key in [(edge[fixed], 'worst'), (floor[fixed], 'floor')]:
            np.testing.assert_allclose(values, original[key], atol=1e-8, rtol=0)
        clear = edge > 12
        full = clear & (floor > 55)
        assert clear[fixed].sum() == original['sevenAbove12']
        assert full[fixed].sum() == original['passed']
        strongest = np.where(clear, floor, -np.inf).argmax()
        n = lambda mask: [int(mask[fixed].sum()), int(mask.sum())]
        result['rows'][state] = {
            'edge': n(clear), 'floor': n(floor > 55), 'both': n(full),
            'cuts': {str(c): n(clear & (floor > c)) for c in [45, 50, 55, 60]},
            'atFull': lefts[full].tolist(), 'atFixedEdge': lefts[clear & fixed].tolist(),
            'firstLimits': n(clear & (np.argmin(t, axis=1) == 0)),
            'best': {'x': int(lefts[strongest]), 'minimum': float(floor[strongest]),
                     'edge': float(edge[strongest]), 'treads': t[strongest].tolist()},
        }
    return result


if __name__ == '__main__':
    print(json.dumps(inspect(Path(sys.argv[1])), indent=2))
