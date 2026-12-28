"""Optional T7 size grading. Call apply(scene) once after the usual module.build."""
from math import sqrt
from statistics import median

from mathutils import Vector

from .module import layout, PREFIX, MOTES


# Single calibration from the isolated close view. Never fit the current camera.
SCALE = 1.194799239510728


def apply(scene):
    """Redistribute lint area across the same clumps. No new objects or materials."""
    mesh = scene.objects[PREFIX+MOTES].data
    pieces = list(layout())
    if len(mesh.vertices)!=len(pieces)*5 or len(mesh.polygons)!=len(pieces)*4:
        raise ValueError('Expected the T7 folded lint layout')
    typical = median(u.length for _,u,_ in pieces)
    for i,(p,u,v) in enumerate(pieces):
        c = Vector(p)
        grade = sqrt(typical/u.length)
        a,b = (u*grade)*SCALE,(v*grade)*SCALE
        points = (c-a,c+b,c+a,c-.84*b,c+a.cross(b).normalized()*.26*b.length)
        for j,q in enumerate(points):
            mesh.vertices[5*i+j].co = q
    mesh.update()
    return dict(treatment='sorted_lint',pieces=len(pieces),scale=SCALE)
