"""Dressed with the straight exterior of the recessed source also emitting."""
from collections import Counter
from math import hypot
from scenes.studies.reading_lamp.examples.reflector import study as dressed

CHOICE = 'side'
DEFAULTS = dressed.DEFAULTS.copy()
resolve = dressed.resolve
aim_light = dressed.aim_light
fitting = dressed.fitting


def cylinder(mesh):
    """Locate two complete rings by local coordinates, never by polygon order."""
    points = {}
    for vertex in mesh.vertices:
        x, y, z = vertex.co
        if abs(hypot(x, y) - 8.971) < 1e-5:
            for j, plane in enumerate((-3.57, -.25)):
                if abs(z - plane) < 1e-5:
                    points[vertex.index] = j
    if Counter(points.values()) != {0: 288, 1: 288}:
        raise ValueError('Expected the two exterior rings of the 3.81 mm guard')
    faces, used = [], Counter()
    for face in mesh.polygons:
        ids = tuple(face.vertices)
        if len(ids) != 4 or any(i not in points for i in ids):
            continue
        x, y, _ = face.center
        nx, ny, nz = face.normal
        if (sum(points[i] for i in ids) != 2 or abs(nz) > 1e-5 or
                x*nx + y*ny < .9999*hypot(x, y)):
            raise ValueError('Expected an outward radial quad')
        faces.append(face.index)
        used.update(ids)
    if len(faces) != 288 or set(used) != points.keys() or set(used.values()) != {2}:
        raise ValueError('Incomplete guard cylinder')
    return faces


def apply(root):
    """Share the existing source slot with the cylinder inside the unchanged opal."""
    bulb, = (p for p in root.children_recursive if p.get('partId') == 'bulb')
    mesh = bulb.data
    if (mesh.users != 1 or len(mesh.materials) != 4 or
            mesh.materials[0] != bulb.active_material or mesh.materials[0] == mesh.materials[1]):
        raise ValueError('Expected the dedicated Dressed source mesh')
    faces = cylinder(mesh)
    if any(mesh.polygons[i].material_index != 1 for i in faces):
        raise ValueError('Expected the original ceramic guard')
    for i in faces:
        mesh.polygons[i].material_index = 0
    mesh.update()
    return root


def build(m, settings=None):
    """Drop-in builder for a fresh room before the normal host lighting call."""
    return apply(dressed.build(m, settings))
