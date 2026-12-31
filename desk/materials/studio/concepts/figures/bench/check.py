"""Measure dressed figures before rendering them.

python -B -m concepts.figures.bench.check [keeper 0 1 2 3 4 lady gentleman cast-keeper cast-smith ...]
Without names it measures the older recipes and everyone in person.CAST.
Casts rays through the main garment from 16 sides and counts those that meet skin
just in front of the cloth. A hand resting on a garment is left out.
Also reports height, sole level and skin depth.
"""
import json
import sys

import numpy as np

from . import run


def hands(body):
    """One flag per face of the finished mesh: does a hand or finger bone move it most?"""
    import bpy
    mesh = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    own = np.array([g.name.startswith(('finger', 'metacarpal', 'wrist')) for g in body.vertex_groups])
    bones = np.array([g.name in body.parent.data.bones for g in body.vertex_groups])
    flag = np.zeros(len(mesh.vertices), bool)
    for v in mesh.vertices:
        held = [(g.weight, own[g.group]) for g in v.groups if bones[g.group]]
        flag[v.index] = bool(held) and max(held)[1]
    return [flag[p.vertices[0]] for p in mesh.polygons]


def poke(parts, person, reach=.012):
    """Rays where skin lies up to `reach` metres in front of the cloth, and rays that met both."""
    # The garment that reaches furthest from top to bottom, whatever order the recipe lists them in.
    cloth = max(parts['clothes'], key=lambda o: np.ptp(person.points(o)[:, 2]))
    hand = hands(parts['body'])
    skin, cover = person.surface(parts['body']), person.surface(cloth)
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
                hits += 0 < a[3] - b[3] < reach and not hand[b[2]]
    return int(hits), seen


def measure(name, tidy):
    run.clear()
    from . import person, skin
    recipe = {'keeper': person.KEEPER, 'lady': person.PASSENGERS[0], 'gentleman': person.PASSENGERS[1],
              **{str(i): r for i, r in enumerate(person.PEOPLE)}, **{'cast-' + k: r for k, r in person.CAST.items()}}[name]
    parts = person.build(recipe, tidy=tidy)
    person.ground(parts)
    hits, seen = poke(parts, person)
    skin.tune(parts['body'])
    values = skin.describe(parts['body'])
    depth = [round(values['SSS radius ' + c] * values['SSS radius scale'] * values['scale'] * 1000, 2) for c in 'RGB']
    soles = min(person.points(part)[:, 2].min() for part in [parts['body'], *parts['clothes']])
    return dict(figure=name, tidy=tidy, poke=hits, rays=seen, height=round(person.height(parts), 3),
                sole_mm=round(float(soles) * 1000, 2), skin_mm=depth)


if __name__ == '__main__':
    everyone = ['keeper', '0', '1', '2', '3', '4', 'lady', 'gentleman', *('cast-' + k for k in run.cast_names())]
    for name in sys.argv[1:] or everyone:
        for tidy in (False, True):
            print('CHECK', json.dumps(measure(name, tidy)), flush=True)
