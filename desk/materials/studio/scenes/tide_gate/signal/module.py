"""Tide Gate T5. Build only the suspended rose, its scale and their fittings."""
from math import atan2, cos, sin, pi, tau
import bpy
import bmesh
from mathutils import Vector

CENTRE = (-.98, -.25, 2.025)
YAW = atan2(.98, 3.15)
PREFIX = 'Signal · '
IVORY = (.89, .746, .488)
REAR_RGB = (.045, .476, 1)
REAR_GAIN = 10.0
REAR = 5
SCALE = 121


def outline():
    """Counterclockwise when viewed from the jetty. Drawing units are mm."""
    for i in range(16):
        r = (135, 40, 100, 40)[i % 4]
        yield (r*cos(i*pi/8), r*sin(i*pi/8))


def _finish(label, rgb, rough, metal=0, transmission=0, emission=None):
    m = bpy.data.materials.new(PREFIX + label)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = transmission
    if emission is not None:
        color, gain = emission
        # Cycles 'FRONT' sets the sampling strategy. Separately prevent the
        # bright table from shining through the stone into the crown.
        g = m.node_tree
        normal = g.nodes.new('ShaderNodeNewGeometry')
        ink = g.nodes.new('ShaderNodeMixRGB')
        ink.inputs[1].default_value = (*color, 1)
        ink.inputs[2].default_value = (0, 0, 0, 1)
        g.links.new(normal.outputs['Backfacing'], ink.inputs[0])
        g.links.new(ink.outputs[0], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = gain
        if gain:
            m.cycles.emission_sampling = 'FRONT'
    return m


class _Part:
    """Batch small fittings in local U,V,Z. Convert to metres at the mesh."""
    def __init__(self):
        self.xyz, self.faces, self.slots, self.indices = [], [], [], []

    def vertex(self, p):
        self.xyz.append(tuple(c*.001 for c in p))
        return len(self.xyz)-1

    def face(self, mat, *ids):
        if mat not in self.slots:
            self.slots.append(mat)
        self.faces.append(ids)
        self.indices.append(self.slots.index(mat))

    def band(self, mat, a, b):
        for i in range(len(a)):
            self.face(mat, a[i-1], a[i], b[i], b[i-1])

    def wire(self, mat, points, radius, sides=8, peak=None):
        pts = list(map(Vector, points))
        prev = None
        for i, p in enumerate(pts):
            t = (pts[min(i+1, len(pts)-1)] - pts[max(i-1, 0)]).normalized()
            if prev is None:
                axis = t.orthogonal().normalized()
            cross = t.cross(axis).normalized()
            axis = cross.cross(t).normalized()
            row = [self.vertex(p + radius*(cos(j*tau/sides)*axis + sin(j*tau/sides)*cross))
                   for j in range(sides)]
            if prev is None:
                self.face(mat, *reversed(row))
            else:
                self.band(mat, prev, row)
            prev = row
        if peak is None:
            self.face(mat, *row)
        else:
            end = self.vertex(peak)
            for i in range(len(row)):
                self.face(mat, row[i-1], row[i], end)

    def pearl(self, mat, p, r):
        apex = self.vertex((p[0], p[1], p[2]+r))
        foot = self.vertex((p[0], p[1], p[2]-r))
        for j in range(1, 8):
            b = pi*j/8
            row = [self.vertex((p[0]+r*sin(b)*cos(i*pi/8), p[1]+r*sin(b)*sin(i*pi/8),
                                p[2]+r*cos(b))) for i in range(16)]
            if j == 1:
                for i in range(16):
                    self.face(mat, apex, row[i-1], row[i])
            else:
                self.band(mat, row, prev)
            prev = row
        for i in range(16):
            self.face(mat, foot, row[i], row[i-1])

    def link(self, collection, label):
        mesh = bpy.data.meshes.new(PREFIX+label)
        mesh.from_pydata(self.xyz, [], self.faces)
        for mat in self.slots:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index', self.indices)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        obj = bpy.data.objects.new(mesh.name, mesh)
        obj.location = CENTRE
        obj.rotation_euler.z = YAW
        collection.objects.link(obj)
        return obj


def _rose(collection, on):
    # The crown is cut, the back is planar. No point-light surrogate.
    def opal(name, rgb, color, gain):
        return _finish(name, rgb, .155, transmission=.31, emission=(color, gain if on else 0))
    frost = opal('Frost', (.63, .93, 1), (.33, .85, 1), 7)
    ice = opal('Ice', (.08, .55, .91), (.018, .41, 1), 2.45)
    deep = opal('Deep', (.01, .143, .46), (.003, .115, 1), .73)
    edge = opal('Girdle', (.32, .78, .96), (.11, .71, 1), 4.7)
    heart = opal('Heart', (.81, .97, 1), (.68, .94, 1), 12)
    back = opal('Table', (.18, .64, .89), REAR_RGB, REAR_GAIN)
    p = _Part()
    tip = p.vertex((0, -41, 0))
    base = p.vertex((0, REAR, 0))
    cut, rim, table, shoulder = [], [], [], []
    for i, (x, z) in enumerate(outline()):
        f = .77 if i % 2 else .39
        shoulder.append(Vector((x*f, -15 if i % 2 else -28, z*f)))
        cut.append(p.vertex((x*.942, -10 if i % 2 else -6, z*.942)))
        rim.append(p.vertex((x, -2, z)))
        table.append(p.vertex((x, REAR, z)))
    inner = [p.vertex(a) for a in shoulder]
    p.band(edge, cut, rim)
    p.band(deep, rim, table)
    for i in range(16):
        p.face(back, base, table[i], table[i-1])
        a, b = (i-1, i) if i % 2 else (i, i-1)
        splint = p.vertex(shoulder[a].lerp(shoulder[b], .14))
        m, n = (deep, ice) if i % 2 else (ice, deep)
        p.face(heart, tip, inner[a], splint)
        p.face(n, tip, splint, inner[b])
        p.face(frost, cut[a], inner[a], splint)
        p.face(m, cut[a], splint, inner[b])
        p.face(n, cut[a], inner[b], cut[b])
    return p.link(collection, 'Wind rose')


def _suspension(collection, gold, blue):
    poles, p = _Part(), _Part()
    for s in (-1, 1):
        poles.wire(gold, [(0, 0, s*134), (0, 0, s*372.8)], 1.65, 12, (0, 0, s*373))
        p.wire(gold, [(0, 0, s*129), (0, 0, s*150)], 3.7, 12)
        p.pearl(gold, (0, 0, s*148), 7.5)
        p.pearl(blue, (0, -5.8, s*148), 3.4)
        for z in (136, 158, 163, 304, 319, 324):
            p.wire(gold, [(0, 0, s*z), (0, 0, s*(z+2))], 4.1, 12)
        p.pearl(gold, (0, 0, s*312), 7.2)
        p.wire(gold, [(0, 0, s*312), (0, SCALE+4, s*289)], 2.6, 12)
        p.pearl(gold, (0, SCALE+4, s*289), 6.2)
        for d in (-1, 1):
            q = (70.7*d, 1, 70.7*s)
            p.wire(gold, [q, (0, 0, s*204)], .94)
            p.pearl(gold, q, 3.7)
        p.pearl(gold, (0, 0, s*204), 3.8)
        p.pearl(gold, (s*135, 1, 0), 3.8)
    poles.link(collection, 'Polar wires')
    p.link(collection, 'Tensioners')


def _scale(collection, gold, blue):
    m = bpy.data.materials.new(PREFIX+'Ivory')
    m.diffuse_color = (*IVORY, 1)
    m.use_nodes = True
    g = m.node_tree
    g.nodes.remove(g.nodes.get('Principled BSDF'))
    matte = g.nodes.new('ShaderNodeBsdfDiffuse')
    matte.inputs['Color'].default_value = (*IVORY, 1)
    matte.inputs['Roughness'].default_value = 0
    g.links.new(matte.outputs[0], g.nodes.get('Material Output').inputs[0])
    body, p = _Part(), _Part()

    def arc(r, a, depth=0):
        return (-r*cos(a), SCALE-depth, r*sin(a))

    def inner(t):
        return 149+131*t*t

    steps = 120
    for i in range(steps+1):
        t = 2*i/steps-1
        a = t*pi/2
        row = [body.vertex(arc(r, a, v)) for r, v in
               [(inner(t), 0), (299, 0), (299, -9), (inner(t), -9)]]
        if i:
            body.band(m, prev, row)
        else:
            body.face(m, *reversed(row))
        prev = row
    body.face(m, *row)
    body.link(collection, 'Witness')
    for radius, ink, width in [(299, gold, 3.2), (292, blue, .95), (258, blue, 1.05),
                               (254, gold, .75), (None, gold, 2.05)]:
        ts = [(2*i/steps-1) for i in range(steps+1)]
        if radius in (254, 258):
            ts = ts[8:-8]
        p.wire(ink, [arc(radius or inner(t), t*pi/2, .21) for t in ts], width)
    for i in range(-35, 36):
        a = i*pi/72
        long = i % 6 == 0
        length = 32 if long else (21 if i % 3 == 0 else 12)
        length = min(length, 290-inner(i/36)-3)
        p.wire(blue, [arc(292, a, .21), arc(292-length, a, .21)], 1.48 if long else .84)
        if long and abs(i) < 30:
            p.pearl(blue, arc(246, a), 3.1)
            p.pearl(gold, arc(246, a, 2.1), 1.68)
    # Twin ebb traces and a gold constellation between the traces and ticks.
    for s in (-1, 1):
        for j in (0, 1):
            pts = []
            for i in range(65):
                t = i/64
                r = 196+46*t+(7-j*2)*sin(t*5*pi)-8*j
                pts.append(arc(r, s*(.315+.881*t), .22))
            p.wire(blue if not j else gold, pts, 1.5 if not j else .92)
            p.pearl(gold, pts[0], 2.55)
        p.pearl(gold, arc(280, s*1.481), 4.25)
        points = [arc(r, a*s, .3) for r, a in
                  [(221,.185),(213,.278),(229,.388),(219,.504),(232,.605)]]
        p.wire(gold, points, .8)
        for i, xyz in enumerate(points):
            p.pearl(blue, xyz, 3.8 if i == 2 else 2.15)
            if i == 2:
                x, y, z = xyz
                p.wire(gold, [(x-7,y-.25,z), (x+7,y-.25,z)], .9)
                p.wire(gold, [(x,y-.25,z-7), (x,y-.25,z+7)], .9)
                p.pearl(gold, (x,y-2.85,z), 2.05)
    p.link(collection, 'Tidal divisions')


def build(scene, state="field"):
    """Read switches at construction. The control retains all reflective geometry."""
    if state not in ('control', 'field'):
        raise ValueError('Expected control or field')
    mood = scene.get('tideMood', 'dawn')
    on = state == 'field' and bool(scene.get('tideStar', True)) and mood in ('dawn', 'night')
    collection = bpy.data.collections.new(PREFIX+'Tide rose')
    scene.collection.children.link(collection)
    gold = _finish('Fire gilt', (.89, .489, .136), .219, .93)
    blue = _finish('Champleve', (.006, .029, .081), .265, .17)
    _rose(collection, on)
    _suspension(collection, gold, blue)
    _scale(collection, gold, blue)
    return dict(state=state, mood=mood, active=on, centre=list(CENTRE), radius=.135,
                collection=collection.name, rearStrength=REAR_GAIN if on else 0,
                emitter='opal mesh', objects=len(collection.objects))
