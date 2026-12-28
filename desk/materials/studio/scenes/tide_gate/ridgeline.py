"""Optional distant landforms for the Tide Gate. All materials are passive.

Run after city, gardens and port. The two stock horizon meshes remain in the
file. Only their visibility changes. The islands, optics and marine air in
the port assembly are independent of this fitting.
"""
from math import ceil, cos, floor, sin, tau
from random import Random

from mathutils import Vector

from .joinery import Hull, X, Y, Z, collection
from .paint import finish


_STOCK = ('City • Outer caldera', 'T0 · Cauldron and distant shore')
_NAME = 'Ridge · Outer sound'
# X and crest Z in metres. Only the major changes in strike and relief are
# fixed. The saddle between the headlands is well behind the second light.
_WEST = (
    (-62., -1.), (-52., 11.6), (-39., 18.5), (-28., 15.8), (-22., 18.6),
    (-14., 16.4), (-6.2, 20.1), (1.7, 18.3), (6.2, 22.1), (8.3, 21.3),
    (11.4, 26.5), (13.7, 27.1), (15.8, 30.8), (17.2, 31.7), (19., 31.4),
    (21.5, 33.65), (23.4, 32.4), (24.3, 29.1), (26.1, 30.7),
    (29.3, 24.7), (31.8, 17.4), (33.4, 8.1), (37., -1.),
)
_EAST = (
    (71., -1.), (74.7, 5.3), (78., 8.6), (81.3, 13.1), (85.9, 15.4),
    (87.8, 20.6), (91., 23.7), (93., 22.8), (95.1, 29.7), (96.5, 28.7),
    (98., 33.82), (99.4, 32.1), (100.3, 33.55), (101.5, 31.2), (103.1, 34.6),
    (104., 32.62), (105.1, 35.4), (106., 35.1), (108.5, 28.2),
    (111., 26.4), (113.6, 28.7), (117., 25.4), (125., 18.6), (139., -1.),
)
_PASS = (
    (-22., -1.), (-2., 22.), (15., 23.), (29., 25.), (44., 22.2), (49., 24.7),
    (53.5, 21.6), (56., 22.8), (61.3, 17.3), (64., 18.8), (67., 14.8),
    (71.6, 14.3), (74.1, 13.2), (76., 13.8), (80.4, 11.1), (83., 12.8),
    (87.5, 10.1), (90.8, 9.8), (94.7, 10.6), (98., 13.9), (101., 14.6),
    (105., 18.1), (108., 17.2), (114., 22.9), (123., 25.5), (133., 23.),
    (139., 27.4), (151., 23.1), (177., -1.),
)
_FORELAND = (
    (26., -1.), (35., 13.3), (41., 14.8), (45., 12.4), (48., 13.4),
    (52.1, 8.7), (56., 9.37), (61., 6.4), (66., 7.3), (69., 5.5),
    (73.3, 3.8), (76., 4.4), (80.4, 5.5), (84.8, 7.7),
    (87., 8.4), (90., 6.6), (94., 9.57), (103., 11.8), (115., -1.),
)


def _colours():
    # Keep neighbouring mineral values fairly close. The real marine volume
    # supplies the depth cue and the light source supplies the warm rim.
    palette = {
        'slate': (.089, .119, .178), 'grey': (.134, .164, .218),
        'chalk': (.223, .227, .243), 'basalt': (.054, .077, .109),
        'schist': (.116, .153, .232), 'quartz': (.193, .228, .312),
        'blue': (.147, .195, .298), 'pale': (.21, .258, .374),
        'needles': (.026, .071, .052), 'tips': (.096, .153, .09),
        'stone': (.291, .257, .216), 'roof': (.047, .093, .117),
    }
    return {k: finish('Ridge · '+k, v, .78 if k != 'roof' else .45)
            for k, v in palette.items()}


def _field(seed):
    """Continuous rock variation in section coordinates with fixed random phase."""
    rng = Random(seed)
    values = [rng.uniform(-1., 1.) for _ in range(4096)]

    def sample(x, y):
        i, j = floor(x), floor(y)
        s, t = x-i, y-j
        s, t = s*s*(3.-2.*s), t*t*(3.-2.*t)
        a, b = 64*(j & 63), 64*((j+1) & 63)
        i, k = i & 63, (i+1) & 63
        return ((1.-t)*((1.-s)*values[a+i]+s*values[a+k])+
                t*((1.-s)*values[b+i]+s*values[b+k]))
    return sample


def _range(h, profile, y0, strike, run, step, rows, seed, lithology, detail):
    """Raise a folded ridge with two unequal slopes and a submerged root.

    The crest carries several wavelengths, while long ribs run obliquely to
    it. A common station grid keeps adjacent blocks from opening at the seams.
    """
    rng = Random(seed)
    noise = _field(seed+82)
    stations = []
    for (x0, a), (x1, b) in zip(profile, profile[1:]):
        n = max(1, ceil((x1-x0)/step))
        for i in range(n):
            t = (i+rng.uniform(-.209, .209) if i else 0.)/n
            x = x0+t*(x1-x0)
            z = a+t*(b-a)
            scallop = (.94*noise(x*.42, 3.7)+.63*noise(x*1.28, 4.1)
                       +.298*noise(x*2.52, 7.44)+.113*noise(x*4.77, 12.8))
            z += detail*scallop*min(1., max(0., z*.17))
            y = y0+strike*x+1.78*noise(x*.136, 8.6)+.493*noise(x*.574, 7.3)
            stations.append((x, y, z))
    x, z = profile[-1]
    stations.append((x, y0+strike*x, z))
    cols = len(stations)
    pts, faces, rock = [], [], []
    rear = max(5, rows//3)
    for j in range(rows+rear+1):
        for i, (x, y, z) in enumerate(stations):
            flank = j <= rows
            u = abs(j-rows)/(rows if flank else rear)
            if 0 < u < 1:
                u += rng.uniform(-.21, .21)/(rows if flank else rear)
            # Narrow gullies split near the lower slope. The large transverse
            # fold survives at the smallest scale, avoiding uniform triangles.
            shift = x+.31*run*u+.861*noise(.253*x, u*2.83)
            flute = 1.-2.*abs(noise(.484*shift, u*2.12))
            fold = noise(.176*shift, u*2.37)
            grit = noise(x*1.417, u*10.48)
            weight = 4.*u*(1.-u)
            height = ((1.-u)**1.28 + weight*(.108*fold+.086*flute+.034*grit))
            span = run*(1.+.179*noise(.114*x, 4.1))
            delta = u*span*(-1. if flank else .617)
            ground = -1.4+(z+1.4)*height
            pts.append((x, y+delta, ground))
            if i and j:
                k = len(pts)-1
                a, b, c, d = k-cols-1, k-cols, k, k-1
                faces.extend(((a,b,c),(a,c,d)) if rng.random()>.5 else ((a,b,d),(b,c,d)))
                seam = .473*fold+.347*noise(x*.391, u*4.83)+.18*grit
                layer = 0 if seam < -.202 else (2 if seam > .328 else 1)
                rock.extend((layer, layer))
    # Continue both feet down to the sea bed. End caps are below sea level.
    first, last = len(pts), (rows+rear)*cols
    for start in (0, last):
        pts.extend((x, y, -11.9) for x, y, z in pts[start:start+cols])
    for i in range(cols-1):
        a, b, c, d = i, last+i, first+i, first+cols+i
        faces.extend(((a+1, a, c, c+1), (b, b+1, d+1, d), (c+1, c, d, d+1)))
    for i in (0, cols-1):
        cap = [i+j*cols for j in range(rows+rear+1)] + [first+cols+i, first+i]
        faces.append(tuple(reversed(cap)) if i else tuple(cap))
    start = len(h.ids)
    h.mesh(lithology[0], pts, faces, True)
    slots = [h.lookup.setdefault(key, len(h.lookup)) for key in lithology]
    for k, layer in enumerate(rock):
        h.ids[start+k] = slots[layer]
        # Keep the more resistant seams sharp on the higher slopes.
        h.smooth[start+k] = layer != 2 or (k//(2*(cols-1))) < rows*.39
    return stations


def _shelter(h, line):
    """The outer pilot station. A squat gallery and two unequal signal masts."""
    def seat(x):
        return Vector(min(line, key=lambda p: abs(x-p[0])))

    c = seat(21.75)
    c.z += .169
    # The retaining wall steps back from the crag in courses. Windward
    # buttresses run down the south face and tie into a battered footing.
    for j in range(7):
        foot = c-Z*(.725+j*.99)
        spread = .081*j
        h.box('slate', foot+Y*.165, (3.34+2*spread, 2.36+1.6*spread, 1.014))
        bays = (-1.71-spread, -.82, .323, 1.71+spread) if j%2 else (
                -1.71-spread, -1.04, -.11, .937, 1.71+spread)
        for i,(l,r) in enumerate(zip(bays,bays[1:])):
            pos = foot+X*((l+r)*.5)-Y*(1.087+spread)
            h.box('slate' if (i+j)%3 else 'grey', pos, (r-l-.017, .452, .964))
    for i, dx in enumerate((-1.535, -.72, .531, 1.519)):
        base = c+X*dx-Y*1.329
        h.box('grey', base-Z*2.166, (.329, .42, 4.38))
        if i in (0, 3):
            h.box('slate', base-Z*4.68-Y*.287, (.55, .741, 5.86))
    h.box('slate', c-Z*.103, (3.45, 2.78, .346))
    h.box('grey', c+.104*Z, (3.61, 2.97, .156))
    h.box('stone', c+.557*Z, (2.996, 1.779, 1.049))
    h.box('roof', c+1.137*Z, (3.184, 1.985, .181))
    for dx in (-.858, -.213, .432, 1.077):
        h.box('roof', c+X*dx-Y*.902+Z*.65, (.184, .115, .433))
    for p, r, height in ((c-.728*X, .674, 4.669), (c+X*.997, .483, 2.878),
                         (seat(16.242), .471, 2.395)):
        h.pin('stone', p-1.08*Z, p+height*.569*Z, r, 8, .766*r)
        h.pin('roof', p+height*.56*Z, p+height*.654*Z, .992*r, 8, .903*r)
        h.pin('stone', p+height*.652*Z, p+height*.769*Z, .69*r, 8, .657*r)
        h.pin('roof', p+height*.767*Z, p+height*.929*Z, .847*r, 8, .214*r)
        h.pin('stone', p+height*.92*Z, p+height*Z, .124*r, 6, .057*r)


def _copse(h, line, patches, seed):
    rng = Random(seed)
    count = 0
    for start, span, size in patches:
        for i, p in enumerate(line[1:-1], 1):
            t = (p[0]-start)/span
            if not 0 < t < 1:
                continue
            # Find breaks in the rock rather than growing trees on the steep
            # face. Sparse stands leave small gaps of sky along the crest.
            steep = abs(line[i+1][2]-line[i-1][2])/(line[i+1][0]-line[i-1][0])
            if steep > 1.18 or rng.random() < .386:
                continue
            c = Vector(p)
            hgt = size*rng.uniform(.589, 1.374)*(.55+.45*sin(t*3.141593))
            tip = c+Vector((.098, -.038, 1))*hgt
            h.pin('needles', c-.066*Z, tip, .053*hgt, 5, .012*hgt)
            for k, key in enumerate(('needles','tips')):
                h.pin(key, c.lerp(tip, .166+.297*k), c.lerp(tip, .852+.148*k),
                      hgt*(.251-.078*k), 6, .024*hgt)
            count += 1
    return count


def _toe(h, xy, seed, channel):
    """Low, interlocking outcrops beside the existing lighthouse stairs."""
    rng = Random(seed)
    count = 0
    for side in (-1, 1):
        # Long spits on the outer shores. Keep the inner banks short and
        # worn down by the narrows so the islands read separately.
        inner = side == channel
        n = 5 if inner else 13
        for i in range(n):
            t = i/(n-1)
            # The stairway descends on the east side of each tower.
            x = xy[0]+side*((3.37 if side > 0 else 1.91)+(1.29 if inner else 5.48)*t)
            y = xy[1]-3.158-1.26*sin(2.92*t)+rng.uniform(-.746, .318)
            r = rng.uniform(.614, 1.064)*(1-.421*t)
            high = (.774+.827*(1.-t)+rng.uniform(-.276, .338))*(1.-.44*t)
            if inner:
                r *= .777
                high *= .783
                y += .671
            a = rng.uniform(-.341, .38)
            corners = [(cos(w)*rng.uniform(.67,1.173), sin(w)*rng.uniform(.71,1.18),
                        rng.uniform(-.181,.119)) for w in (a+j*tau/7 for j in range(7))]
            rings = []
            for z, size, lean in ((-1.241, 1.438, -.318), (.373, 1.074, -.07),
                                  (.799, .801, .101), (1., .497, .144)):
                rings.append([(x+r*(size*u+lean), y+r*v*size, high*(z+dz))
                              for u, v, dz in corners])
            h.stack(rng.choice(('basalt', 'slate', 'slate', 'grey')), rings, soft=False)
            count += 1
    return count


def build(scene, state='field'):
    """Substitute only the two stock mountain meshes in a fresh assembly."""
    if state not in ('field', 'control'):
        raise ValueError(f'Unknown ridgeline state {state!r}')
    if state == 'control' or not all(k in scene.objects for k in _STOCK):
        return dict(state=state, objects=[], replaced=[], lights=0)
    old = [scene.objects[k] for k in _STOCK]
    if any(o.type != 'MESH' or o.hide_render for o in old):
        return dict(state=state, objects=[], replaced=[], lights=0)
    group = collection(scene, _NAME)
    m = _colours()
    near = ('slate', 'grey', 'chalk')
    objects = []
    crests = {}
    for name, outline, y, slope, run, dx, levels, seed, rock, amplitude in (
            ('West', _WEST, 185., .34, 16.95, .376, 18, 739, near, 1.18),
            ('East', _EAST, 192., -.014, 17.26, .375, 17, 127,
             ('basalt','slate','grey'), 1.49),
            ('Pass', _PASS, 259., 0., 14.1, .561, 14, 131,
             ('schist','blue','pale'), .764),
            ('Foreland', _FORELAND, 227., .01, 15., .443, 12, 439,
             ('slate','schist','quartz'), .643)):
        h = Hull(group, m, 'Ridge · '+name)
        crests[name] = _range(h, outline, y, slope, run, dx, levels, seed, rock, amplitude)
        objects.append(h.finish())
    h = Hull(group, m, 'Ridge · Pilot station and high pines')
    _shelter(h, crests['West'])
    trees = _copse(h, crests['West'], ((-3.1, 4.82, 1.65), (6.6, 3.64, 1.87),
                                      (11.52, 2.97, 1.26), (24., 3., 1.53)), 785)
    trees += _copse(h, crests['East'], ((87.2, 4.87, 1.41), (95.2, 4.77, 1.63),
                                        (100.85, 3.44, 1.31),
                                        (108.29, 5.61, 1.77)), 803)
    trees += _copse(h, crests['Foreland'], ((48., 4.12, 1.11), (88.8, 3.41, 1.06)), 489)
    objects.append(h.finish())
    rocks = 0
    if all('T0 · '+label+' · Tower on the rocks' in scene.objects for label in ('Near','Far')):
        h = Hull(group, m, 'Ridge · Lighthouse reefs')
        rocks = _toe(h, (34.5, 123.), 4181, 1)+_toe(h, (68.4, 194.), 1232, -1)
        objects.append(h.finish())
    # Keep the original data available to compare in the same file.
    for obj in old:
        obj.hide_render = True
        obj.hide_viewport = True
    return dict(state=state, collection=group.name, objects=[o.name for o in objects],
                replaced=[o.name for o in old], trees=trees, rocks=rocks, lights=0,
                triangles=sum(len(o.data.loop_triangles) for o in objects))

