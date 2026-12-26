"""One bench at the left sash. Trial scenery in millimetres, independent of the station.

The station's front is +Z, its top is +Y. All added forms are solids or
curves in that frame. The camera, assembly, light rig and output belong
to the caller.
"""
from math import atan2, cos, radians, sin, tau
from random import Random

import bpy
from mathutils import Vector

import studio
from library.materials.stock import Surface

PREFIX = "Window · "
TOP = -35.0
UP = Vector((0, 1, 0))


class Finish(Surface):
    """Reuse the stock node arithmetic without registering scenery as panel stock."""

    def __init__(self, label):
        self.material = studio.solid(PREFIX + label, (.08, .08, .08))
        self.tree = self.material.node_tree
        self.bs = self.tree.nodes["Principled BSDF"]
        self.out = self.tree.nodes["Material Output"]
        self.object = self.node("TexCoord").outputs["Object"]
        self.geo = self.node("NewGeometry").outputs
        self.style = "physical"

    def grain(self, lengths, detail=2.5, distortion=0):
        coord = self.vector("MULTIPLY", self.object, tuple(1 / k for k in lengths))
        return self.noise(1, detail, coord, distortion)

    def cut(self, field, threshold, slope):
        return self.linear(field, slope, -threshold * slope, True)


def oak(label, dark=False):
    """Lengthwise growth bands, broken pores, worn wax and exposed fibres."""
    g = Finish(label)
    cut = g.grain((145, 8, 24), 3.8, .26)
    ring = g.grain((120, 4.8, 13.2), 3.5, .47)
    streak = g.grain((33, 1.45, 4.6), 2.8, .21)
    warp = g.add(g.mul(cut, 27), g.mul(ring, 8))
    phase = g.add(warp, g.dot(g.object, (0, 2.32, .91)))
    late = g.cut(g.math("SINE", phase), .25, 1.94)
    grain = g.linear(g.add(cut, g.add(ring, streak)), 1.87, -2.29, True)
    low = (.009, .004, .002, 1)
    high = (.092, .041, .018, 1) if dark else (.173, .074, .029, 1)
    base = g.mix(grain, low, high)
    base = g.mix(g.mul(late, .54), base, low)
    pores = g.cut(g.grain((7.2, .24, .58), 2.5), .571, 6)
    base = g.mix(g.mul(pores, .67), base, (.009, .004, .002, 1))
    # Coarse and fine broken fibres stay attached to the timber, including
    # the rounded front of the bench seen almost edge-on from the panel.
    scuffs = g.grain((8, 1.37, 3.74), 3.8, .38)
    nicks = g.cut(scuffs, .609, 12.8)
    edge = g.cut(g.geo["Pointiness"], .507, 12.5)
    rub = g.linear(g.add(nicks, g.mul(edge, scuffs)), .76, 0, True)
    timber = g.mix(rub, base, (.31, .155, .065, 1))
    height = g.add(g.add(streak, g.mul(ring, .52)), g.linear(g.add(pores, nicks), -.83, 0))
    if not dark:
        # A continuous support plane with shallow open joints at 92 mm intervals.
        z = g.dot(g.object, (0, 0, 1))
        jitter = g.linear(g.noise(4.6), 2.65, -1.32)
        edge = g.math("PINGPONG", g.add(z, jitter), 46)
        seam = g.linear(edge, -1.15, 1.89, True)
        split = g.linear(edge, -.63, 1.91, True)
        timber = g.mix(g.mul(split, .38), timber, (.302, .141, .046, 1))
        timber = g.mix(seam, timber, (.007, .002, .001, 1))
        height = g.add(height, g.linear(seam, -2.8, 0))
    g.relief(g.add(height, g.mul(late, -.34)), .41, .61)
    g.put("Coat Roughness", .42)
    g.finish(timber, g.linear(g.add(streak, scuffs), .42, .082, True), 0, .064)
    return g.material


def plaster():
    g = Finish("Mineral wash")
    fine = g.noise(1.33, 2.7)
    scale = g.add(g.mul(g.noise(57, 5.4, distortion=.61), .74), g.mul(g.noise(12), .26))
    patch = g.add(scale, g.linear(fine, .121, -.0605))
    layer = g.cut(patch, .577, 66)
    lip = g.cut(patch, .56, 48)
    green = g.mix(g.cut(scale, .275, 3.42), (.103, .131, .109, 1), (.233, .302, .241, 1))
    chalk = g.mix(fine, (.216, .185, .156, 1), (.46, .418, .335, 1))
    exposed = g.mix(lip, green, (.164, .127, .082, 1))
    g.relief(g.add(fine, g.add(g.mul(lip, -1.16), g.mul(layer, .7))), .34, .58)
    g.finish(g.mix(layer, exposed, chalk), .83)
    return g.material


def paint():
    g = Finish("Verdigris sash")
    g.object = g.geo["Position"]
    paint = g.noise(5.9, 4)
    chips = g.cut(g.add(paint, g.linear(g.geo["Pointiness"], 1.1, -.55)), .661, 12)
    base = g.mix(paint, (.014, .029, .028, 1), (.047, .093, .079, 1))
    g.relief(g.add(paint, g.mul(chips, -.42)), .14, .44)
    g.finish(g.mix(chips, base, (.097, .073, .052, 1)), g.linear(chips, .24, .397), 0, .105)
    return g.material


def alloy(label, metal, tarnish, polish):
    g = Finish(label)
    stains = g.noise(3.41, 3.3, distortion=.27)
    cuts = g.noise(.38, 1.8)
    deposit = g.cut(g.add(stains, g.mul(cuts, .29)), .624, 3.4)
    g.relief(cuts, .014, .31)
    g.finish(g.mix(deposit, (*metal, 1), (*tarnish, 1)), g.linear(deposit, .26, polish),
             g.linear(deposit, -.41, 1))
    return g.material


def glazing(sash=False):
    """Thin transmission with a reflected room and a little grime at the sash."""
    g = Finish("Rain glass" if sash else "Crown glass")
    rough = .19 if sash else .044
    g.finish((.943, .989, 1, 1), rough)
    reflection = g.node("BsdfAnisotropic", (.934, .987, 1, 1), rough).outputs[0]
    direct = g.node("BsdfTransparent", (.916, .965, .972, 1)).outputs[0]
    spec = g.node("Fresnel", 1.47).outputs[0]
    if sash:
        rain = g.grain((2.3, 10.1, 2.83), 4, .44)
        spec = g.add(g.mul(spec, .53), g.linear(rain, .29, -.062))
        bump = g.node("Bump", .4, .37)
        g.wire(bump.inputs["Height"], rain)
        g.wire(reflection.node.inputs["Normal"], bump.outputs[0])
    else:
        refraction = g.node("BsdfRefraction", (.919, .978, .987, 1), rough, 1.47).outputs[0]
        direct = g.node("MixShader", .25, direct, refraction).outputs[0]
    g.wire(g.out.inputs["Surface"], g.node("MixShader", spec, direct, reflection).outputs[0])
    return g.material


def finishes():
    return {
        "oak": oak("Worn oak"), "dark": oak("Stained oak", True), "sash": paint(),
        "wall": plaster(), "pane": glazing(True), "glass": glazing(),
        "brass": alloy("Turned brass", (.73, .453, .186), (.137, .056, .016), .232),
        "bronze": alloy("Browned metal", (.299, .157, .062), (.055, .029, .015), .303),
        "steel": alloy("Tempered steel", (.391, .46, .504), (.052, .044, .043), .245),
        "black": studio.solid(PREFIX+"Blued steel", (.018, .019, .022), .52, .31),
        "cork": studio.solid(PREFIX+"Cork", (.119, .051, .022), 0, .82),
    }


def box(name, at, size, material, edge=.25):
    obj = studio.box(PREFIX + name, at, size, material, edge)
    if edge:
        obj.modifiers.new("Flat faces", "WEIGHTED_NORMAL").keep_sharp = True
    return obj


def basis(axis):
    axis = Vector(axis).normalized()
    u = axis.orthogonal().normalized()
    return axis, u, axis.cross(u)


def turn(label, start, axis, profile, mat, n=64, sleeve=False):
    """Turn a radial profile along an arbitrary tool axis. Pairs are station, radius."""
    axis, u, v = basis(axis)
    origin = Vector(start)
    verts, faces, loops = [], [], []
    directions = [cos(i*tau/n)*u + sin(i*tau/n)*v for i in range(n)]
    for t, r in profile:
        loops.append(len(verts))
        p = origin + axis*t
        verts.extend(p + r*d for d in directions)
    if sleeve:
        loops.append(0)
    else:
        faces.extend([tuple(reversed(range(n))), tuple(range(loops[-1], loops[-1]+n))])
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            j = (i+1) % n
            faces.append((a+i, a+j, b+j, b+i))
    obj = studio.mesh(PREFIX+label, verts, faces, mat, smooth=True)
    obj.data.set_sharp_from_angle(angle=radians(38))
    return obj


def trim(name, start, axis, a, b, radius, mat, edge=.085):
    return turn(name, start, axis,
                [(a, radius-edge), (a+edge, radius), (b-edge, radius), (b, radius-edge)], mat)


def sash(m):
    # The window is to the left of the panel. Keep its opening across the
    # existing 8200 K key. Only the muntins and case cast window shadows.
    before = set(bpy.context.scene.objects)
    frame = m["sash"]
    box("Window sill", (-111, -29, -15), (30, 12, 390), frame, 1.14)
    box("Sill lip", (-97.3, -25.6, -15), (5, 5, 390), frame, .79)
    box("Window jamb", (-111, 80, -196), (22, 210, 24), frame, .9)
    box("Architrave", (-100, 80, -197), (5, 210, 14), frame, .69)
    box("Lower rail", (-115, -18.4, -10), (10, 9.2, 371), frame, .74)
    for z in range(-175, 181, 62):
        box("Glazing bar", (-114.6, 70, z), (5, 168, 3.8), frame, .65)
        box("Glazing bead", (-112.5, 70, z), (2.42, 168, 1.78), m["bronze"], .31)
    for y in range(24, 155, 44):
        box("Crossbar", (-114.6, y, -10), (4.92, 3.85, 370), frame, .63)
        box("Crossbar bead", (-112.7, y, -10), (2.34, 1.83, 370), m["bronze"], .27)

    def plane(label, x, material):
        obj = studio.mesh(PREFIX+label, [(x, -200, -1450), (x, 520, -1450),
                                          (x, 520, 200), (x, -200, 200)], [(0, 1, 2, 3)], material)
        obj.visible_shadow = False
        return obj

    plane("Wavy pane", -117.3, m["pane"])
    sky = Finish("Pale winter sky")
    cloud = sky.cut(sky.noise(82, 4), .36, 3.9)
    color = sky.mix(cloud, (.298, .437, .59, 1), (.79, .93, 1, 1))
    sky.wire(sky.out.inputs["Surface"], sky.node("Emission", color, 1.52).outputs[0])
    sky.material.cycles.emission_sampling = 'NONE'
    distance = plane("Distant sky", -265, sky.material)
    distance.visible_diffuse = False
    # Sparse branches beyond the panes give the defocused opening some depth.
    bark = studio.solid(PREFIX+"Branch", (.123, .134, .137), 0, .87)
    bs = bark.node_tree.nodes["Principled BSDF"]
    bs.inputs["Emission Color"].default_value = (.31, .392, .45, 1)
    bs.inputs["Emission Strength"].default_value = .73
    bark.cycles.emission_sampling = 'NONE'
    rng = Random(31)

    def branch(pos, heading, length, width, level):
        here = Vector(pos)
        points = [tuple(here)+(1,)]
        for i in range(3):
            heading += rng.uniform(-.24, .24)
            here += Vector((0, cos(heading), sin(heading)))*length/3
            points.append(tuple(here)+(1-.18*(i+1),))
        twig = studio.tube(PREFIX+"Bare branch", points, width, bark)
        twig.visible_shadow = False
        if level:
            for side in (-1, 1):
                branch(here, heading+side*rng.uniform(.22, .61), length*.77, width*.52, level-1)

    for z, lean in [(-209, .44), (-446, .09), (-285, -.52), (-508, -.34)]:
        branch((-204, -86, z), lean, 87, 2.86, 4)
    group = bpy.data.objects.new(PREFIX+"Left corner", None)
    bpy.context.scene.collection.objects.link(group)
    for obj in set(bpy.context.scene.objects) - before - {group}:
        obj.parent = group
    group.location.x = -18


def scores():
    """Sparse directional cuts and patches of rubbed-through varnish.

    Each incision has a tapered, irregular edge. Small clusters are oriented
    together where a tool has slipped across the grain several times.
    """
    random = Random(107)
    palette = [
        studio.solid(PREFIX+"Split grain", (.013, .006, .002), rough=.69),
        studio.solid(PREFIX+"Dry grain", (.208, .105, .042), rough=.54),
        studio.solid(PREFIX+"Fresh cut", (.374, .211, .093), rough=.51),
    ]
    batches = [([], []) for _ in palette]
    for _ in range(104):
        x = random.uniform(-119, 113)
        z = random.uniform(22, 262)
        angle = random.uniform(-.135, .135) if random.random() < .77 else random.uniform(-1.3, 1.3)
        direction = Vector((cos(angle), 0, sin(angle)))
        side = Vector((-sin(angle), 0, cos(angle)))
        count = random.choice([1, 2, 4, 6])
        for k in range(count):
            center = Vector((x, TOP+.014+k*.003, z)) + side*k*.86 + direction*random.uniform(-4, 4)
            reach = random.uniform(1, 7.6) * random.uniform(.6, 1.37)
            if center.z+abs(reach*direction.z) > 259:
                continue
            width = random.uniform(.165, .62)
            verts, faces = batches[random.choice([0, 0, 1, 1, 1, 2])]
            i = len(verts)
            verts.extend([center-direction*reach, center+side*width*.62-direction*reach*.33,
                          center+side*width*.38+direction*reach*.57, center+direction*reach,
                          center-side*width*.43+direction*reach*.43, center-side*width*.58])
            faces.append(tuple(range(i, i+6)))
    for (verts, faces), material in zip(batches, palette):
        obj = studio.mesh(PREFIX+"Worn varnish", verts, faces, material)
        obj.visible_shadow = False


def room(m):
    bench = box("Oak bench", (0, TOP-23, 28), (570, 46, 472), m["oak"], 2.8)
    box("Lime plaster", (90, 60, -213), (440, 265, 10), m["wall"], .5)
    box("Back rail", (51, -31, -204.5), (338, 8, 7), m["dark"], .71)
    scores()
    sash(m)

    # A shallow shelf leaves a quiet gap above the gauge. The tools and
    # glassware behind the subject are intentionally well off the focal plane.
    box("Shelf", (137, 80, -169), (212, 7, 78), m["dark"], .91)
    box("Shelf bead", (137, 79, -130), (211, 2.4, 1.5), m["bronze"], .51)
    for x in (47, 201):
        box("Wall cleat", (x, 66.5, -203), (12, 21, 10), m["dark"], 1.2)
        box("Shelf brace", (x, 73, -170), (10, 7, 64), m["dark"], 1.18)
        studio.tube(PREFIX+"Scroll support",
                    [(x, 59, -198), (x, 63, -177), (x, 66, -158), (x, 70, -144)], 2.46, m["bronze"])

    chest = (139, 93.5, -167)
    box("Parts chest", chest, (64, 20, 40), m["dark"], 1.24)
    box("Chest cover", (139, 104.6, -167), (65, 3, 41), m["dark"], .76)
    box("Chest escutcheon", (139, 95, -146.7), (9, 6, 1.2), m["brass"], .44)
    trim("Lock", (139, 95, -146.2), (0, 0, 1), 0, .9, 1.06, m["bronze"])

    stand = (76, 83.5, -159)
    trim("Display stand", stand, UP, 0, 4.4, 18, m["dark"], .68)
    trim("Gilt rim", stand, UP, 4.4, 5.4, 16.9, m["brass"])
    turn("Spindle", stand, UP, [(5.4, 9), (7, 9), (8, 4), (13, 3.2), (14, 6.4),
                                (15, 6.4), (16, 2.3), (24, 1.8), (26, .68)], m["brass"])
    dome = [(5.4, 15.6), (19, 15.6)] + [(19+15.6*sin(i*tau/64), 15.6*cos(i*tau/64)) for i in range(1, 16)]
    turn("Specimen bell", stand, UP, dome, m["glass"]).visible_shadow = False
    return bench


def loupe(m):
    base = Vector((163, TOP, -142))
    turn("Loupe base", base, UP,
         [(0, 15), (.8, 16), (4.6, 16), (5.6, 14.6), (5.7, 9.5)], m["dark"])
    turn("Loupe column", base, UP,
         [(5.7, 10), (6.6, 10), (7.4, 9), (8, 5), (10, 4), (13, 3.8),
          (14, 2.8), (41, 2.8), (42, 3.6), (47, 3.6), (48, 2.8), (56, 2.8)], m["bronze"])
    for h in (7.6, 13.8, 42.5, 47.8):
        trim("Column collar", base, UP, h, h+.76, 4.4, m["brass"])
    pivot = base + UP*56
    studio.ball(PREFIX+"Pivot", pivot, 4.9, m["bronze"])
    trim("Pivot screw", pivot, (0, 0, 1), 3.9, 6, 2.8, m["brass"])
    center = Vector((131, 30, -133))
    reach = center-pivot
    trim("Loupe arm", pivot, reach, 2.2, reach.length-13.2, 1.94, m["bronze"])
    trim("Loupe hinge", pivot, reach, 10, 13, 3.5, m["brass"])
    normal = Vector((.21, .29, .934)).normalized()
    turn("Loupe bezel", center, normal,
         [(-2, 14.83), (-1.6, 15.4), (1.72, 15.4), (2, 14.8),
          (2, 13.7), (1.62, 13.4), (-2, 13.4)], m["brass"], sleeve=True)
    turn("Loupe lens", center, normal,
         [(-3, .46), (-2.67, 6.7), (-1.93, 10), (-1, 13.5), (1, 13.5),
          (1.93, 10), (2.67, 6.7), (3, .46)], m["glass"]).visible_shadow = False
    bottle = Vector((113, TOP, -152))
    turn("Parts bottle", bottle, UP, [(0, 9.9), (1, 11), (19, 11), (21, 10),
                                      (24, 5.6), (27, 5.6), (27, 6.3), (29, 6.3)],
         m["glass"]).visible_shadow = False
    trim("Stopper", bottle, UP, 27.1, 32, 5.45, m["cork"], .26)
    for i, (x, z) in enumerate([(0, 6), (-5, -2), (4, -4)]):
        for j in range(3+i):
            trim("Spare pinion", bottle+Vector((x, 0, z)), UP, 1+j*2.7, 3.7+j*2.7,
                 3.12 if j % 2 else 2.55, m["bronze"] if j == 1 else m["brass"], .18)


def grip(start, axis, mat):
    """Two interlaced rows of diamond teeth, individually cut into the handle."""
    axis, u, v = basis(axis)
    verts, faces = [], []

    def point(t, angle, radius):
        return start + axis*t + (cos(angle)*u+sin(angle)*v)*radius

    count = 18
    pitch = tau/count
    for i in range(33):
        t = 8.6+i*.59
        for j in range(count):
            angle = pitch*(j+.5*(i % 2))
            base = len(verts)
            for radius, scale in [(2.718, 1), (3.034, .16)]:
                for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                    verts.append(point(t+.59*x*scale, angle+pitch*.5*y*scale, radius))
            for k in range(4):
                a, b = base+k, base+(k+1)%4
                faces.append((b, a, a+4, b+4))
            faces.append((base+7, base+6, base+5, base+4))
    studio.mesh(PREFIX+"Cross-knurl", verts, faces, mat)


def driver(m):
    start = Vector((-89, TOP+3.26, 142))
    axis = Vector((.695, 0, .719)).normalized()
    turn("Driver handle", start, axis,
         [(0, 2.74), (.49, 3.26), (3.05, 3.26), (3.5, 2.84), (5, 2.84),
          (5.15, 3.1), (7.56, 3.1), (8.02, 2.754), (28, 2.754), (28.2, 3.05),
          (30, 3.26), (32.7, 3.26), (33.4, 2.44), (37, 2.25), (37.5, 1.86)], m["bronze"])
    for a, b, r in [(.57, 2.82, 3.255), (5.3, 5.9, 3.16), (7.1, 7.65, 3.13),
                    (28.39, 29.03, 3.22), (33.37, 34.18, 2.52), (36.2, 36.88, 2.37)]:
        trim("Brass ferrule", start, axis, a, b, r, m["brass"])
    grip(start, axis, m["brass"])
    turn("Blade shank", start, axis, [(37.2, 1.26), (39, 1.2), (56, .968), (57.6, .91)], m["steel"])
    side = axis.cross(UP)
    points, faces = [], []
    for t, w, h in ((56.5, .76, .68), (59, 1.39, .49), (65.5, 1.46, .22)):
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            points.append(start+axis*t+UP*a*h+side*b*w)
    for station in (0, 4):
        for j in range(4):
            a, b = station+j, station+(j+1)%4
            faces.append((a, b, b+4, a+4))
    faces.extend([(3, 2, 1, 0), (8, 9, 10, 11)])
    studio.soften(studio.mesh(PREFIX+"Hollow-ground tip", points, faces, m["steel"]), .068)


def wheel(m, bush):
    """A loose five-spoke wheel leans on the front lip of the brass bush."""
    theta = radians(29)
    lean = Vector((-.663, 0, .749)).normalized()
    normal = lean*sin(theta) + UP*cos(theta)
    height = 6.55*sin(theta) - .023
    offset = 3.26 + (5.8-height)*cos(theta)/sin(theta)
    center = bush + lean*offset + UP*height
    group = bpy.data.objects.new(PREFIX+"Escapement blank", None)
    bpy.context.scene.collection.objects.link(group)
    group.location = center
    group.rotation_euler = UP.rotation_difference(normal).to_euler()
    origin = (0, 0, 0)
    brass = m["brass"]
    turn("Rim", origin, UP, [(0, 5.81), (.1, 5.97), (1.19, 5.97), (1.28, 5.82),
                             (1.28, 5.02), (1.18, 4.85), (0, 4.85)], brass, sleeve=True).parent = group
    turn("Boss", origin, UP, [(0, 1.68), (.16, 1.83), (1.54, 1.83), (1.71, 1.65),
                              (1.71, .86), (0, .86)], brass, sleeve=True).parent = group
    for i in range(5):
        a = tau*i/5
        spoke = box("Spoke", (3.3*cos(a), .61, 3.3*sin(a)), (3.34, .77, .87), brass, .07)
        spoke.rotation_euler.y = -a
        spoke.parent = group
    for i in range(34):
        angle = tau*i/34 + atan2(lean.z, lean.x)
        loc = (6.2*cos(angle), .61, 6.2*sin(angle))
        obj = box("Tooth", loc, (.7, 1.22, .59), brass, .063)
        obj.rotation_euler.y = -angle
        obj.parent = group


def fittings(m):
    brass = m["brass"]
    bush = Vector((74, TOP, 147))
    wheel(m, bush)
    turn("Threaded bush", bush, UP, [(0, 3.18), (.32, 3.41), (5.54, 3.41),
                                      (5.8, 3.26), (5.8, 2.42), (5.55, 2.17), (0, 2.17)],
         brass, sleeve=True)
    for i in range(28):
        a = tau*i/28
        offset = Vector((3.367*cos(a), 0, 3.367*sin(a)))
        trim("Fine rib", bush+offset, UP, .28, 5.4, .152, brass, .04)
    screw = Vector((71, TOP+2.18, 181))
    axis = Vector((.832, 0, .555)).normalized()
    turn("Screw", screw, axis, [(0, .56), (.4, .8), (7.2, .8), (8.12, 2.18),
                                (9.45, 2.18), (9.6, 2.01)], m["steel"])
    vector = axis.cross(UP)
    thread = [screw+axis*(.39+i*.046)+(cos(i*tau/12)*UP+sin(i*tau/12)*vector)*.837 for i in range(141)]
    studio.tube(PREFIX+"Screw thread", thread, .161, m["steel"])
    cut = box("Slot", screw+axis*9.61, (.39, 3.9, .063), m["black"], .018)
    cut.rotation_euler = axis.to_track_quat('Z', 'Y').to_euler()


def build(values):
    m = finishes()
    bench = room(m)
    loupe(m)
    driver(m)
    fittings(m)
    return {
        "description": "Oak instrument bench by a gridded window with a brass driver, loose wheel and inspection lens.",
        "contacts": [[x, TOP, -8] for x in (-40, 40)],
        "supports": [bench.name],
    }
