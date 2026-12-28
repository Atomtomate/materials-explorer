"""Tide Gate T1. Passive banks of suspended droplets in metres.

Only build() belongs to the common scene. The study also uses the two cross
conditions in _banks to separate an angular change from settling.
"""
from typing import NamedTuple


class _Bank(NamedTuple):
    name: str
    centre: tuple
    radii: tuple
    extinction: float
    g: float
    texture: float = 1.0
    albedo: tuple = (.945, .975, .997)


def _banks(low, focused):
    # Reflect the centre about the *same* mid-hull sightline point. The
    # ellipsoids have equal line integrals on this ray (see paths.py).
    f = (8.6 + 3.4) / (14.5 + 3.4)
    z = 1.64 + f * (.65 - 1.64) + (-.18 if low else .18)
    g = .87 if focused else .68
    return (
        _Bank('Skimming drift', (1.8*f, 8.6, z), (3.4, 4.45, .62), .021, g, 0),
        _Bank('Spring lee', (-3.95, 19.45, 1.48), (5.6, 4.22, 1.34), .265,
              .21, 1.52, (.56, .86, .997)),
        _Bank('Outer apron', (-1.6, 35, 1.62), (19, 10.5, 1.47), .075, .49),
        _Bank('Windward strand', (11.7, 24.7, .94), (8.3, 5.85, .79), .024, g),
        _Bank('Sounding strand', (17.95, 43.1, 1.2), (10.4, 10.3, 1.05), .019, g),
        _Bank('Lantern reach', (18.6, 56.9, 3.36), (9.5, 11.6, 3.2), .006, .48, .54),
        _Bank('Far tide', (4, 80, 2.04), (60, 22.5, 1.88), .041, .56, .64),
    )


def _volume(bank):
    import bpy
    mat = bpy.data.materials.new('T1 · ' + bank.name)
    mat.use_nodes = True
    graph = mat.node_tree
    graph.nodes.clear()

    def node(kind, x, y, label):
        n = graph.nodes.new('ShaderNode' + kind)
        n.location = (x, y)
        n.label = label
        return n

    def wire(value, socket):
        if isinstance(value, bpy.types.NodeSocket):
            graph.links.new(value, socket)
        else:
            socket.default_value = value

    def op(name, a, b, x, y, label, vector=False):
        n = node('VectorMath' if vector else 'Math', x, y, label)
        n.operation = name
        wire(a, n.inputs[0])
        wire(b, n.inputs[1])
        return n.outputs[1 if name == 'DOT_PRODUCT' else 0]

    p = node('NewGeometry', -1250, 0, 'Position in metres').outputs['Position']
    d = op('SUBTRACT', p, bank.centre, -1030, 0, 'Offset', True)
    q = op('DIVIDE', d, bank.radii, -820, 0, 'Unit ellipsoid', True)
    r2 = op('DOT_PRODUCT', q, q, -610, 0, 'Squared radius', True)
    edge = op('SUBTRACT', 1., r2, -400, 0, 'Feather')
    edge.node.use_clamp = True
    density = op('MULTIPLY', edge, edge, -190, 0, 'Zero slope at boundary')

    if bank.texture:
        # Wind combs the condensate along X. No screen-space coordinates.
        wind = tuple(bank.texture*k for k in (.27, .31, 1.35))
        uvw = op('MULTIPLY', p, wind, -1030, -340, 'Wind shear', True)
        noise = node('TexNoise', -810, -340, 'Folded wisps')
        noise.noise_dimensions = '3D'
        wire(uvw, noise.inputs['Vector'])
        for key, value in (('Scale', 1.), ('Detail', 2.5), ('Roughness', .56),
                           ('Distortion', .32)):
            wire(value, noise.inputs[key])
        knots = op('SUBTRACT', noise.outputs['Fac'], .36, -565, -340, 'Breaks')
        knots.node.use_clamp = True
        gain = op('MULTIPLY', knots, 5.7, -355, -340, 'Filaments')
        folds = op('MULTIPLY', gain, gain, -145, -340, 'Condensate')
        density = op('MULTIPLY', density, folds, 80, 0, 'Bank × drift')

    sigma = op('MULTIPLY', density, bank.extinction, 295, 0, 'Extinction / m')
    add = node('AddShader', 770, 0, 'Neutral extinction')
    for i, kind in enumerate(('VolumeScatter', 'VolumeAbsorption')):
        n = node(kind, 510, 100-305*i, ('Redirected', 'Lost')[i])
        wire(sigma, n.inputs['Density'])
        wire((*bank.albedo, 1.), n.inputs['Color'])
        if not i:
            n.phase = 'HENYEY_GREENSTEIN'
            wire(bank.g, n.inputs['Anisotropy'])
        wire(n.outputs[0], add.inputs[i])
    out = node('OutputMaterial', 980, 0, 'Passive medium')
    wire(add.outputs[0], out.inputs['Volume'])
    return mat


def _install(scene, banks, state):
    import bpy
    group = bpy.data.collections.new('T1 · Marine air')
    scene.collection.children.link(group)
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
             (2, 3, 7, 6), (3, 0, 4, 7)]
    for bank in banks:
        name = 'T1 · ' + bank.name
        mesh = bpy.data.meshes.new(name)
        rx, ry, rz = bank.radii
        vertices = [(x, y, z) for z in (-rz, rz)
                    for x, y in ((-rx, -ry), (rx, -ry), (rx, ry), (-rx, ry))]
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        obj.location = bank.centre
        obj.display_type = 'WIRE'
        mesh.materials.append(_volume(bank))
        group.objects.link(obj)
    return dict(state=state, mood=scene.get('tideMood', 'dawn'), emitters=0,
                phase='Henyey-Greenstein', units='m', banks=[b._asdict() for b in banks])


def build(scene, state="field"):
    """Build only the mist. Light switches and sources belong to the host."""
    if state not in ('control', 'field'):
        raise ValueError('T1 expects control or field')
    field = state == 'field'
    return _install(scene, _banks(low=field, focused=field), state)
