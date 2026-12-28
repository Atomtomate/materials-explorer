"""Opt-in west retaining works for the Tide Gate, in metres.

The broad battered face carries a catchwater channel round the west crags.
Both ends run back into the existing rock. All geometry is additive.
"""
from math import cos, sin, tau
from random import Random

import bpy
from mathutils import Vector

from .joinery import Hull, X, Y, Z, collection
from .paint import material, finish


# Measured out from the toe of the headland. The two returns are deliberately
# unequal. On the east the coping ends in the rock above the copper barrel.
# X, Y at the 4 m contour, and elevation of the bed of the collector.
_BANK = (
    (-10.411, 20.486, 5.556), (-9.783, 19.351, 5.733),
    (-9.169, 18.539, 5.871), (-8.648, 18.119, 5.887),
    (-8.012, 18.008, 5.871), (-7.288, 18.042, 5.853),
    (-6.504, 18.164, 5.833), (-5.695, 18.402, 5.813),
    (-5.064, 18.684, 5.797), (-4.741, 18.937, 5.782),
    (-4.498, 19.332, 5.756), (-4.268, 20.201, 5.714),
    (-4.161, 21.587, 5.669),
)


def _line(x):
    for (a, y0, h0), (b, y1, h1) in zip(_BANK, _BANK[1:]):
        if x <= b:
            t = (x-a)/(b-a)
            return y0+t*(y1-y0), h0+t*(h1-h0)
    return _BANK[-1][1:]


def _edge(x, h, out=0.):
    y = _line(x)[0]
    return Vector((x, y+.151*(h-4.)-.013*(h-4.)**2-out, h))


def _stations(left, right):
    return [left, *(x for x, _, _ in _BANK if left < x < right), right]


def _basalt():
    # A quiet, tooled surface. The two anisotropic scales follow bedding in
    # stone. Position is in metres throughout, with no view-dependent inputs.
    m, g = material('Abutment · Blue whinstone')
    stone = g.add('BsdfPrincipled')
    p = g.add('NewGeometry', 'Metres', 0).outputs['Position']
    bed = g.vec('MULTIPLY', p, (.617, .803, 1.938))
    vein = g.noise(bed, 1.38, 4., .49, .19, 'Mineral bed')
    grit = g.noise(p, 32., 2., .54, .12, 'Fine pits')
    factor = g.op('MULTIPLY_ADD', grit, .22, g.op('MULTIPLY', vein, .78))
    tint = g.ramp(factor, [(.17, (.168, .18, .194)), (.48, (.206, .223, .239)),
                           (.84, (.242, .26, .279))], 'Cleaved blue rock')
    g.link(tint, stone.inputs['Base Color'])
    stone.inputs['Roughness'].default_value = .79
    stone.inputs['Specular IOR Level'].default_value = .241
    rough = g.add('Bump', 'Raked stone')
    rough.inputs['Distance'].default_value = .0023
    rough.inputs['Strength'].default_value = .228
    g.link(factor, rough.inputs['Height'])
    g.link(g.place(rough).outputs[0], stone.inputs['Normal'])
    g.finish(g.place(stone))
    m.diffuse_color = (.206, .223, .239, 1)
    return m


def _trunk(h):
    # Closed, rock-filled body with a footing below the waves. A transverse
    # section is counterclockwise about X, from the front toe to the back.
    rows = []
    for x, y, crest in _BANK:
        back = min(y+3.173, 22.484)
        rows.append([_edge(x, -1.35, .154), Vector((x, back, -1.35)),
                     Vector((x, back, crest-.264)), _edge(x, crest, -1.162),
                     _edge(x, crest), _edge(x, crest-.267),
                     _edge(x, 4.82), _edge(x, 3.64), _edge(x, 2.44),
                     _edge(x, 1.147), _edge(x, .858, .115),
                     _edge(x, -.078, .159)])
    h.stack('stone', rows, soft=False)
    # Continuous scour planes between the keyed-in corners. Keep both toe
    # breaks and the junction at the horizontal coping crisp.
    for j in range(len(rows)-1):
        for i in range(4, 9):
            h.smooth[j*len(rows[0])+i] = True


def _foot(h):
    """Seat the return in the 11.6 m rock apron and carry the loose blocks."""
    rows = []
    for x, y, _ in _BANK:
        toe = _edge(x, 0).y
        shelf = min(1.13, max(.322, (-4.362-x)*1.12))
        back = min(y+3., 22.361)
        rows.append([(x, toe-shelf-.596, -11.9), (x, back, -11.9),
                     (x, back, -.997), (x, toe+.18, -.071),
                     (x, toe-shelf, -.079), (x, toe-shelf-.24, -1.32)])
    h.stack('flint', rows, soft=False)


def _course(h, key, left, right, level, height, push, depth, chamfer, crest=False):
    """Swept coping or plinth course. Square off each arris with a short bevel."""
    profile = ((push-chamfer, 0), (push-depth, 0), (push-depth, height),
               (push-chamfer, height), (push, height-chamfer), (push, chamfer))
    rows = []
    for x in _stations(left, right):
        z = level+(_line(x)[1] if crest else 0)
        rows.append([_edge(x, z+dz, out) for out, dz in profile])
    h.stack(key, rows, soft=False)


def _coping(h):
    lo, hi = _BANK[0][0], _BANK[-1][0]
    _course(h, 'wet', lo, hi, -.976, 1.56, .254, 1.311, .096)
    _course(h, 'edge', lo, hi, .549, .249, .243, .557, .054)
    _course(h, 'wet', lo, hi, .763, .467, .147, .43, .052)
    _course(h, 'edge', lo, hi, 1.178, .108, .104, .268, .038)
    # A narrow open gutter in the crest catches rain off the scarp. The
    # seaward curb has a projecting drip edge. The trough falls to the east.
    _course(h, 'edge', lo, hi, -.102, .127, .073, 1.169, .035, True)
    _course(h, 'wet', lo, hi, .019, .064, -.19, .628, .012, True)
    _course(h, 'edge', lo, hi, .011, .209, -.714, .343, .025, True)
    # Expansion gaps are confined to the coping and the exposed wing piers.
    cuts = (lo, -9.783, -9.164, -8.13, -7.124, -6.158, -5.194, -4.693, -4.417, hi)
    for a, b in zip(cuts, cuts[1:]):
        _course(h, 'cap', a+.006, b-.006, .008, .189, .058, .364, .025, True)
    # Removable inlet grates at the two gullies. No emissive fittings.
    for a, b in ((-9.488, -8.816), (-4.823, -4.47)):
        for i in range(8):
            x = a+(b-a)*i/7
            z = _line(x)[1]+.163
            h.pin('seam', _edge(x, z, -.217), _edge(x, z, -.812), .024, 6)
        for out in (-.311, -.678):
            h.wire('bronze', [_edge(x, _line(x)[1]+.176, out)
                              for x in _stations(a-.019, b+.019)], .034, 6)


def _wing(h, x, width):
    # A real tapering counterfort at each change of direction. Each stone
    # penetrates the body so the load can pass into the mass behind it.
    steps = (-.56, .81, 1.448, 2.226, 3.063, 3.875, 4.694, 5.434)
    for a, b in zip(steps, steps[1:]):
        w = width*(1.206-.068*a)
        d = .499-.046*a
        _course(h, 'edge', x-w, x+w, a+.009, b-a-.017, d, d+.419, .064)
    _course(h, 'cap', x-width, x+width, 5.427, .258, .329, .613, .043)
    _course(h, 'edge', x-.85*width, x+.85*width, 5.677, .309, .238, .565, .025)


def _outfalls(h):
    # Three round, copper-lined weep drains terminate just above the splash
    # course. Angled discharge and a projecting sill carry water off the wall.
    for x in (-8.332, -6.809, -5.237):
        p = _edge(x, 1.762)
        u = (_edge(x+.097, 1.762)-_edge(x-.097, 1.762)).normalized()
        v = u.cross(Z)
        axis = (v-.186*Z).normalized()
        h.box('edge', p+v*.083-Z*.133, (.57, .354, .669), u, -v)
        h.box('cap', p+v*.123-Z*.299, (.679, .366, .113), u, -v)
        h.pin('seam', p+axis*.206, p+axis*.339, .238, 18, .201)
        h.pin('bronze', p+axis*.331, p+axis*.409, .206, 18, .181)
        h.pin('ink', p+axis*.395, p+axis*.418, .136, 18)
        h.band('copper', p+.412*axis, .158, .027, axis, steps=18, sides=6)
        for dx in (-.046, .046):
            q = p+axis*.43+u*dx
            h.pin('seam', q-Z*.143, q+Z*.143, .017, 6)


def _scree(h):
    """Jointed shingle bank at the toe, thinning out towards the spillway."""
    rng = Random(2131)
    for i in range(48):
        x = rng.uniform(-10.001, -5.429)
        w = rng.uniform(.194, .685)
        base = _edge(x, .0, rng.uniform(.186, .942))
        hgt = w*rng.uniform(.644, 1.739)
        n = rng.randint(6, 9)
        phase = rng.random()*tau
        corners = [(rng.uniform(.74, 1.29)*cos(a), rng.uniform(.71, 1.19)*sin(a),
                    rng.uniform(-.29, .078)) for a in (phase+tau*j/n for j in range(n))]
        rows = []
        for t, r in ((-.764, 1.206), (.294, .939), (.816, .782), (1., .49)):
            rows.append([base+Vector(((s*r+.203*t)*w, q*r*w*.775, (t+dz)*hgt))
                         for s, q, dz in corners])
        h.stack(rng.choice(('flint', 'shale', 'wet')), rows, soft=False)


def build(scene, state='field'):
    """Add the western return after the city, gardens and west hill fittings."""
    if state not in ('field', 'control'):
        raise ValueError(f'Unknown abutment state {state!r}')
    if state == 'control' or 'City • Headlands' not in scene.objects:
        return dict(state=state, objects=[], triangles=0, lights=0)
    m = {key: bpy.data.materials['City • '+key] for key in
         ('flint', 'shale', 'seam', 'copper', 'bronze', 'ink')}
    m.update(stone=_basalt(),
             wet=finish('Abutment · Scour', (.094, .118, .145), .327,
                        low=(.036, .055, .074), pattern=2.8, relief=.002, coat=.28),
             edge=finish('Abutment · Dressed edge', (.281, .298, .324), .646,
                         low=(.164, .182, .208), pattern=2.512, relief=.001),
             cap=finish('Abutment · Curb', (.417, .409, .378), .581,
                        low=(.23, .228, .212), pattern=3.12, relief=.001))
    group = collection(scene, 'Western headland · Catchwater')
    h = Hull(group, m, 'Abutment · Blue stone return')
    _foot(h)
    _trunk(h)
    _coping(h)
    _wing(h, -9.223, .286)
    _wing(h, -4.659, .166)
    _outfalls(h)
    _scree(h)
    obj = h.finish()
    return dict(state=state, collection=group.name, objects=[obj.name],
                triangles=len(obj.data.loop_triangles), lights=0, footingM=-11.9,
                bedM=[min(s[2] for s in _BANK), max(s[2] for s in _BANK)])

