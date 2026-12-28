"""Spatial controls for the glass shoulder. The delivered module stays untouched."""
from . import module as glass


def shift(mesh, start):
    """Move the 24 facets on the actual exterior grid. Keep wet seats spherical."""
    n = glass.STEPS
    if start not in (50, 55, 60) or n != 144:
        raise ValueError('This cut template needs the original 2.5 degree lattice')
    steps = (start-50)*n//360
    seats = {(i+di,(j+dj)%n) for i,j in glass.DEW for di in (0,1) for dj in (0,1)}
    affected = set()
    clipped = 0
    for i in range(21+steps,26+steps):
        for j in range(n):
            depth = glass._depth(i-steps,j)
            if not depth:
                continue
            if (i,j) in seats:
                clipped += 1
                continue
            k = 1+(i-1)*n+j
            axis = glass._axis(i*glass.PITCH,j*glass.PITCH)
            v = mesh.vertices[k]
            if (v.co - axis * glass.OUTER).length > .000001:
                raise ValueError('Crown topology changed')
            v.co = axis * (glass.OUTER-depth)
            affected.add(k)
    for face in mesh.polygons:
        if affected.intersection(face.vertices):
            face.use_smooth = False
    mesh.update()
    return clipped


def shape(scene, start=55, film=glass.THICKNESS):
    """The control is an uncut, wet shell with the very same window treatment."""
    record = glass._build(scene,'field',facets=False,film=film,wet=True)
    obj = scene.objects['Glass · Hollow crown']
    clipped = shift(obj.data,start) if start else 0
    record.update(startPolarDeg=start, cuts=24 if start else 0,
                  suppressedVertices=clipped, coatedCapDeg=50 if film else 0)
    return record
