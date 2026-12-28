"""An optional high coast and the Meridian House beyond the Tide Gate.

Install after ridgeline. Keep the pilot station, outer flanks and lighthouse
islands. All distances in metres. Only diffuse and metal surfaces are added.
"""
from math import ceil, cos, sin, tau
from random import Random

from mathutils import Vector

from .joinery import Hull, X, Y, Z, collection
from .paint import finish
from .ridgeline import _field

_NAME = 'Hinterland · Meridian House'
_OLD = ('T0 · Ridge · Pass', 'T0 · Ridge · Foreland')

# Long profiles run from one submerged foot to the other. The nominal sea
# elevation, ridge setback and strike are independent for each headland.
_CALDERA = (
    (6., -1.), (31., 20.), (41., 20.3), (50., 24.9), (57., 20.5),
    (59.6, 21.), (62.3, 17.7), (64., 18.4), (67.8, 14.93), (70.4, 14.6),
    (72., 13.7), (74.7, 14.7), (76., 14.2), (77.39, 16.92), (78.6, 14.81),
    (80.21, 17.64), (81.29, 15.62), (82.84, 16.66),
    (84.2, 13.38), (85.5, 11.76), (86., 10.89), (87., 10.21),
    (89.5, 10.1), (91., 9.79), (92., 9.3), (94.7, 9.71), (97., 11.68),
    (99., 16.12), (100.2, 17.63), (101.7, 16.03), (103., 18.06), (107., 21.85),
    (115.1, 21.46), (127., 26.83), (144., 20.), (158., -1.))
_DIVIDE = (
    (29., -1.), (38., 12.5), (46.6, 13.1), (49.3, 11.8), (52., 11.55),
    (54.7, 9.91), (55.9, 10.1), (59., 7.94), (61., 8.29),
    (65., 10.39), (67., 10.13), (68.3, 10.87), (70.2, 9.09),
    (73.9, 4.12), (76.4, 3.2), (78.6, 3.78), (81.4, 4.4),
    (84.6, 10.17), (86.1, 9.64), (89.7, 12.74), (94., 13.7),
    (102., 13.), (111., -1.))
_WEST = (
    (1.37, -1.), (3.616, 14.1), (5., 16.41), (7.4, 18.09),
    (8.2, 18.68), (10.4, 18.44), (12., 20.51), (13.7, 20.44),
    (15.64, 21.91), (16.7, 21.73), (17.44, 21.), (18.7, 19.22),
    (19.8, 19.82), (22.81, 16.8), (24., 13.), (29., -1.))
_EAST = (
    (50.5, -1.), (54.87, 4.12), (57.6, 6.29), (59.4, 7.31),
    (61., 7.41), (63.8, 8.54), (65.5, 9.7), (67.5, 12.14),
    (70.47, 15.4), (71.6, 18.88), (72.33, 21.61), (73.22, 21.8),
    (74.4, 24.46), (76.2, 25.04), (77.18, 24.81), (78.3, 23.62),
    (80.77, 23.53), (82.28, 22.09), (88., 14.86), (97., -1.))
# A pair of low spurs in the channel in front of the divide.
_HORN = (
    (26.55, -1.), (29., 6.88), (31.7, 7.6), (33.4, 6.76),
    (35., 7.17), (36.6, 5.84), (39.5, 3.84), (41.3, 3.01),
    (42.5, 3.11), (44., 2.98), (45.2, 2.27), (46.2, 2.09),
    (47.63, 2.92), (49.22, 2.12), (50.47, -1.))
_TONGUE = (
    (52.42, -1.), (53., 1.74), (54.37, 3.56), (55.49, 3.41),
    (56.13, 4.91), (57.46, 5.89), (58.86, 5.58), (60., 7.29),
    (62.91, 8.09), (66., 8.33), (75., -1.))


def _palette():
    # Deep blue schist, the brighter mineral bands on its strike faces and
    # warm lee ledges. The distant shoulders carry less of the dark seams.
    colors = {
        'indigo': (.039, .124, .407), 'smalt': (.067, .209, .573),
        'glacier': (.147, .395, .762), 'quartz': (.464, .668, .804),
        'vein': (.763, .658, .431), 'shale': (.011, .034, .084),
        'blue': (.014, .085, .218), 'serpentine': (.037, .142, .154),
        'porphyry': (.067, .055, .121), 'chalk': (.54, .417, .299),
        'pine': (.008, .041, .053), 'canopy': (.033, .117, .069),
        'shoots': (.186, .254, .083), 'cream': (.837, .652, .391),
        'mantle': (.021, .073, .147), 'copper': (.041, .233, .244),
        'brass': (.797, .413, .09)
    }
    return {k: finish('Meridian · '+k, v, .371 if k in ('copper','brass') else .766,
                      .71 if k=='brass' else .34 if k=='copper' else 0.)
            for k, v in colors.items()}


# Distance from the summit in section, relative relief, rock exposure.
# Thin mineral bands trace the edge of each terrace down the flank.
_LEDGE = (
    (-1., 0., 0), (-.81, .21, 0), (-.62, .32, 1),
    (-.511, .523, 1), (-.458, .551, 2), (-.344, .587, 0),
    (-.285, .687, 0), (-.176, .825, 1), (-.132, .844, 2),
    (-.069, .854, 0), (-.038, .97, 1), (0., 1., 1),
    (.129, .913, 0), (.252, .75, 1), (.46, .451, 1), (.674, 0., 0))
_SCREE = (
    (-1., 0., 0), (-.739, .24, 0), (-.546, .431, 0),
    (-.366, .573, 1), (-.302, .796, 0), (-.253, .886, 1),
    (-.177, .912, 0), (-.096, .976, 1), (0., 1., 1), (.203, .787, 1),
    (.443, .464, 0), (.597, 0., 0))

def _mass(h, crest, y0, strike, depth, width, seed, bands, grit, ledges=False):
    """Fold one solid along the fault. Cross sections keep increasing y."""
    rng = Random(seed)
    n = _field(seed+7321)
    outline = []
    for (a, l), (b, r) in zip(crest, crest[1:]):
        segments = ceil((b-a)/width)
        for i in range(segments):
            t = ((i+rng.uniform(-.22, .22)) if i else 0.)/segments
            x = a+(b-a)*t
            z = l+(r-l)*t
            relief = (.76*n(.398*x, 5.)+.356*n(1.634*x, 21.917)
                      +.128*n(4.31*x, 8.6))
            y = y0+strike*x+(.163 if ledges else .103)*depth*n(x*.187, 7.)+.482*n(x*.832, 13.)
            if not ledges:
                # The strike alternates between inclined fault planes and
                # narrow shadowed gullies, running well back from the pass.
                y += depth*(.106*sin(.646*x+.731*sin(.246*x))
                            +.046*sin(1.48*x+.43*seed))
            outline.append((x, y, z+grit*relief*min(1., max(0., z*.38))))
    outline.append((crest[-1][0], y0+strike*crest[-1][0], crest[-1][1]))
    count = len(outline)
    rows = _LEDGE if ledges else _SCREE
    pts, faces, seams = [], [], []
    for i, (cross, fraction, exposure) in enumerate(rows):
        for j, (x, y, summit) in enumerate(outline):
            # Two longer oblique systems, interrupted by little transverse
            # fractures. Their direction persists across shelves and gullies.
            a = x+.384*depth*cross
            b = x-.093*depth*cross
            bias = n(.364*a, cross*1.25)
            gouge = abs(n(.531*b, 2.71*cross))
            chip = n(1.24*a, cross*6.37)
            arc = .5-abs(fraction-.5)
            rise = fraction+arc*(.196*bias-.348*(gouge-.286)+.094*chip)
            local_depth = depth*(1.+.179*n(.293*x, 15.)+.048*n(1.272*x, 22.))
            pts.append((x, y+local_depth*cross, -1.32+(summit+1.32)*rise))
            if not (i and j):
                continue
            k = len(pts)-1
            q, w, e, r = k-count-1, k-count, k, k-1
            # Short diagonal for ridge shoulders, long one in narrow clefts.
            if (pts[q][2]-pts[w][2])*(pts[e][2]-pts[r][2])>0.:
                faces.extend(((q,w,e), (q,e,r)))
            else:
                faces.extend(((q,w,r), (w,e,r)))
            grain = .561*bias-.381*gouge+.223*chip+.284*n(a*.19, cross*4.)
            tone = 2 if grain>.177 else (1 if grain>-.201 else 0)
            if exposure==2:
                tone = 3 if grain>.068 else 2 if grain>-.231 else 0
            elif grain>.368 and exposure:
                tone = 3
            seams.extend((tone, tone if grain>-.297 else 0))
    # Both ends close below the surface. The two floor profiles are inset
    # beneath the sea bed so the island remains solid from all directions.
    first, last = len(pts), count*(len(rows)-1)
    for begin in (0, last):
        pts.extend((u,v,-11.9) for u,v,w in pts[begin:begin+count])
    for i in range(count-1):
        a,b,c,d=i,last+i,first+i,first+count+i
        faces.extend(((a+1,a,c,c+1),(b,b+1,d+1,d),(c+1,c,d,d+1)))
    for i in (0,count-1):
        end = [i+j*count for j in range(len(rows))]+[first+count+i,first+i]
        faces.append(tuple(reversed(end)) if i else tuple(end))
    first = len(h.ids)
    h.mesh(bands[0],pts,faces)
    indices = [h.lookup.setdefault(k,len(h.lookup)) for k in bands]
    for j,value in enumerate(seams):
        h.ids[first+j] = indices[value]
        h.smooth[first+j] = not ledges and value<2
    return [[Vector(v) for v in pts[j*count:(j+1)*count]] for j in range(len(rows))]


def _seat(row, x):
    return min(row, key=lambda p: abs(x-p.x))


def _firs(h, line, patches, seed, distant=False):
    rng = Random(seed)
    count = 0
    for start, span, scale in patches:
        for i,base in enumerate(line[1:-1],1):
            t = (base.x-start)/span
            if not 0. < t < 1. or base.z<.27 or rng.random()<.258:
                continue
            if abs(line[i+1].z-line[i-1].z)>2.17*(line[i+1].x-line[i-1].x):
                continue
            k = scale*(.664+.336*sin(t*tau*.5))*rng.uniform(.503,1.321)
            tip = base+Vector((rng.uniform(.036,.246),-.013,1.))*k
            h.pin('pine', base-.217*Z, tip, k*.094, 4, .024*k)
            h.pin('pine', base.lerp(tip,.116),base.lerp(tip,.857),k*.236,5,.018*k)
            key = 'blue' if distant else 'shoots' if rng.random()<.21 else 'canopy'
            h.pin(key,base.lerp(tip,.373),tip,k*.169,5,.014*k)
            count += 1
    return count


def _spurs(h, seats, start, end, size, seed):
    """Large splinters of the same inclined beds, rooted under the cliff."""
    rng = Random(seed)
    for i,seat in enumerate(seats):
        if not start<seat.x<end or seat.z<1.53 or rng.random()<.514:
            continue
        r = size*rng.uniform(.431,.885)
        a = rng.uniform(-.47,.407)
        edge = [(cos(u)*rng.uniform(.614,1.166), sin(u)*rng.uniform(.768,1.231))
                for u in (a+j*tau/6 for j in range(6))]
        rings = []
        for lift, radius in ((-3.317,1.38),(-1.6,1.18),(-.326,1.03),(.18,.66)):
            rings.append([seat+r*Vector((u*radius+.447*lift,v*radius+.34*lift,
                                          lift+.379*u+.11*v)) for u,v in edge])
        key = rng.choice(('shale','blue','blue','porphyry','serpentine'))
        h.stack(key, rings, soft=False)
        # A vein at the exposed end of the broken block.
        if rng.random()<.71:
            k = h.lookup.setdefault('chalk',len(h.lookup))
            h.ids[-1] = k
            h.ids[-4] = k

def _house(h, seats):
    """The little observatory at the summit with an exposed polar refractor."""
    c = _seat(seats, 76.16)+.09*Z
    # Battered stone platform and round projecting buttresses.
    h.pin('porphyry', c-7.66*Z, c+.079*Z, 3.346, 8, 2.162)
    h.pin('chalk', c-.553*Z, c+.133*Z, 2.306, 12, 2.235)
    for i in range(7):
        a = (i-3)*.536
        normal = sin(a)*X-cos(a)*Y
        p = c+2.104*normal
        h.pin('chalk' if i%3 else 'quartz',p-4.126*Z+.651*normal,p+.132*Z,.394,7,.241)
        h.pin('cream',p-.47*Z,p+.296*Z,.311,7)
    h.pin('cream', c+.1*Z, c+.339*Z, 2.369, 16)
    h.pin('mantle', c+.337*Z, c+1.972*Z, 1.694, 14)
    for i in range(12):
        a = tau*i/12
        p = c+1.725*(cos(a)*X+sin(a)*Y)
        h.pin('cream',p+.304*Z,p+2.013*Z,.166,6,.141)
    h.pin('cream',c+1.912*Z,c+2.232*Z,1.975,16)
    h.pin('brass',c+2.201*Z,c+2.461*Z,1.872,16)
    h.lathe('copper',c,((2.44,1.756),(3.021,1.574),(3.561,1.112),
                       (3.816,.683),(3.958,.362)),16)
    h.pin('brass',c+3.841*Z,c+4.366*Z,.376,8,.164)
    h.pin('mantle',c+4.319*Z,c+5.661*Z,.114,7,.026)
    # The long barrel reaches out of the sliding roof across a forked yoke.
    direction = Vector((-.817,-.067,.565)).normalized()
    hub = c+2.897*Z
    h.pin('mantle',hub,hub+4.452*direction,.378,10,.302)
    h.pin('brass',hub+1.772*direction,hub+2.566*direction,.482,10,.457)
    h.pin('brass',hub+4.245*direction,hub+4.72*direction,.497,10)
    h.pin('mantle',hub+4.695*direction,hub+4.771*direction,.352,10)
    # Linked weather stations, set back from the big drum.
    for dx,dy,z in ((-3.136,.871,1.137),(3.28,-.262,2.284),(4.487,.452,.406)):
        p = c+dx*X+dy*Y
        h.pin('chalk',p-6.78*Z,p+z*Z,.891,8,.473)
        h.pin('cream',p+(z-.438)*Z,p+(z+.285)*Z,.621,8)
        h.pin('mantle',p+(z+.25)*Z,p+(z+1.601)*Z,.711,8,.087)
        h.pin('brass',p+(z+1.503)*Z,p+(z+2.326)*Z,.075,6,.029)
        h.pin('cream',c-.31*Z,p-.31*Z,.42,6)
    # Local casting scale keeps the high station subordinate to the pilot pier.
    h.pts[:] = [tuple(c+.668*(Vector(v)-c)) for v in h.pts]
    return list(c)


def _forms(group,mats):
    objects, firs = [], 0
    def part(label):
        return Hull(group,mats,'Hinterland · '+label)
    h = part('Snowmelt')
    _mass(h,_CALDERA,258.,-.024,23.4,.713,825,('indigo','smalt','glacier','quartz'),1.113)
    objects.append(h.finish())
    h = part('Divide')
    rows = _mass(h,_DIVIDE,215.4,.046,12.05,.531,927,
                 ('shale','blue','smalt','glacier'),.708)
    firs += _firs(h,rows[8],((52.1,4.76,1.07),(60.,4.22,1.08),(69.44,3.98,.988),
                             (83.3,3.7,1.023),(87.92,5.1,1.186)),729,True)
    objects.append(h.finish())
    h = part('Shoulder')
    west = [(x*.801,z*.795) for x,z in _WEST]
    rows = _mass(h,west,111.,.114,7.63,.304,733,
                 ('shale','serpentine','blue','vein'),.741,True)
    firs += _firs(h,rows[11],((5.85,2.98,1.363),(9.922,2.254,1.21),
                              (13.39,3.11,1.538)),881)
    firs += _firs(h,rows[5],((6.1,7.84,1.54),(14.,2.19,1.17)),801)
    _spurs(h,rows[9],5.2,17.88,.914,155)
    objects.append(h.finish())
    h = part('Promontory')
    rows = _mass(h,_EAST,135.2,.087,9.64,.307,342,
                 ('porphyry','shale','blue','chalk'),.515,True)
    firs += _firs(h,rows[11],((54.8,4.88,1.23),(60.78,4.01,1.33),
                              (71.,2.56,1.81),(79.81,3.52,1.61)),733)
    firs += _firs(h,rows[8],((69.8,5.49,1.67),(76.47,6.22,1.28)),844)
    _spurs(h,rows[9],67.2,81.89,1.07,415)
    objects.append(h.finish())
    h = part('Meridian House')
    foundation = _house(h,rows[11])
    objects.append(h.finish())
    h = part('Channel spurs')
    horn = [(x*.934,z*.895) for x,z in _HORN]
    rows = _mass(h,horn,136.72,.078,5.789,.337,155,
                 ('shale','blue','serpentine','chalk'),.524,True)
    firs += _firs(h,rows[11],((29.,2.89,1.23),(33.014,2.77,.973),(40.82,1.83,.687)),912)
    _spurs(h,rows[9],37.,46.2,.677,563)
    rows = _mass(h,_TONGUE,125.,.082,7.27,.352,577,
                 ('shale','serpentine','blue','vein'),.376,True)
    firs += _firs(h,rows[11],((54.3,2.1,1.04),(56.92,4.54,.898)),146)
    _spurs(h,rows[9],52.2,62.2,.746,712)
    objects.append(h.finish())
    return objects,firs,foundation


def build(scene,state='field'):
    """Fit once after Ridge. Control restores the two original landforms."""
    if state not in ('field','control'):
        raise ValueError('Choose field or control')
    group = scene.collection.children.get('T0 · '+_NAME)
    active = state=='field'
    old = [scene.objects.get(key) for key in _OLD]
    if not all(old):
        return dict(state='absent',objects=[],lights=0)
    if not group:
        if not active:
            return dict(state=state,objects=[],lights=0)
        if any(o.hide_render or o.hide_viewport for o in old):
            return dict(state='absent',objects=[],lights=0)
        group = collection(scene,_NAME)
        objects,trees,base = _forms(group,_palette())
        group['firCount'] = trees
        group['houseSeat'] = base
    else:
        objects = list(group.objects)
    for o in old:
        o.hide_render = o.hide_viewport = active
    for o in objects:
        o.hide_render = o.hide_viewport = not active
    return dict(state=state,collection=group.name,objects=[o.name for o in objects],
                replaced=list(_OLD) if active else [],lights=0,trees=group['firCount'],
                foundation=list(group['houseSeat']),
                faces=sum(len(o.data.polygons) for o in objects),
                triangles=sum(len(o.data.loop_triangles) for o in objects))

