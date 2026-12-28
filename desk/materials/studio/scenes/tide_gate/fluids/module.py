"""Tide Gate T6. Local drawing dimensions are millimetres in (U, V, world Z)."""
from math import atan2, cos, pi, sin, tau

import bpy
from mathutils import Matrix

PHI = atan2(.98, 3.15)
FRAME = Matrix.Translation((-.98, -.25, 0)) @ Matrix.Rotation(PHI, 4, 'Z')
PREFIX = "Fluids · "
GLASS, OIL, AQUA = 1.473, 1.46945, 1.33299
OIL_LOSS = (2.5, 24., 85.)     # authored RGB absorption coefficients, m^-1
AQUA_LOSS = (105., 17., 2.)
RUBY_LOSS = (76., 1050., 690.)
FROST = .46
# Centres, outer and inner radii, seat heights and centre/rim of liquid.
COLUMNS = (
    ("Oil", 247, -290, 32, 28, 1278, 1491, 1421, 4.0, OIL, OIL_LOSS),
    ("Aqua", 161, -287, 21, 18, 1278, 1459, 1358, 3.2, AQUA, AQUA_LOSS),
)
# Local offsets from the oil axis, world elevation and radius, mm.
POCKETS = ((-10, -5, 1309, 4.4), (5, -12, 1326, 2.7), (9, -3, 1341, 6.0),
           (-5, -8, 1367, 3.5), (-9, 1, 1376, 1.8), (6, -7, 1398, 2.1))


def _tree(name):
    mat = bpy.data.materials.new(PREFIX + name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    out.location.x = 360
    return mat, tree, out


def _finish(name, rgb, rough, metallic=0., light=0., profile=None):
    mat, tree, out = _tree(name)
    bs = tree.nodes.new('ShaderNodeBsdfPrincipled')
    bs.inputs["Base Color"].default_value = (*rgb, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = rough
    if light:
        bs.inputs["Emission Color"].default_value = (1, .71, .43, 1)
        bs.inputs["Emission Strength"].default_value = light
        if profile:
            axis, stops = profile
            tex = tree.nodes.new("ShaderNodeTexCoord")
            split = tree.nodes.new("ShaderNodeSeparateXYZ")
            ramp = tree.nodes.new("ShaderNodeValToRGB")
            tex.location.x, split.location.x, ramp.location.x = -850,-650,-400
            cr = ramp.color_ramp
            cr.interpolation = 'EASE'
            for t, w in stops:
                el = cr.elements[0] if t==0 else cr.elements[-1] if t==1 else cr.elements.new(t)
                el.color = (w, .71*w, .43*w, 1)
            tree.links.new(tex.outputs['Generated'], split.inputs[0])
            tree.links.new(split.outputs[axis], ramp.inputs[0])
            tree.links.new(ramp.outputs[0], bs.inputs['Emission Color'])
    if metallic:
        # Fine differences in polish follow the casting, including bevels.
        pos = tree.nodes.new('ShaderNodeTexCoord')
        noise = tree.nodes.new("ShaderNodeTexNoise")
        pos.location.x, noise.location.x = -850, -650
        noise.inputs['Scale'].default_value = 260
        noise.inputs['Detail'].default_value = 3
        tree.links.new(pos.outputs['Object'], noise.inputs['Vector'])
        remap = tree.nodes.new('ShaderNodeMapRange')
        remap.location.x = -350
        remap.inputs['To Min'].default_value = rough * .45
        remap.inputs['To Max'].default_value = rough * 1.55
        tree.links.new(noise.outputs['Fac'], remap.inputs[0])
        tree.links.new(remap.outputs[0], bs.inputs['Roughness'])
    tree.links.new(bs.outputs[0], out.inputs[0])
    return mat


def _glass(name, index, loss=None, rough=.018, boundary=False):
    mat, tree, out = _tree(name)
    bs = tree.nodes.new('ShaderNodeBsdfGlass')
    bs.inputs['Color'].default_value = (1, 1, 1, 1)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['IOR'].default_value = index
    if boundary:
        attr = tree.nodes.new("ShaderNodeAttribute")
        attr.attribute_name = 'relativeIOR'
        attr.location.x = -300
        tree.links.new(attr.outputs["Fac"], bs.inputs['IOR'])
    tree.links.new(bs.outputs[0], out.inputs[0])
    if loss:
        # Cycles absorption = density * (1 - socket colour), scene units in m.
        vol = tree.nodes.new('ShaderNodeVolumeAbsorption')
        vol.location.y = -230
        density = max(loss)
        vol.inputs["Color"].default_value = (*(1 - a / density for a in loss), 1)
        vol.inputs["Density"].default_value = density
        tree.links.new(vol.outputs[0], out.inputs['Volume'])
    return mat


class _Parts:
    def __init__(self, scene, name="Twin sight"):
        self.group = bpy.data.collections.new(PREFIX + name)
        scene.collection.children.link(self.group)

    def mesh(self, name, verts, faces, mat, smooth=False, bevel=0):
        data = bpy.data.meshes.new(PREFIX + name)
        data.from_pydata([(x*.001, y*.001, z*.001) for x, y, z in verts], [], faces)
        data.materials.append(mat)
        if smooth:
            data.polygons.foreach_set('use_smooth', [True]*len(faces))
        obj = bpy.data.objects.new(data.name, data)
        self.group.objects.link(obj)
        obj.matrix_world = FRAME
        if bevel:
            mod = obj.modifiers.new("Edge radius", "BEVEL")
            mod.width, mod.segments, mod.harden_normals = bevel*.001, 3, True
        return obj

    def plaque(self, name, centre, size, mat, bevel=0, corner=0):
        x, y, z = centre
        a, b, c = (w/2 for w in size)
        outline = []
        steps = 6 if corner else 0
        for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(steps+1):
                t = (i+j/max(steps, 1))*pi/2
                outline.append((x+sx*(a-corner)+corner*cos(t), z+sz*(c-corner)+corner*sin(t)))
        return self.extrude(name, outline, y+b, y-b, mat, bevel)

    def extrude(self, name, outline, rear, front, mat, bevel=0):
        verts = [(x, y, z) for y in (rear, front) for x, z in outline]
        n = len(outline)
        faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
        faces.extend((i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n))
        return self.mesh(name, verts, faces, mat, bevel=bevel)

    def turn(self, name, centre, profile, mat, axis='z', n=48, caps=True):
        verts, faces = [], []
        _spin(verts, faces, centre, profile, n, axis, caps)
        obj = self.mesh(name, verts, faces, mat, smooth=n>12)
        if n>12:
            obj.data.set_sharp_from_angle(angle=.64)
        return obj


def _spin(verts, faces, centre, profile, n, axis='z', caps=True, inward=False):
    """Radial profiles (radius, axial position), increasing along +Z, -V or +U."""
    x, y, z = centre
    first = len(verts)
    for r, h in profile:
        for i in range(n):
            a, b = r*cos(tau*i/n), r*sin(tau*i/n)
            p, q, s = {'z': (a, b, h), 'face': (a, -h, b), 'u': (h, a, b)}[axis]
            verts.append((x+p, y+q, z+s))
    start = len(faces)
    for j in range(first, len(verts)-n, n):
        for i in range(n):
            a, b = i+j, (i+1)%n+j
            faces.append((a, b, b+n, a+n))
    if caps:
        faces.extend((tuple(reversed(range(first, first+n))), tuple(range(len(verts)-n, len(verts)))))
    if inward:
        faces[start:] = [f[::-1] for f in faces[start:]]


def _column(parts, spec, wall, dyed, rise=True, bubbles=True):
    label, x, y, r, bore, lo, hi, level, lift, index, loss = spec
    lift = lift if rise else 0
    n = 80
    # The gas-facing wall stops exactly at the wetting ring. No phantom air film.
    parts.turn(label+" jacket", (x, y, 0),
               [(r, lo), (r, hi), (bore, hi), (bore, level+lift)], wall, n=n, caps=False)
    verts, faces = [], []
    profile = [(bore, lo), (bore, level+lift)]
    profile += [(bore-d, level+lift*f) for d, f in
                ((.24, .69), (.75, .44), (1.5, .25), (2.8, .10), (4.6, .025), (7, 0))]
    _spin(verts, faces, (x, y, 0), profile, n)
    if bubbles and label == "Oil":
        for dx, dy, z, radius in POCKETS:
            arc = [(radius*sin(t*pi/16), -radius*cos(t*pi/16)) for t in range(1, 16)]
            _spin(verts, faces, (x+dx, y+dy, z), arc, 24, inward=True)
    # Keep one object and one volume shader through the different contacts.
    mat = _glass(label+" liquid", index, loss if dyed else None, .006, True)
    data = parts.mesh(label, verts, faces, mat, True).data
    data.set_sharp_from_angle(angle=.85)
    ior = data.attributes.new('relativeIOR', 'FLOAT', 'FACE')
    ior.data.foreach_set("value", [index/GLASS]*n + [index]*(len(faces)-n))


def _mechanism(parts, on, dyed, rise, bubbles):
    brass = _finish("Turned brass", (.88, .46, .115), .245, .91)
    gold = _finish("Burnished edges", (.97, .655, .24), .16, .94)
    dark = _finish("Blued bronze", (.071, .036, .017), .32, .75)
    copper = _finish("Return pipe", (.74, .235, .084), .28, .9)
    enamel = _finish("Midnight enamel", (.009, .036, .115), .23)
    porcelain = _finish("Porcelain scale", (.88, .77, .50), .32)
    wall = _glass("Clear borosilicate", GLASS)
    # The pilot has an opaline face and two illuminated ceramic rails behind
    # the bores. Only these physical emitting surfaces and the ruby backing glow.
    rail = _finish("Pilot rails", (.88, .92, .91), .45, light=2.1 if on else 0,
                   profile=('X', [(0,.12), (.32,.20), (.47,.77), (.61,.33), (.70,1), (1,.15)]))
    lamp = _finish("Pilot core", (.94, .88, .72), .5, light=4.2 if on else 0,
                   profile=('Y', [(0,1), (.46,.46), (1,.11)]))
    warning = _finish("Warning slit", (.94,.83,.72), .43, light=2.35 if on else 0,
                      profile=('Z', [(0,.055), (.43,.42), (.5,1), (.57,.42), (1,.055)]))
    box, spin = parts.plaque, parts.turn
    box("Mount", (177.5, -222, 1382), (239, 12, 310), brass, 2.5, 26)
    box("Bright lip", (177.5, -229, 1382), (231, 4, 302), gold, 1, 23)
    box("Inlaid bed", (177.5, -232, 1382), (224, 4, 295), enamel, 1.3, 21)
    for x in (79, 276):
        for z in (1248, 1516):
            spin("Slot head", (x, -233, z), [(6, 0), (6, 3), (4.6, 4.4)], brass, "face", 24)
            box("Drive", (x, -237.5, z), (8, .45, 1.25), dark)

    # Inlet coincides with the coordinator's pipe axis at the left shoulder.
    spin("Feed", (53, -260, 1264), [(9, 0), (9, 197)], copper, "u")
    for x in (53, 121, 186, 218):
        spin("Union", (x, -260, 1264), [(11, 0), (12, 1), (12, 9), (11, 10)], gold, "u", 8)
    for spec in COLUMNS:
        label, x, y, r, bore, lo, hi, *_ = spec
        _column(parts, spec, wall, dyed, rise, bubbles)
        mid = (lo+hi)*.5
        box(label+" reflector", (x, -237, mid), (2*r-2, 6, hi-lo), brass, 2, 6)
        box(label+" pilot strip", (x, -241, mid), (2*r-7, 2.5, hi-lo-4), rail, 1, 4)
        box(label+" witness", (x-.52*r, -243, mid), (2,1.3,hi-lo-7), dark, .4)
        spin(label+" stay", (x+r+2.6, y, 0), [(2.25, lo-4), (2.25, hi+4)], gold, n=16)
        for seat, direction in ((lo, -1), (hi, 1)):
            def collar(name, line, mat, n=48):
                path = [(r+dr, h*direction) for dr, h in line]
                spin(label+" "+name, (x, y, seat), path[::direction], mat, n=n)
            box("Bridge", (x, -257, seat+direction*13), (r*1.35, 48, 23), brass, 4, 5)
            collar("gasket", [(1, -.6), (1, 2.4)], dark)
            collar("flange", [(2, 2), (5, 3), (5, 6), (3, 7), (3, 18), (6, 19),
                              (6, 22), (4, 24), (-5, 26), (-9, 29)], brass)
            collar("ferrule", [(3.1, 8), (4.4, 9), (4.4, 16), (3.1, 17)], gold, 12)
            collar("seal", [(-5, 26), (-5, 28)], dark)
            spin("Valve nut", (x, y, seat+direction*32), [(12, -5), (12, 4), (10, 6)], gold, n=6)
    # Ivory rule between the columns with distinct high and low stops.
    box("Rule carrier", (198, -262, 1383), (18, 56, 240), brass, 2.5, 7)
    box("Rule", (198, -291, 1383), (15, 3, 235), porcelain, .8, 6)
    for i in range(21):
        w = (12, 4, 6, 4, 6)[i%5]
        box("Graduations", (204.5-w/2, -292.6, lo+10*i), (w, .5, 1.5 if w>8 else .8), enamel)
    for z, side in ((1421, 1), (1358, -1)):
        tip = [(198+side*dx, z+dz) for dx, dz in ((-6,-4), (12,0), (-6,4))]
        parts.extrude("Index", tip[::side], -293, -295, copper, .4)

    eye = (102, -247, 1400)
    spin("Pilot socket", eye, [(27, -14), (31, 1), (31, 5), (29, 6), (29, 19)], brass, 'face')
    spin("Pilot bezel", eye, [(29, 18), (32, 20), (32, 24), (28, 26)], gold, 'face')
    spin("Pilot button", eye, [(22, 26.1), (22, 28), (18, 32), (10, 37), (5,38)], lamp, 'face')
    cover = _glass("Frosted opal cover", GLASS, rough=FROST)
    # Hollow cap over a white, diffusely reflecting and emitting opal core.
    spin("Opal", eye, [(.5, 41), (7, 40.7), (13, 39.6), (18, 36), (21, 33),
                       (23, 30), (23, 26), (25, 26), (25, 31), (23, 36), (19, 40),
                       (13, 43), (7, 44), (.5, 44.3)], cover, 'face')
    # Five vertical flutes share a continuous absorbing slab.
    box("Tell-tale", (102, -246, 1321), (62, 26, 57), brass, 2, 10)
    box("Tell-tale rim", (102, -260, 1321), (57, 4, 52), gold, 1, 7)
    box("Rebate", (102, -263, 1321), (54, 4, 49), dark, .9, 5)
    box("Warning backing", (102, -265.5, 1321), (49, 1.2, 44), warning)
    ruby = _glass("Ruby", 1.52, RUBY_LOSS, .06)
    outline = [(77, -267), (77, -272)]
    outline += [(77+i*.5, -272-3*sin(pi*i/20)**2) for i in range(1, 101)]
    outline.append((127, -267))
    n = len(outline)
    verts = [(x,y,z) for z in (1299,1343) for x,y in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    faces.extend((i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n))
    parts.mesh("Ruby flutes", verts, faces, ruby, True).data.set_sharp_from_angle(angle=.8)

    # A gilt, eight-point compass rose in the vacant upper quarter.
    star = [(103+r*cos(i*pi/8), 1481+r*sin(i*pi/8)) for i in range(16)
            for r in [(28, 6, 15, 6)[i%4]]]
    parts.extrude("Pole star", star, -234, -237, gold, .48)
    spin("Star boss", (103, -237, 1481), [(5, 0), (5, 2), (3, 4)], copper, 'face', 16)
    for radius in (20, 22):
        spin("Orbit", (103, -234, 1481),
             [(radius-.5,0), (radius+.5,0), (radius+.5,1), (radius-.5,1)], brass, 'face', caps=False)
    for i in range(8):
        t = i*pi/4
        pin = (102+28*cos(t), -270, 1400+28*sin(t))
        spin("Keeper", pin, [(2.4,1), (2.4,4), (1.7,5)], copper, "face", 8)
    # Pair of return fittings tucked behind the upper nuts.
    spin("Return", (161, -257, 1500), [(5,0), (5,86)], copper, "u", 24)
    for x,z in ((161,1480), (247,1508)):
        spin("Union post", (x,-257,0), [(6.5,z-5), (6.5,1510), (4.5,1512)], brass, n=24)
        spin("Shoulder", (x,-257,1500), [(9,-6), (9,6)], gold, n=8)


def _assemble(scene, state="field", *, rise=True, bubbles=True):
    if state not in ("control", "field"):
        raise ValueError("Choose field or control")
    mood = scene.get("tideMood", "dawn")
    on = mood in ("dawn", "night") and bool(scene.get("tidePilot", True))
    parts = _Parts(scene)
    _mechanism(parts, on, state=="field", rise, bubbles)
    return dict(id="fluids", state=state, mood=mood, pilot=on, objects=len(parts.group.objects),
                level_m={c[0]:c[7]*.001 for c in COLUMNS}, oilPockets=len(POCKETS) if bubbles else 0,
                absorption_m_inv={c[0]:list(c[-1]) if state=="field" else [0]*3 for c in COLUMNS})


def build(scene, state="field"):
    """Build the complete fitting. Control removes only the two liquid dyes."""
    return _assemble(scene, state)
