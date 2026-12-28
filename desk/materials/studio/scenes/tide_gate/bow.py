"""Swing the existing graduated meridian around the instrument's polar axis.

Fit after the inventory. All graduations and keepers turn with the hoop.
"""
from math import degrees

import bpy
from mathutils import Matrix

from .frame import C
from .inventory import metal, module as inventory


_CARRIER = "T0 · Meridians"
_PRIOR = "tideBowPriorStudy"
_ORIGINAL = .803
_BEARING = -1.10


def _span(mesh):
    """Locate the second complete turning between the fixed circle and the gear."""
    low = mesh["first_face_meridians"]
    high = mesh["first_face_gear"]
    slot = mesh.materials.find(metal.TURNED)
    if slot<0:
        raise ValueError("This option needs the fitted pair of machined meridians")
    # Both toroidal lathes are followed by their own enamel, ticks and screws.
    # Their tool-cut radii are disjoint. The keeper blocks also move with them.
    first = next(i for i in range(low,high)
                 if mesh.polygons[i].material_index==slot
                 and (mesh.polygons[i].center-C).length>.441)
    if not low<first<high or mesh.polygons[first-1].material_index==slot:
        raise ValueError("Unexpected meridian section order")
    return first,high


def _vertices(mesh):
    lo,hi = _span(mesh)
    selected = {i for k in range(lo,hi) for i in mesh.polygons[k].vertices}
    if any(v in selected for f in mesh.polygons if f.index<lo or f.index>=hi for v in f.vertices):
        raise ValueError("The swinging meridian shares vertices with fixed components")
    return selected


def build(scene, *, bearing=_BEARING):
    """Reorient the second existing band. The bearing is in local radians."""
    obj = scene.objects[_CARRIER]
    if _PRIOR in obj:
        raise ValueError("Restore the fitted meridian before changing its bearing")
    original = obj.data
    if obj.get(inventory.STUDY)!=original:
        raise ValueError("Apply the instrument inventory meridians before bow.build")
    selected = _vertices(original)
    rotation = Matrix.Rotation(bearing-_ORIGINAL,3,'Z')
    fitted = original.copy()
    fitted.name = "Tide • Right meridian"
    for i in selected:
        vertex = fitted.vertices[i]
        vertex.co = C+rotation @ (vertex.co-C)
    fitted.update()
    obj[_PRIOR] = original
    obj[inventory.STUDY] = fitted
    obj.data = fitted
    return dict(object=obj.name,bearingRad=bearing,rotationDegrees=degrees(bearing-_ORIGINAL),
                verticesMoved=len(selected),faces=len(fitted.polygons),
                additionalObjects=0,additionalMaterials=0,lights=0)


def restore(scene):
    """Recover the previous inventory study and leave its original shell intact."""
    obj = scene.objects.get(_CARRIER)
    if obj is None or _PRIOR not in obj:
        return False
    fitted,previous = obj[inventory.STUDY],obj[_PRIOR]
    if obj.data==fitted:
        obj.data = previous
    obj[inventory.STUDY] = previous
    del obj[_PRIOR]
    if not fitted.users:
        bpy.data.meshes.remove(fitted)
    return True
