"""Small, local-mm mesh primitives batched per part, finish and edge treatment."""
from collections import defaultdict
from math import atan2, cos, sin, tau
from pathlib import Path

import bpy

FONT = Path(__file__).resolve().parents[5] / "assets/games/wow/fonts/Cinzel.ttf"


def polar(angle, radius):
    """Clockwise from twelve o'clock, in radians."""
    return sin(angle) * radius, cos(angle) * radius


def circle(x, y, radius, count=48, phase=0):
    return [(x + radius * cos(phase + tau * i / count),
             y + radius * sin(phase + tau * i / count)) for i in range(count)]


def contour(first, *segments, samples=12):
    """A closed outline with straight runs and cubic fillets."""
    points = [first]
    for seg in segments:
        if len(seg) == 2:
            points.append(seg)
            continue
        x, y = points[-1]
        a, b, c, d, e, f = seg
        for i in range(1, samples + 1):
            t = i / samples
            u = 1 - t
            points.append((x*u**3 + 3*a*t*u*u + 3*c*t*t*u + e*t**3,
                           y*u**3 + 3*b*t*u*u + 3*d*t*t*u + f*t**3))
    return points[:-1] if points[-1] == first else points


def link(name, parent=None, data=None, origin=(0, 0, 0)):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = origin
    if data is None:
        obj.empty_display_size = 1
    return obj


class Part:
    def __init__(self, parent, definition, origin, materials):
        self.mats = materials
        self.id = definition["id"]
        self.slots = definition["slots"]
        self.obj = link(self.id, parent, origin=origin)
        self.obj["partId"] = self.id
        self.obj["attachmentId"] = definition.get("attachment", "mount.back")
        self.batches = defaultdict(lambda: ([], [], []))
        self.counts = defaultdict(int)

    def _object(self, data, slot, bevel=0, origin=(0, 0, 0)):
        if slot not in self.slots:
            raise ValueError(f"{self.id} cannot bind {slot}")
        self.counts[slot] += 1
        key = f"{self.id}.{slot}.{self.counts[slot]}"
        data.name = key
        data.materials.append(self.mats[slot])
        obj = link(key, self.obj, data, origin)
        obj["pieceId"] = key
        obj["slotId"] = slot
        if bevel:
            edge = obj.modifiers.new("Cut edges", "BEVEL")
            edge.width = bevel
            edge.segments = 3
            edge.harden_normals = True
            edge.use_clamp_overlap = False
            edge.limit_method = "ANGLE"
            obj.modifiers.new("Planar faces", "WEIGHTED_NORMAL").keep_sharp = True
        return obj

    def finish(self):
        for (slot, bevel), (vertices, faces, smooth) in self.batches.items():
            data = bpy.data.meshes.new(self.id)
            data.from_pydata(vertices, [], faces)
            data.polygons.foreach_set("use_smooth", smooth)
            data.update()
            self._object(data, slot, bevel)
        self.batches.clear()

    def mesh(self, verts, polys, slot, bevel=0, smooth=False):
        vertices, faces, shading = self.batches[slot, bevel]
        offset = len(vertices)
        vertices.extend(verts)
        for f in polys:
            faces.append(tuple(i + offset for i in f))
            shading.append(smooth)

    def prism(self, path, z0, z1, slot, bevel=0):
        n = len(path)
        if sum(path[i-1][0]*p[1] - path[i-1][1]*p[0] for i, p in enumerate(path)) < 0:
            path = path[::-1]
        v = [(x, y, z) for z in (z0, z1) for x, y in path]
        f = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
        f.extend([tuple(reversed(range(n))), tuple(range(n, 2*n))])
        self.mesh(v, f, slot, bevel)

    def bar(self, x, y, w, h, z0, z1, slot, bevel=0, angle=0):
        c, s = cos(angle), sin(angle)
        self.prism([(x + u*c + v*s, y - u*s + v*c)
                    for u, v in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))],
                   z0, z1, slot, bevel)

    def lathe(self, x, y, profile, slot, bevel=0, n=None, smooth=True, horizontal=False):
        """Revolve a section in (radius, z) order, from the base up the outside."""
        n = n or (224 if max(r for r, _ in profile) > 10 else 80)
        directions = circle(0, 0, 1, n)
        verts = []
        loops = []
        for r, z in profile:
            loop = len(verts)
            if r:
                loops.append([loop + i for i in range(n)])
                verts.extend((x + a*r, y + b*r, z) for a, b in directions)
            else:
                loops.append([loop] * n)
                verts.append((x, y, z))
        faces = []
        for a, b in zip(loops, loops[1:] + loops[:1]):
            if a[0] == a[1] and b[0] == b[1]:
                continue
            for i in range(n):
                faces.append(tuple(dict.fromkeys((a[i-1], a[i], b[i], b[i-1]))))
        if horizontal:
            verts = [(w, u, v) for u, v, w in verts]
        self.mesh(verts, faces, slot, bevel, smooth)

    def disk(self, x, y, r, z0, z1, slot, bevel=0, inner=0, n=None):
        n = n or (224 if r > 10 else 96 if r > 3 else 56 if r > .7 else 28)
        self.lathe(x, y, [(r, z0), (r, z1), (inner, z1), (inner, z0)],
                   slot, bevel, n, smooth=bool(bevel))

    def band(self, r, inner, z0, z1, slot, bevel=0):
        self.disk(0, 0, r, z0, z1, slot, bevel, inner)

    def bead(self, x, y, r, z, width, slot, n=None):
        n = n or (224 if r > 10 else 96 if r > 3 else 40)
        self.lathe(x, y, circle(r, z, width, 8), slot, n=n)

    def wire(self, path, z, width, slot, closed=False):
        """Round wire along a planar path. For a varying elevation pass (x,y,z) points."""
        n = 8
        points = len(path)
        section = circle(0, 0, width, n)
        v, f = [], []
        for i, p in enumerate(path):
            a = path[i-1] if closed or i else p
            b = path[(i+1) % points] if closed or i+1 < points else p
            tangent = atan2(b[1] - a[1], b[0] - a[0])
            h = p[2] if len(p) > 2 else z
            v.extend((p[0] - u*sin(tangent), p[1] + u*cos(tangent), h + w) for u, w in section)
            if i or closed:
                k = ((i-1) % points) * n
                f.extend((k+j, k+(j+1) % n, i*n+(j+1) % n, i*n+j) for j in range(n))
        if not closed:
            f.extend([tuple(reversed(range(n))), tuple(range(len(v)-n, len(v)))])
        self.mesh(v, f, slot, smooth=True)

    def rim(self, x, y, path, inner, z0, z1, slot, bevel=0, horizontal=False):
        """A varying outer radius, with a circular inner cutout."""
        n = len(path)
        verts = [(x + cos(a)*r, y + sin(a)*r, z)
                 for z, outer in ((z0, True), (z1, True), (z1, False), (z0, False))
                 for a, radius in path for r in (radius if outer else inner,)]
        faces = []
        for k in range(4):
            u, v = k*n, ((k+1) % 4)*n
            faces.extend((u+i, u+(i+1) % n, v+(i+1) % n, v+i) for i in range(n))
        if horizontal:
            verts = [(w, u, v) for u, v, w in verts]
        self.mesh(verts, faces, slot, bevel)

    def knurl(self, x, y, radius, depth, teeth, z0, z1, slot):
        path = [((i+f) * tau / teeth, radius - inset)
                for i in range(teeth)
                for f, inset in ((.05, depth), (.32, 0), (.68, 0), (.95, depth))]
        self.rim(x, y, path, radius-depth*1.6, z0, z1, slot, depth*.12)

    def text(self, body, x, y, z, size, slot, spacing=1.05):
        if not body.strip():
            return
        data = bpy.data.curves.new(self.id, "FONT")
        data.font = bpy.data.fonts.load(str(FONT), check_existing=True)
        data.body = body
        data.align_x = "CENTER"
        data.align_y = "CENTER"
        data.size = size
        data.space_character = spacing
        data.extrude = .017
        data.resolution_u = 5
        self._object(data, slot, origin=(x, y, z))
