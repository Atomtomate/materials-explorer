"""Tide Gate T4. Hollow star glass in metres. Only the bench supplies a target."""
from math import atan2, cos, sin, tau, radians

import bpy
from mathutils import Vector

CENTRE = (-.98, -.25, 2.025)
ROTATION = atan2(.98, 3.15)
OUTER, INNER = .398, .382
CROWN, FILM, WATER = 1.52, 1.38, 1.333
THICKNESS = 550 / (4 * FILM)  # nm
STEPS = 144
PITCH = tau / STEPS
# Polar cell, azimuth cell -> contact radius and height in mm. The three
# largest beads sit at the apparent lower-right limb from the jetty.
DEW = {
    (35, 122): (5.0, 6.4), (34, 125): (7.2, 10.1), (35, 127): (2.9, 3.2),
    (34, 130): (5.9, 8.6), (32, 126): (3.4, 3.1), (30, 128): (6.6, 8.2),
    (29, 131): (2.8, 2.4), (27, 126): (4.5, 5.3), (28, 124): (2.3, 1.8),
    (31, 119): (3.8, 4.1), (27, 133): (3.1, 2.6), (33, 85): (4.8, 5.7),
    (29, 87): (2.8, 2.3), (28, 89): (5.3, 6.6), (35, 91): (3.2, 3.5),
}


def _glass(label, index=CROWN, film=0., rough=.018):
    material = bpy.data.materials.new('Glass · ' + label)
    material.use_nodes = True
    tree = material.node_tree
    nodes = tree.nodes
    nodes.clear()
    output = nodes.new('ShaderNodeOutputMaterial')
    surface = nodes.new('ShaderNodeBsdfGlass')
    surface.distribution = 'MULTI_GGX'
    surface.inputs['Color'].default_value = (1, 1, 1, 1)
    surface.inputs['IOR'].default_value = index
    surface.inputs['Roughness'].default_value = rough
    surface.inputs['Thin Film Thickness'].default_value = film
    surface.inputs['Thin Film IOR'].default_value = FILM
    # Straight direct shadows approximate near-normal loss. All camera, glossy
    # and transmission paths still see the dielectric, including the cavity.
    path = nodes.new('ShaderNodeLightPath')
    shadow = nodes.new('ShaderNodeBsdfTransparent')
    loss = ((index - 1) / (index + 1))**2
    shadow.inputs[0].default_value = (1 - loss,) * 3 + (1,)
    mix = nodes.new('ShaderNodeMixShader')
    tree.links.new(path.outputs['Is Shadow Ray'], mix.inputs[0])
    tree.links.new(surface.outputs[0], mix.inputs[1])
    tree.links.new(shadow.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], output.inputs['Surface'])
    for node, x, y in ((path, -520, 440), (surface, -520, 0), (shadow, -520, -300),
                       (mix, -200, 80), (output, 50, 80)):
        node.location = (x, y)
    return material


def _mesh(group, name, verts, faces, materials, slots, flat=()):
    mesh = bpy.data.meshes.new('Glass · ' + name)
    mesh.from_pydata(verts, [], faces)
    for material in materials:
        mesh.materials.append(material)
    mesh.polygons.foreach_set('material_index', slots)
    mesh.polygons.foreach_set('use_smooth', [True] * len(faces))
    for k in flat:
        mesh.polygons[k].use_smooth = False
    mesh.update()
    obj = bpy.data.objects.new(mesh.name, mesh)
    obj.location = CENTRE
    obj.rotation_euler.z = ROTATION
    group.objects.link(obj)
    return obj


def _axis(t, a):
    return Vector((sin(t) * cos(a), -cos(t), sin(t) * sin(a)))


def _depth(i, j):
    # Twenty-four shallow lozenge cuts. Every third cut has a longer return.
    size = .0032 if ((j % STEPS) // 6) % 3 == 0 else .002
    return size * max(0, 3 - abs(i - 23) - abs(j % 6 - 3)) / 3


def _seat(i, j, quad, verts, faces, slots, water, wet):
    """Replace one quad with a circular glass–water join and a dry skirt."""
    t, a = (i + .5) * PITCH, (j + .5) * PITCH
    axis = _axis(t, a)
    x = _axis(t + tau/4, a)
    y = axis.cross(x)
    down = Vector((0, 0, -1))
    down = (down - down.dot(axis) * axis).normalized()
    radius, height = (mm * .001 for mm in DEW[i, j])
    n = 24
    tangent = [x * cos(b * tau/n - radians(135)) + y * sin(b * tau/n - radians(135))
               for b in range(n)]
    start = len(verts)
    for v in tangent:
        verts.append((axis * OUTER + v * radius).normalized() * OUTER)
    centre = len(verts)
    verts.append(axis * OUTER)
    for q in range(4):
        corner = quad[q]
        mid = q * 6 + 3
        faces.append((corner, quad[(q+1) % 4], start + mid))
        slots.append(0)
        for b in range(mid-6, mid):
            v, w = start + b % n, start + (b+1) % n
            faces.extend(((corner, w, v), (centre, v, w)))
            slots.extend((0, 2 if wet else 0))
    if not wet:
        return
    # One shared interface. No second surface, coincident base or air gap.
    # Stretch and tip the crown downward slightly for a hanging bead.
    points, caps = water
    ring = len(points)
    points.extend(verts[start:centre])
    angle = radians(104 if height > radius else 77)
    for layer in range(1, 11):
        alpha = angle * (1 - layer / 10)
        spread = radius * sin(alpha) / sin(angle)
        rise = height * (cos(alpha) - cos(angle)) / (1 - cos(angle))
        nxt = len(points)
        apex = layer == 10
        for v in tangent[:1 if apex else n]:
            base = axis * OUTER + v * spread + down * (.28 * rise)
            points.append(base.normalized() * (OUTER + rise))
        for b in range(n):
            c = (b+1) % n
            caps.append((ring+b, ring+c, nxt) if apex else
                        (ring+b, ring+c, nxt+c, nxt+b))
        ring = nxt


def _build(scene, state, *, facets, film, wet):
    group = bpy.data.collections.new('Glass · Tide Gate')
    scene.collection.children.link(group)
    materials = [_glass('Crown'), _glass('Window', film=film)]
    water = ([], [])
    if wet:
        materials.append(_glass('Wetted crown', CROWN / WATER))
    verts, faces, slots, flat = [], [], [], []
    for outside, radius in ((True, OUTER), (False, INNER)):
        rings = []
        last = STEPS // 2
        for i in range(last + 1):
            ring = []
            for j in range(STEPS if 0 < i < last else 1):
                cut = _depth(i, j) if outside and facets else 0
                ring.append(len(verts))
                verts.append(_axis(i * PITCH, j * PITCH) * (radius - cut))
            rings.append(ring if len(ring) > 1 else ring * STEPS)
        for i in range(last):
            for j in range(STEPS):
                k = (j + 1) % STEPS
                quad = (rings[i][j], rings[i+1][j], rings[i+1][k], rings[i][k])
                if outside and (i, j) in DEW:
                    _seat(i, j, quad, verts, faces, slots, water, wet)
                    continue
                if outside and facets and 20 <= i < 26:
                    if any(_depth(t, a) for t in (i, i+1) for a in (j, k)):
                        flat.append(len(faces))
                face = tuple(dict.fromkeys(quad))
                faces.append(face if outside else face[::-1])
                slots.append(int(outside and i < 20))
    shell = _mesh(group, 'Hollow crown', verts, faces, materials, slots, flat)
    if wet:
        points, caps = water
        _mesh(group, 'Dew', points, caps, [_glass('Water', WATER, rough=.012)],
              [0] * len(caps))
    return dict(state=state, mood=scene.get('tideMood', 'dawn'), centre=list(CENTRE),
                outer_m=OUTER, inner_m=INNER, ior=CROWN, film_nm=film,
                film_ior=FILM, cuts=24 if facets else 0, drops=len(DEW) if wet else 0,
                shell_faces=len(shell.data.polygons), emitters=0)


def build(scene, state='field'):
    """Add the passive shell. No lamps or emission, in any mood."""
    if state not in ('control', 'field'):
        raise ValueError('Expected control or field')
    field = state == 'field'
    return _build(scene, state, facets=field, film=THICKNESS if field else 0, wet=field)
