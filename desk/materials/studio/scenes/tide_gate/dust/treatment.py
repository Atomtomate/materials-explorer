"""Private bench swatches only. The public builder never imports these treatments."""
from math import sqrt
from random import Random
from statistics import median

import bpy
from mathutils import Vector

from . import module as locker


def _outline(eye,point):
    # Project onto a unit-depth pinhole. Ratios cancel focal length and pixel pitch.
    q = eye @ point
    return (q.x/-q.z, q.y/-q.z)


def _area(eye,parts):
    total = 0
    for p,u,v in parts:
        a,b,c,d = [_outline(eye,p+s) for s in (-u,v,u,-.84*v)]
        total += abs((c[0]-a[0])*(d[1]-b[1])-(c[1]-a[1])*(d[0]-b[0]))/2
    return total


def _loose(parts):
    # Pull each clump apart into roughly 20 µm tapered ribbons. Each keeps
    # its parent direction. The pieces drift apart over a 5 mm span.
    rng = Random(6003)
    for p,u,v in parts:
        n = max(1,round(1.84*v.length/.000020))
        for j in range(n):
            pos = (p+v.normalized()*(j/(n-1)-.5)*.005
                   + u.normalized()*rng.uniform(-.00065,.00065))
            yield pos,u,v/n


def _grade(parts):
    # Tighter size sorting at the felt pads. Close half the gap in log length
    # to the median. Preserve each centre, aspect, tilt and folded profile.
    typical = median(u.length for p,u,v in parts)
    for p,u,v in parts:
        scale = sqrt(typical/u.length)
        yield p,u*scale,v*scale


def apply(scene,kind):
    """Replace only the lint in a fresh 25° measurement stage, before rendering."""
    bpy.context.view_layer.update()
    obj = scene.objects[locker.PREFIX+locker.MOTES]
    eye = scene.camera.matrix_world.inverted() @ obj.matrix_world
    original = [(Vector(p),u,v) for p,u,v in locker.layout()]
    parts = list({'fibre':_loose,'tuft':_grade}[kind](original))
    factor = sqrt(_area(eye,original)/_area(eye,parts))
    parts = [(p,u*factor,v*factor) for p,u,v in parts]
    ratio = _area(eye,parts)/_area(eye,original)
    assert abs(ratio-1)<.0001
    verts,faces = [],[]
    for p,u,v in parts:
        start = len(verts)
        verts.extend((p-u,p+v,p+u,p-.84*v,p+u.cross(v).normalized()*.26*v.length))
        faces.extend((start+i,start+(i+1)%4,start+4) for i in range(4))
    obj.data.clear_geometry()
    obj.data.from_pydata(verts,[],faces)
    obj.data.update()
    assert len(obj.data.materials)==1
    lengths,widths = ([scale*part[i].length for part in parts] for i,scale in ((1,2000),(2,1840)))
    def span(values):
        return [min(values),median(values),max(values)]
    return dict(pieces=len(parts),areaRatio=ratio,linearRescale=factor,
                lengthMM=span(lengths),widthMM=span(widths),
                projectedPxAt720=_area(eye,parts)*(720*80/36)**2)
