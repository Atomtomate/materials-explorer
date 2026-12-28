"""An opt-in luminous centre for Kite. No camera, world, helpers or compositor.

The bright pin and the ribs are subdivisions of the existing opal.
They have the same passive BSDF as the facet each was cut from. Only the
distribution of outward emission on the front changes when Star is active.
"""
from math import hypot

from .. import kite, module


# Outward linear scene RGB, in the same units as Kite. The daylight values
# of Emission Strength remain exactly zero for the entire stone.
ACCENTS = {
    'Pin': (15., 18., 24.),
    'Skirt': (.42, 4., 8.75),
    'Ray': (.04, 8., 15.),
    'Spine': (.20, 6.9, 11.5),
}


def _sockets(m):
    p = m.node_tree.nodes.get('Principled BSDF').inputs
    ink = p['Emission Color'].links[0].from_node
    return ink.inputs[1], p['Emission Strength']


def _cut(mesh):
    """Reuse the two inner rings and the four longer raised compass ribs."""
    v = [p.co.copy() for p in mesh.vertices]
    tip = min(range(len(v)), key=lambda i: v[i].y)
    if abs(v[tip].y + .048) > 1e-6 or len(mesh.polygons) != 160:
        raise ValueError('This cut expects the original Kite stone')
    junction, slots, faces, materials = {}, {}, [], []

    def point(a, b, fraction):
        key = (a, b, fraction)
        if key not in junction:
            junction[key] = len(v)
            v.append(v[a].lerp(v[b], fraction))
        return junction[key]

    def ring(a, radius):
        return point(tip, a, radius / hypot(v[a].x, v[a].z))

    def cardinal(a):
        return min(abs(v[a].x), abs(v[a].z)) < 1e-6

    def emit(a, b, c, accent=None):
        slot = f.material_index
        if accent:
            if (slot, accent) not in slots:
                clone = mesh.materials[slot].copy()
                clone.name = mesh.materials[slot].name + ' ' + accent
                slots[slot, accent] = len(mesh.materials)
                mesh.materials.append(clone)
            slot = slots[slot, accent]
        if (v[b]-v[a]).cross(v[c]-v[a]).dot(f.normal) < 0:
            b, c = c, b
        faces.append((a, b, c))
        materials.append(slot)

    for f in mesh.polygons:
        ids = tuple(f.vertices)
        if tip in ids:
            high, low = sorted((i for i in ids if i != tip), key=lambda i: v[i].y)
            a, b = ring(high, .005), ring(low, .005)
            c, d = ring(high, .008), ring(low, .008)
            emit(tip, a, b, 'Pin')
            if cardinal(high):
                e = point(c, d, .60)
                emit(a, c, e, 'Skirt')
                emit(a, e, b, 'Skirt')
                emit(b, e, d, 'Skirt')
                emit(c, high, e, 'Ray')
                emit(e, high, low)
                emit(e, low, d)
            else:
                emit(a, c, d, 'Skirt')
                emit(a, d, b, 'Skirt')
                emit(c, high, low)
                emit(c, low, d)
            continue
        if mesh.materials[f.material_index].name == module.PREFIX+'Frost':
            high = next(i for i in ids if abs(v[i].y+.031) < 1e-6)
            if cardinal(high):
                flank = next(i for i in ids if abs(v[i].y+.02855) < 1e-6)
                end = next(i for i in ids if i != high and i != flank)
                e = point(high, flank, .48)
                emit(end, high, e, 'Spine')
                emit(end, e, flank)
                continue
        faces.append(ids)
        materials.append(f.material_index)

    mesh.clear_geometry()
    mesh.from_pydata(v, [], faces)
    mesh.polygons.foreach_set('material_index', materials)
    mesh.update()
    return {i: name for (_, name), i in slots.items()}


def _paint(mesh, slots, active, pattern):
    """The two alternative patterns are controls for the same topology."""
    if pattern not in ('pin', 'soft', 'plain'):
        raise ValueError('Expected pin, soft or plain')
    result = dict(cut='lantern', pattern=pattern, pinMm=5., skirtMm=8.,
                  faces=len(mesh.polygons))
    if not active or pattern == 'plain':
        return result

    # Integrate the original per-channel outward target before any change.
    area = kite._area(mesh)
    fixed = {name: sum(area[i] for i, a in slots.items() if a == name) for name in ACCENTS}
    old = {}
    for i, m in enumerate(mesh.materials):
        if m.name.startswith(module.PREFIX+'Table'):
            continue
        ink, power = _sockets(m)
        old[i] = tuple(power.default_value * c for c in ink.default_value[:3])
    target = ACCENTS.copy()
    if pattern == 'soft':
        # Flatten the same total emission over an 8 mm radius to test the pin.
        x, y = fixed['Pin'], fixed['Skirt']
        target['Pin'] = target['Skirt'] = tuple(
            (x*a+y*b)/(x+y) for a, b in zip(ACCENTS['Pin'], ACCENTS['Skirt']))
    ratio = []
    for c in range(3):
        total = sum(area[i]*rgb[c] for i, rgb in old.items())
        keep = sum(area[i]*rgb[c] for i, rgb in old.items() if i not in slots)
        accents = sum(fixed[k]*v[c] for k, v in target.items())
        if not total > accents >= 0 or keep <= 0:
            raise ValueError('Invalid front light budget')
        ratio.append((total-accents)/keep)
    for i, rgb in old.items():
        radiance = target[slots[i]] if i in slots else tuple(x*y for x, y in zip(rgb, ratio))
        ink, power = _sockets(mesh.materials[i])
        gain = max(radiance)
        ink.default_value = (*(c/gain for c in radiance), 1.)
        power.default_value = gain
    result.update(frontScaleRGB=ratio, accentAreaMm2={k:a*1e6 for k, a in fixed.items()})
    return result


def build(scene, state="field", *, bevel="base", pattern="pin"):
    """Build once in place of Kite. The rear table and all eight mounts stay fixed."""
    if bevel == 'cobalt':
        from ..edge import option as builder
    elif bevel == 'pale':
        from ..edge import pale as builder
    elif bevel == 'base':
        builder = kite
    else:
        raise ValueError('Expected base, cobalt or pale for the bevel')
    info = builder.build(scene, state)
    info['bevel'] = bevel
    group = scene.collection.children[info['collection']]
    mesh = group.objects[module.PREFIX+'Wind rose'].data
    info.update(_paint(mesh, _cut(mesh), info['active'], pattern))
    return info
