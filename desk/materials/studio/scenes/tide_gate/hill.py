"""Optional detail for the high waterworks. Install after city and gardens.

The roofs and foliage react to natural light. Four recessed panes follow the
existing Watch switch. The only parameter moves glass within a fixed casing.
"""
from math import cos, sin, tau, pi
from random import Random

import bpy
from mathutils import Vector

from .joinery import Hull, X, Y, Z, collection, cubic, torus
from .paint import finish
from .quay import thin


# Coordinates of the shell, balcony cornice and dial in city.py, in metres.
_DOMES = ((Vector((-7.24, 40.55, 12.14)), 2.26, 18),
          (Vector((-4.12, 35.1, 8.86)), .869, 14))
_AXIS = .857
_CLOCK = Vector((-2.84, 45.4, 11.43))
_U = Vector((cos(-.31), sin(-.31), 0))
_F = _U.cross(Z)
_ORIEL = _U*cos(.39)+_F*sin(.39)
_STAIR_EAVE = Vector((-1.456, 46.14, 11.783))
_SETBACK = .068
_CASE = .252
_RADIANCE = 2.4


def _palette(active, pine):
    # Share the host's cut stone, oxide and metals. None of their nodes change.
    keys = ('ivory', 'cream', 'sand', 'honey', 'bronze', 'copper', 'seam',
            'sea', 'blue', 'ink')
    m = {name: bpy.data.materials['City • '+name] for name in keys}
    m['watch'] = finish('Hill · Watch glass', (.012, .038, .074), .158, .28,
                         colour=(1., .391, .097), power=_RADIANCE if active else 0.)
    if pine:
        m['bark'] = bpy.data.materials['City • bark']
        m['shade'] = thin('Hill · Blue pine', (.025, .097, .051), .18)
        m['bough'] = thin('Hill · Pine needles', (.117, .26, .043), .34)
        m['growth'] = thin('Hill · New shoots', (.386, .49, .067), .415)
    return m


def _radial(a):
    return sin(a)*X-cos(a)*Y


def _roof(h, centre, r, large):
    """Model the copper sheets, shutter running gear and recessed return."""
    n = 24 if large else 16
    step = tau/n

    def pt(a, ang, scale):
        return centre+r*scale*(cos(ang)*_radial(a)+sin(ang)*Z)

    # The moving shutter travels between the two heavier ribs. Keep the
    # telescope's clear sector free of transverse joints and bosses.
    for i in range(n):
        if large and i in (0, 1, n-2, n-1):
            continue
        a = _AXIS+i*step
        if _radial(a+.5*step).y > .29:
            continue
        for ang in ((.33, .767, 1.16) if large else (.52,)):
            curve = [pt(a+j*step/3, ang, 1.003) for j in range(4)]
            h.wire('seam', curve, r*.0062, 4)
        if large:
            for ang in (.139, .329):
                p = pt(a+step*.49, ang, 1.008)
                h.sphere('honey' if ang < .2 else 'bronze', p, r*.017, 6, 3)
    if large:
        for side in (-1, 1):
            a = _AXIS+side*2*step
            # A dark gasket between the inner guide and the brass rain lip.
            for key, offset, radius, width in (('bronze', .0, .979, .045),
                                               ('honey', .002, 1.016, .018),
                                               ('seam', .011, .898, .025)):
                h.wire(key, [pt(a+side*offset, .029+j*1.466/15, radius)
                             for j in range(16)], width*r, 7)
            for lat in (.147, .474, .794, 1.15):
                h.pin('copper', pt(a, lat, .895), pt(a, lat, 1.035), .043, 6)
                h.sphere('honey', pt(a, lat, 1.044), .054, 7, 4)
        # Recessed rotating base with a brass lower lip and a row of teeth.
        h.band('bronze', centre-Z*.054*r, r*1.031, r*.023, steps=48, sides=6)
        for i in range(24):
            a = -1.44+i*.136
            d = _radial(a)
            h.box('honey' if i % 4 == 0 else 'seam', centre+d*1.044*r-Z*.03*r,
                  (.087, .108, .142), Z.cross(d), -d)
    else:
        h.band('honey', centre+Z*.069, r*1.008, .026, steps=24, sides=5)
        h.sphere('honey', centre+1.153*r*Z, .065, 8, 4)


def _windows(h, centre, r, count):
    """Deep eyebrows and transoms across the original lit and dark apertures."""
    drum = 1.075*r
    radius = drum*pi/count*.49
    spring = centre-Z*(.297*r+radius)
    for i in range(-count//4, count//4+1):
        a = i*tau/count+.18
        normal = _radial(a)
        u = Z.cross(normal)
        base = spring+normal*drum
        # The pane face sits .0335 drum radii outside the wall. Carry each
        # hood out past the central vertical glazing bar to catch raking sun.
        arch = torus(base+normal*.048*drum, radius*1.197, 0, pi, 9, u, Z)
        h.wire('cream', arch, radius*.156, 5)
        h.box('sand', base+normal*.037*drum, (radius*2.35, .023*drum, .018*drum), u, -normal)
        h.box('honey', base+normal*.048*drum+1.19*radius*Z,
              (.41*radius, .069*drum, .499*radius), u, -normal)
        if r > 1:
            for sign in (-1, 1):
                p = base+normal*.045*drum+sign*radius*1.176*u
                h.pin('sand', p-.439*r*Z, p, .03, 6)


def _clockwork(h):
    """Splayed trunnions seat the armillary. An oriel links it to the stair."""
    c, u, f = _CLOCK, _U, _F
    for side in (-1, 1):
        heel = c+side*.937*u+.832*f+1.431*Z
        high = heel+(.968 if side == 1 else .731)*Z+side*.215*u
        path = cubic(heel, heel+Z*.497, high-.356*Z, high, 7)
        h.wire('bronze', path, [.072-.005*j for j in range(8)], 6)
        h.sphere('honey', high, .078, 8, 4, (.85, .85, 1.38))
        h.pin('honey', high, high+.271*Z, .052, 6, .009)
        # The bearings remain well below the equatorial hoop.
        foot = c+u*(.132+side*.613)+1.644*Z
        end = c+.129*u+2.189*Z
        h.pin('copper', foot, end, .095, 8, .069)
        h.sphere('honey', foot, .105, 8, 4)
        edge = c+side*.955*u+.904*f
        h.pin('bronze', edge-.741*Z, edge+1.18*Z, .045, 7)
        for z in (-.697, .853, 1.096):
            h.sphere('honey', edge+z*Z, .068, 7, 3)
    for a, b, r, top, key in ((1.623, 1.718, .59, .547, 'honey'),
                              (1.718, 1.963, .547, .216, 'sea'),
                              (1.963, 2.018, .235, .204, 'honey')):
        p = c+.129*u
        h.pin(key, p+Z*a, p+Z*b, r, 18, top)
    # Copper awning over the projecting bay on the east wall of the clock.
    p = c+u*1.237+Z*.588
    h.box('cream', p, (.661, 1.031, .118), u, -f)
    h.stack('sea', [[p+u*(s*dx-.084)+f*(t*dy)+Z*z
                     for s, t in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
                    for z, dx, dy in ((.041, .445, .534), (.365, .138, .29))], soft=False)
    h.box('honey', p+.057*Z, (.704, 1.111, .049), u, -f)
    # The low keeper's stair rises out of the terrace behind that bay.
    b = _STAIR_EAVE
    h.box('ivory', b-Z*1.542, (1.184, 1.298, 3.084))
    h.box('cream', b, (1.312, 1.411, .128))
    h.stack('sea', [[b+X*x*d+Y*y*d+Z*z for x, y in ((-1,-1), (1,-1), (1,1), (-1,1))]
                    for z, d in ((.064, .699), (.216, .371), (.26, .199))], soft=False)
    h.box('honey', b+Z*.295, (.413, .413, .089))
    h.sphere('honey', b+.378*Z, .089, 8, 4)


def _openings():
    """Lower sill, outward normal, half width and straight rise of each arch."""
    yield 'Clock oriel', _CLOCK+1.14*_U-.489*Z, _ORIEL, .282, .608
    yield 'Keeper stair', _STAIR_EAVE+X*.268-Y*.649-Z*.834, -Y, .189, .464
    yield 'Upper pier', Vector((4.477, 64.182, 7.985)), -Y, .107, .381
    yield 'Lower pier', Vector((7.55, 64.219, 6.029)), -Y, .107, .381


def _case(h, panes, p, normal, r, rise, setback):
    """Build the masonry around a real hole. Only its recessed back pane emits."""
    u = Z.cross(normal)
    lip = p+_CASE*normal
    glass = lip-setback*normal
    rim = r*.31

    def outline(at, d):
        return [at-u*(r+d)-Z*d, at+u*(r+d)-Z*d,
                *torus(at+rise*Z, r+d, 0, pi, 12, u, Z)]

    # Hollow open-front casing with a continuous reveal to the back wall.
    h.stack('sand', [outline(lip, 0), outline(p-.005*normal, 0),
                     outline(p-.005*normal, rim), outline(lip, rim)], seam=True, soft=False)
    h.wire('honey', outline(lip+.006*normal, .237*rim), .087*r, 5, loop=True)
    h.box('cream', lip-normal*.111-Z*rim, (2.99*r, .355, .29*r), u, -normal)
    h.box('bronze', lip-normal*.104-Z*rim*1.617, (2.58*r, .332, .183*r), u, -normal)
    h.box('honey', lip+Z*(rise+r+rim*.59), (.424*r, .088, .364*r), u, -normal)
    # Thin opaque back and mullions, with no back-light source outside the bay.
    for at, mesh, key in ((glass-.009*normal, h, 'ink'), (glass, panes, 'watch')):
        pts = outline(at, .002)
        mesh.mesh(key, pts, [tuple(range(len(pts)))])
    bar = lip-.016*normal
    h.box('bronze', bar+Z*rise, (r*2.087, .069, r*.166), u, -normal)
    if r > .12:
        h.box('bronze', bar+Z*.5*(rise+r), (r*.175, .058, rise+r*1.095), u, -normal)
    if normal == _ORIEL:
        # A splayed bay opens towards the strait instead of straight east.
        h.box('blue', p-.188*normal+.407*Z, (.736, .368, 1.018), u, -normal)
        for sign in (-1, 1):
            start = p+sign*u*(r*.897)
            h.pin('copper', start-.298*Z, start+.223*normal-.087*Z, .047, 6)


def _needles(h, pine):
    """Break up each broad existing crown with folded sprays on its own twigs."""
    rng = Random(6907)
    mesh = pine.data
    tips = {i for i, mat in enumerate(mesh.materials)
            if mat.name in ('City • sunbud', 'City • needle')}
    count = 0
    for face in mesh.polygons:
        if face.material_index not in tips or face.loop_total != 6 or face.normal.z < .22:
            continue
        p = face.center.copy()
        extent = max((mesh.vertices[i].co-p).length for i in face.vertices)
        if p.z < 7 or extent < .052:
            continue
        young = mesh.materials[face.material_index].name.endswith('sunbud')
        # Cluster into distinct tufts. The same seed picks leaders and breaks
        # on every build, independently of mood or the state of the Watch.
        n = 6 if young else 4
        for j in range(n):
            angle = tau*(j+rng.uniform(-.37, .37))/n
            aim = _radial(angle)
            side = Z.cross(aim)
            start = p+extent*(rng.uniform(.012, .319)*aim-.109*Z)
            end = start+extent*(aim*rng.uniform(.811, 1.446)+Z*rng.uniform(.148, .795))
            key = rng.choice(('bough', 'growth', 'growth') if young else ('shade', 'bough'))
            span = extent*rng.uniform(.242, .468)
            # Five facets share the central fold. The tips stand proud of the
            # old low-poly canopy and admit grazing light through thin foliage.
            ridge = start.lerp(end, .55)+Z*(.46*span)
            left = end-span*aim-side*span
            right = end-span*aim+side*span
            pts = (start, left, end+span*.07*Z, right, ridge,
                   right+span*.53*aim-side*.356*span+Z*.408*span)
            h.mesh(key, pts, ((0, 1, 4), (1, 2, 4), (2, 5, 4), (5, 3, 4), (3, 0, 4)))
            count += 1
        if young and rng.random() < .194:
            q = p+Z*extent*.377
            h.pin('bark', p-.087*Z, q, extent*.069, 4, extent*.034)
            for sign in (-1, 1):
                h.sphere('growth', q+X*(sign*.113*extent), .238*extent,
                         5, 3, (1.33, .767, .64), False)
    return count


def build(scene, state='field', *, setback=_SETBACK):
    """Optional hill fitting. Control retains the deep reveal as an experiment."""
    if state not in ('field', 'control'):
        raise ValueError(f'Unknown hill state {state!r}')
    if state == 'control':
        setback = .224
    if not .057 <= setback <= .236:
        raise ValueError('Keep the glass between the back and the glazing bars')
    if 'City • Meridian clock' not in scene.objects:
        return {'state': 'absent', 'reason': 'city omitted'}
    active = scene.get('tideMood') in ('dawn', 'night') and bool(scene.get('tideWatch', False))
    pine = scene.objects.get('City • Stone pines')
    mats = _palette(active, pine)
    group = collection(scene, 'Hill · The watch stairs')
    h = Hull(group, mats, 'Hill · Copperwork and window reveals')
    panes = Hull(group, mats, 'Hill · Four watch panes', circuit='Watch')
    for centre, r, count in _DOMES:
        _roof(h, centre, r, r > 1)
        _windows(h, centre, r, count)
    _clockwork(h)
    for _, p, normal, r, rise in _openings():
        _case(h, panes, p, normal, r, rise, setback)
    fittings, glass = h.finish(), panes.finish()
    if scene.view_layers[0].lightgroups.get('Watch') is not None:
        glass.lightgroup = 'Watch'
    objects = [fittings, glass]
    sprays = 0
    if pine:
        foliage = Hull(group, mats, 'Hill · Needle sprays')
        sprays = _needles(foliage, pine)
        if sprays:
            objects.append(foliage.finish())
    area = sum(p.area for p in glass.data.polygons)
    return dict(state=state, collection=group.name, watch=active, lights=0,
                setbackM=setback, sprays=sprays, panes=len(glass.data.polygons),
                paneAreaM2=round(area, 6), power=_RADIANCE if active else 0.,
                triangles=sum(len(o.data.loop_triangles) for o in objects),
                objects=[o.name for o in objects])

