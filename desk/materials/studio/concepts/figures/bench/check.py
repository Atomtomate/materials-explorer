"""Measure dressed figures before rendering them.

python -B -m concepts.figures.bench.check [keeper 0 1 2 3 4]
Casts rays through the main garment from 16 sides and counts those that meet skin
just in front of the cloth. Also reports height, sole level and skin depth.
"""
import json
import sys

import numpy as np

from . import run


def poke(body, cloth, person, reach=.012):
    """Rays where skin lies up to `reach` metres in front of the cloth, and rays that met both."""
    skin, cover = person.surface(body), person.surface(cloth)
    points = person.points(cloth)
    low, high = points[:, 2].min() + .06, points[:, 2].max() - .22
    hits = seen = 0
    for angle in np.linspace(0, 2 * np.pi, 16, endpoint=False):
        ahead = np.array((-np.cos(angle), -np.sin(angle), 0))
        across = np.array((-ahead[1], ahead[0], 0))
        for z in np.linspace(low, high, 60):
            for u in np.linspace(-.18, .18, 40):
                start = np.array((0, 0, z)) + across * u - ahead * 2
                a, b = cover.ray_cast(start, ahead), skin.ray_cast(start, ahead)
                if a[0] is None or b[0] is None:
                    continue
                seen += 1
                hits += 0 < a[3] - b[3] < reach
    return hits, seen


def measure(name, tidy):
    run.clear()
    from . import person, skin
    recipe = person.KEEPER if name == 'keeper' else person.PEOPLE[int(name)]
    parts = person.build(recipe, tidy=tidy)
    person.ground(parts)
    hits, seen = poke(parts['body'], parts['clothes'][0], person)
    skin.tune(parts['body'])
    values = skin.describe(parts['body'])
    depth = [round(values['SSS radius ' + c] * values['SSS radius scale'] * values['scale'] * 1000, 2) for c in 'RGB']
    soles = min(person.points(part)[:, 2].min() for part in [parts['body'], *parts['clothes']])
    return dict(figure=name, tidy=tidy, poke=hits, rays=seen, height=round(person.height(parts), 3),
                sole_mm=round(float(soles) * 1000, 2), skin_mm=depth)


if __name__ == '__main__':
    for name in sys.argv[1:] or ['keeper', '0', '1', '2', '3', '4']:
        for tidy in (False, True):
            print('CHECK', json.dumps(measure(name, tidy)), flush=True)
