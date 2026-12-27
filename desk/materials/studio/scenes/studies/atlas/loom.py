"""Short exposed turns of the two-ply cord and the outer blue silk return."""
from bisect import bisect_right
from math import pi, sin, tau
from random import Random

import numpy as np
from studio import mesh, solid


def _surface(marker):
    """Interpolate along real face edges in the Ribbon UV, in the book frame."""
    data = marker.data
    corners = np.empty(len(data.loops), dtype='i')
    data.loops.foreach_get('vertex_index', corners)
    uv = np.empty((len(corners), 2), dtype='f')
    data.uv_layers['Ribbon'].data.foreach_get('uv', uv.ravel())
    by_vertex = np.empty((len(data.vertices), 2), dtype='f')
    by_vertex[corners] = uv
    rails = {}
    window = []
    # Each underside vertex is followed by its corresponding face vertex.
    # V increases from the tail up to the spine.
    for k in range(len(data.vertices)-1, 0, -2):
        u, v = by_vertex[k]
        p = data.vertices[k].co
        if u == 0 and p.z > 85 and p.y > 3:
            window.append(float(v))
        if abs(u) >= 6.5:
            rails.setdefault(round(float(u), 2), []).append((float(v), k))

    def at(u, v):
        line = rails[u]
        j = bisect_right(line, (v, len(data.vertices)))
        a, b = line[j-1], line[j]
        t = (v-a[0])/(b[0]-a[0])
        p, q = data.vertices[a[1]].co, data.vertices[b[1]].co
        point = p.lerp(q, t)
        below = data.vertices[a[1]-1].co.lerp(data.vertices[b[1]-1].co, t)
        return point, (point-below).normalized(), (p-q).normalized()

    return at, min(window), max(window)


def _thread(name, pigment, gloss):
    mat = solid('Atlas · ' + name, pigment, 0, gloss)
    inputs = mat.node_tree.nodes['Principled BSDF'].inputs
    inputs['Specular IOR Level'].default_value = .265
    inputs['Sheen Weight'].default_value = .072
    inputs['Sheen Tint'].default_value = (*pigment, 1)
    return mat


def add_detail(marker, values, add):
    """Seat individual twists on the raised face, leaving the mount and tail alone."""
    at, lo, hi = _surface(marker)
    rng = Random(737)
    verts, faces, slots, roots = [], [], [], []

    def ply(points, slot, side):
        # A tapered closed strand, terminating at the existing weave.
        first = len(verts)
        roots.append(first)
        verts.extend(points)
        end = len(verts)-1
        for k in range(first+1, end, 4):
            for i in range(4):
                a = k+i
                b = k+(i+side)%4
                if k == first+1:
                    faces.append((first, b, a))
                if k+4 == end:
                    faces.append((a, b, end))
                else:
                    faces.append((a, b, b+4, a+4))
        slots.extend([slot]*(len(faces)-len(slots)))

    for side in (-1, 1):
        for slot, path in [(0, (6.51, 6.64, 6.79, 6.94, 7.07)),
                           (1, (6.51, 6.64, 6.79, 6.94, 7.07)),
                           (2, (7.35, 7.63, 7.81, 7.94))]:
            # Match the direction and pitch of the two mirrored cord masks.
            centre = 7.68 if slot == 2 else 6.79
            phase = (.5*pi - centre*4.8 - .365)/tau + (.5 if slot == 1 else 0)
            for repeat in range(int(lo/1.29), int(hi/1.29)+9):
                v = (repeat + phase)*1.29 + .052*sin(.47*repeat+side)
                if not lo < v < hi:
                    continue
                fade = min(1., (v-lo)/7, (hi-v)/8)
                h = (.068 if slot == 2 else .098)*(.26+.74*fade)*rng.uniform(.89, 1.11)
                spread = rng.uniform(.099, .143)
                points = []
                for j, u in enumerate(path):
                    p, n, tangent = at(u*side, v+(centre-u)*1.29*4.8/tau)
                    foot = p + .009*n
                    if j in (0, len(path)-1):
                        points.append(foot)
                    else:
                        arc = sin(pi*j/(len(path)-1))
                        mid = foot + n*(h*arc*.53)
                        points.extend((foot, mid-tangent*spread*arc,
                                       foot+n*h*arc, mid+tangent*spread*arc))
                ply(points, slot, side)

        # A few fine broken ends bend out of the turned edge, with the
        # occasional pair still lying nearly parallel after the break.
        for i in range(10):
            v = lo + (hi-lo)*(i+rng.uniform(.25, .75))/10
            for k in range(1 + int(i in (2, 7))):
                p, n, tangent = at(side*8., v-.21*k)
                across = n.cross(tangent)*side
                foot = p + .008*n
                reach = rng.uniform(.38, 1.03)
                lean = rng.uniform(.14, .41)
                rise = rng.uniform(.11, .33)
                # The second filament follows the lower side of the break.
                if k:
                    reach, lean, rise = companion
                else:
                    companion = (1.08*reach, .73*lean, .72*rise)
                points = [foot]
                for j in range(1, 6):
                    t = j/5
                    q = (foot + tangent*(reach*t) + across*(lean*t*(2-t))
                         + n*(rise*t*(1+.37*sin(pi*t))))
                    if j == 5:
                        points.append(q)
                    else:
                        radius = .019*(1-.83*t)
                        points.extend((q+n*radius, q+across*radius, q-n*radius, q-across*radius))
                ply(points, 2, -side)

    blue = _thread('Turned silk', (.023, .054, .15), .42)
    if values['ribbon'] == 'corded':
        high = _thread('Ochre ply', (.655, .371, .124), .33)
        low = _thread('Amber ply', (.257, .117, .025), .39)
    else:
        high, low = blue, _thread('Indigo ply', (.004, .013, .063), .44)
    obj = mesh('Atlas · Bound selvages', verts, faces, high, True)
    obj.data.materials.append(low)
    obj.data.materials.append(blue)
    obj.data.polygons.foreach_set('material_index', slots)
    obj['roots'] = roots
    add(obj, 'selvages', 'ribbon')
