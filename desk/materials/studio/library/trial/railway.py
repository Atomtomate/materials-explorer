"""Station 3A trial. All lengths are in millimetres, with Y vertical.

The railing belongs to the panel's world frame. A separate local frame runs
along the track, turned six degrees to show the near edge of the platform.
"""
from math import cos, sin, pi, tau, radians
from random import Random

import bpy
from mathutils import Vector

import studio
from library.components.machining import Part, link

PREFIX = "Platform · "


def surface(name, color, metallic=0, rough=.54, glow=0):
    mat = studio.solid(PREFIX+name, color, metallic, rough)
    if glow:
        shader = mat.node_tree.nodes["Principled BSDF"]
        shader.inputs["Emission Color"].default_value = (*color, 1)
        shader.inputs["Emission Strength"].default_value = glow
        # The sky panes and gas mantles have dedicated sources for illumination.
        mat.cycles.emission_sampling = 'NONE'
    return mat


def casting():
    """Large blued patches, then small blooms of orange scale and shallow pits."""
    mat = surface("Flaking gunmetal", (.04, .035, .031), .74, .41)
    tree = mat.node_tree
    bs = tree.nodes["Principled BSDF"]
    point = tree.nodes.new("ShaderNodeNewGeometry").outputs["Position"]

    def noise(scale, detail):
        n = tree.nodes.new("ShaderNodeTexNoise")
        tree.links.new(point, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = .68
        return n.outputs["Fac"]

    coat, grit = noise(.33, 5), noise(2.9, 3)
    mix = tree.nodes.new("ShaderNodeMixRGB")
    mix.inputs[0].default_value = .32
    tree.links.new(coat, mix.inputs[1])
    tree.links.new(grit, mix.inputs[2])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    tree.links.new(mix.outputs[0], ramp.inputs[0])
    stops = ramp.color_ramp.elements
    stops.remove(stops[1])
    for pos, rgb in ((.31, (.22, .185, .136)), (.437, (.087, .108, .129)),
                     (.519, (.031, .039, .042)), (.563, (.063, .038, .019)),
                     (.585, (.17, .062, .021)), (.627, (.074, .041, .019)),
                     (.688, (.29, .263, .211))):
        stop = stops[0] if pos == .31 else stops.new(pos)
        stop.position, stop.color = pos, (*rgb, 1)
    tree.links.new(ramp.outputs[0], bs.inputs["Base Color"])
    polish = tree.nodes.new("ShaderNodeMath")
    polish.operation = "MULTIPLY_ADD"
    tree.links.new(coat, polish.inputs[0])
    polish.inputs[1].default_value = .95
    polish.inputs[2].default_value = -.155
    tree.links.new(polish.outputs[0], bs.inputs["Roughness"])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .46
    bump.inputs["Distance"].default_value = .185
    tree.links.new(grit, bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return mat


class Metalwork(Part):
    """Batch each run of stock and finish into one native mesh."""
    def __init__(self, base, name, mats):
        super().__init__(base, {"id": PREFIX+name, "slots": list(mats)}, (0, 0, 0), mats)

    def rod(self, a, b, r, mat="frame", n=8, end=None):
        axis = (Vector(b)-Vector(a)).normalized()
        u = axis.orthogonal().normalized()
        w = axis.cross(u)
        ring = [u*cos(i*tau/n)+w*sin(i*tau/n) for i in range(n)]
        verts = [Vector(q)+v*radius for q, radius in ((a, r), (b, r if end is None else end)) for v in ring]
        faces = [(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)]
        faces.extend([tuple(reversed(range(n))), tuple(range(n, 2*n))])
        self.mesh(verts, faces, mat)

    def run(self, points, radius, mat="frame"):
        for a, b in zip(points, points[1:]):
            self.rod(a, b, radius, mat)

    def upright(self, x, z, profile, mat="frame", n=12):
        # Revolve a continuous section about Y, including the shoulders.
        verts = [(x+r*cos(tau*i/n), y, z-r*sin(tau*i/n)) for y, r in profile for i in range(n)]
        faces = []
        for j in range(len(profile)-1):
            for i in range(n):
                a, b = j*n+i, j*n+(i+1) % n
                faces.append((a, b, b+n, a+n))
        faces.extend([tuple(reversed(range(n))), tuple(range(len(verts)-n, len(verts)))])
        self.mesh(verts, faces, mat, smooth=n >= 32)


def cool_reflections(rail):
    """Two slender skylight reflections confined to the foreground castings."""
    receivers = bpy.data.collections.new(PREFIX+"Railing receivers")
    for ob in rail.children_recursive:
        if ob.type == 'MESH':
            receivers.objects.link(ob)
    aim = Vector((0, -53, -8))
    for title, pos, width, height, watts in (
            ("Glazing strip", (0, 94, -70), 439, 19, 122000),
            ("Reflected sky", (-29, 1, 150), 285, 88, 33900)):
        data = bpy.data.lights.new(PREFIX+title, "AREA")
        data.shape = "RECTANGLE"
        data.size, data.size_y = width, height
        data.color = (.66, .824, 1)
        data.energy = watts
        ob = link(PREFIX+title, rail, data, pos)
        ob.rotation_euler = (aim-Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        ob.light_linking.receiver_collection = receivers


def railing():
    mats = {"iron": casting(), "edge": surface("Rubbed collar", (.133, .107, .077), .84, .39),
            "brass": surface("Oiled bronze studs", (.395, .192, .062), .86, .34),
            "black": surface("Recess", (.009, .008, .006), .42, .61)}
    base = link(PREFIX+"Handrail")
    p = Metalwork(base, "Cast rail and spindles", mats)
    y, z = -53, -13.6
    p.lathe(y, z, [(0, -235), (9.5, -235), (9.5, 235), (0, 235)], "iron", n=112, horizontal=True)
    for x in range(-126, 128, 63):
        p.upright(x, z, [(-135, 4.85), (-82, 4.85), (-79, 5.2), (-78.4, 6.1), (-77.5, 6.7),
                         (-75.8, 6.7), (-74.9, 6.35), (-74.2, 5.45), (-73, 4.92), (-70, 5.25),
                         (-68.6, 6.1), (-67.2, 7.65), (-66.1, 7.8), (-65.1, 7.7),
                         (-64.6, 7.45), (-63.7, 8.6), (-62.6, 8.85), (-58, 8.85)], "iron", n=48)
        for h, r in ((-77.7, 6.76), (-65.0, 7.88)):
            p.upright(x, z, [(h, r), (h+.44, r)], "edge", n=48)
    p.finish()
    supports, contacts = [], []
    for side, x in (("West", -48), ("East", 48)):
        # The vertical back strap bears on the rear at Z=-10 and catches the
        # board from underneath. A split saddle fastens it around the rail.
        seat = studio.box(PREFIX+side+" back strap", (x, -26, -12.1), (14, 26, 4.2), mats["iron"], .65)
        seat.parent = base
        supports.append(seat.name)
        contacts.append([x, -25, -10])
        p = Metalwork(base, side+" clamp", mats)
        for offset, width, radius, stock in ((0, 13.5, 11.6, "iron"), (-6.5, 1.4, 12.06, "edge"),
                                             (6.5, 1.4, 12.06, "edge")):
            lo, hi = x+offset-width/2, x+offset+width/2
            p.lathe(y, z, [(9.47, lo), (radius, lo), (radius, hi), (9.47, hi)],
                    stock, bevel=.24, n=80, horizontal=True)
        shelf = studio.box(PREFIX+side+" bearing shelf", (x, -36.98, -10),
                           (14.8, 3.96, 13.8), mats["iron"], .52)
        shelf.parent = base
        supports.append(shelf.name)
        contacts.append([x, -35, -8])
        p.bar(x, -40.05, 11.6, 6.05, -17.9, -3.35, "iron", .5)
        p.prism([(x+u, v) for u, v in [(-6.7, -35.6), (6.7, -35.6), (6.7, -50.2),
                                      (4.4, -52.5), (-4.4, -52.5), (-6.7, -50.2)]],
                -6.6, -1.05, "iron", .79)
        for yy in (-20, -29):
            p.disk(x, yy, 2.8, -15.6, -14.1, "brass", .27)
        cy = -44.28
        p.disk(x, cy, 4.27, -1.16, -.59, "black", .17)
        p.disk(x, cy, 3.91, -.64, -.09, "edge", .16)
        p.bead(x, cy, 3.53, -.08, .19, "brass")
        p.disk(x, cy, 2.92, -.22, .82, "brass", .29, n=6)
        p.bar(x, cy, 4.3, .52, .81, .836, "black", .009, .48*x)
        for dx in (-4.58, 4.58):
            for yy in (-38.3, -49.13):
                p.disk(x+dx, yy, .72, -1.07, -.5, "edge", .19)
        p.finish()
    cool_reflections(base)
    return {"contacts": contacts, "supports": supports,
            "description": "Two cast bronze-studded clamps on a weathered iron rail beneath a glazed train shed."}


def station_stock():
    # The distant shed has cool blue iron in contrast to the warm backlight.
    stock = {
        "frame": surface("Fluted cast iron", (.031, .039, .053), .43, .44, .085),
        "rim": surface("Rib edges", (.207, .134, .071), .67, .46, .22),
        "track": surface("Worn rails", (.34, .271, .194), .69, .31, .54),
        "stone": surface("York stone copings", (.42, .375, .314), 0, .54, .39),
        "mortar": surface("Mortar", (.048, .038, .036), 0, .83, .22),
        "ballast": surface("Ballast", (.077, .088, .094), .08, .83, .19),
        "brick": surface("Buff brick", (.168, .053, .033), .02, .66, .23),
        "clinker": surface("Clinker brick", (.077, .027, .019), .05, .69, .21),
        "maroon": surface("Carriage maroon", (.151, .023, .017), .23, .42, .39),
        "bottle": surface("Locomotive green", (.022, .059, .048), .45, .43, .14),
        "glass": surface("Coach glass", (1, .486, .198), 0, .25, .46),
        "mantle": surface("Gas mantle", (1, .519, .148), 0, .5, 11),
        "amber": surface("Lantern glazing", (1, .366, .042), 0, .32, 1.53),
        "horizon": surface("Evening sky", (.636, .642, .69), 0, 1, .26)
    }
    for i, t in enumerate((.28, .34, .38, .44)):
        stock["paver"+str(i)] = surface("Paving "+str(i), (t, .83*t, .68*t), .08, .31, .172)
    for shade, color in (("sky", (.64, .79, .93)), ("sun", (1, .635, .266)), ("lit", (1, .8, .52))):
        for i, energy in enumerate((.39, .53, .74, 1.08)):
            stock[shade+str(i)] = surface("Glazing "+shade+str(i), color, 0, .37, energy)
    return stock


def trackside(base, mats, rng):
    p = Metalwork(base, "Station and running lines", mats)
    # Vertical datum of the platform is -1200, railhead is 585 mm lower.
    p.bar(0, 0, 28000, 14000, -28150, -28100, "horizon")
    p.bar(0, -2110, 30000, 390, -28200, -1800, "ballast")
    for x0, x1 in ((-5500, 897), (7270, 13600)):
        p.bar((x0+x1)/2, -1620, x1-x0, 773, -28000, -2800, "mortar")
        edge = x1 if x1 == 897 else x0
        # A row of contrasting coping stones catches the low sun.
        for j in range(27):
            z = -2800-j*925
            p.bar(edge, -1256, 455, 131, z-915, z, "stone", 5)
    for i in range(-4, 2):
        for j in range(26):
            z = -4830-j*864-(i % 2)*432
            p.bar(486*i, -1220, 460, 40, z-844, z, "paver"+str(rng.randrange(4)), 6)
    for line in (2500, 5350):
        for z in range(-27000, -5600, 575):
            p.bar(line, -1909, 2540, 94, z, z+235, "mortar")
        for x in (line-717.5, line+717.5):
            p.bar(x, -1840, 108, 116, -27800, -2900, "frame")
            p.bar(x, -1785, 85, 33, -27800, -2900, "track", 6)
    # The close return of the brick pier anchors the left edge.
    p.bar(-1422, 80, 270, 2780, -9200, -6290, "mortar")
    for j in range(30):
        z = -6140-103*(j % 2)
        for k in range(13):
            color = "clinker" if rng.random() < .32 else "brick"
            p.bar(-1270+rng.uniform(-7, 7), -1154+j*92, 82, 77, max(z-211, -9110), z, color, 9)
            z -= 231
    p.bar(-1260, 80, 196, 2780, -9220, -9105, "clinker", 13)
    p.bar(-1320, -425, 420, 146, -9240, -6300, "stone", 16)
    # Structural uprights break up the haze beyond the last platform bay.
    for x in range(-10800, 12700, 972):
        p.rod((x, -1200, -27560), (x, 3300, -27560), 63)
        p.rod((x, 3300, -27560), (x+972, 0, -27560), 30)
        p.rod((x, 0, -27560), (x+972, 3300, -27560), 30)
    p.finish()


def roof(base, mats, rng):
    p = Metalwork(base, "Glazed shed and lattice trusses", mats)
    # Pitched nave between two lines of ornate cast posts. The glazed roof
    # continues beyond both colonnades over the adjoining platform aisles.
    x0, x1 = -1000, 7270
    z0, step = -6090, 3540
    bays = [z0-step*i for i in range(7)]
    ridge = (x0+x1)*.5

    def top(x):
        return 3970-.386*abs(x-ridge)

    for z in bays:
        for x in (x0, x1):
            p.upright(x, z, [(-1200, 184), (-1040, 184), (-960, 128), (-760, 117), (-715, 143),
                            (-657, 143), (-610, 99), (441, 87), (476, 108), (528, 109), (549, 94),
                            (580, 150), (628, 149), (676, 99), (1480, 96), (1630, 186),
                            (1710, 188), (1850, 115), (2440, 113)], n=20)
            for y, r in ((-713, 145), (480, 115), (595, 156), (1695, 194)):
                p.upright(x, z, [(y, r), (y+28, r)], "rim", 20)
            for i in range(12):
                a = tau*i/12
                u, v = x+89*cos(a), z+89*sin(a)
                p.rod((u, -630, v), (u, 460, v), 11)
            for direction in (-1, 1):
                # Cast knee and rings pierced between post and longitudinal beam.
                seq = [(x, 600+1110*sin(a*pi/36), z+direction*1710*(1-cos(a*pi/36))) for a in range(19)]
                p.run(seq, 54)
                p.run([(x+64, y, d) for x, y, d in seq], 14, "rim")
                for dy, dz, r in ((1340, 374, 168), (1565, 850, 77), (896, 178, 62)):
                    p.run([(x, dy+r*sin(tau*i/16), z+direction*(dz+r*cos(tau*i/16))) for i in range(17)], 25)
        # Double chord principal rafters with a king post and iron tie.
        for a, b in ((x0, ridge), (ridge, x1)):
            for h, r in ((0, 96), (-335, 61)):
                p.rod((a, top(a)+h, z), (b, top(b)+h, z), r)
            for j in range(12):
                x = a+j*(b-a)/12
                x2 = a+(j+1)*(b-a)/12
                p.rod((x, top(x)-335*(j % 2), z), (x2, top(x2)-335*(1-j % 2), z), 43)
        p.rod((x0, 2050, z), (x1, 2050, z), 54)
        for x in (ridge-2220, ridge, ridge+2220):
            p.rod((x, 2040, z), (x, top(x)-300, z), 30)
            p.rod((x-870, 2040, z), (x, top(x)-325, z), 19)
            p.rod((x+870, 2040, z), (x, top(x)-325, z), 19)
    for x in (x0, x1):
        for y in (1785, 2160):
            p.bar(x, y, 191, 131, bays[-1], z0, "frame")
        for j in range(48):
            a = z0-step*j/8
            p.rod((x, 1785+j % 2*375, a), (x, 2160-j % 2*375, a-step/8), 34)

    for j in range(-14, 14):
        x, u = ridge+step*j/6, ridge+step*(j+1)/6
        p.rod((x, top(x), z0), (x, top(x), bays[-1]), 51)
        for k in range(24):
            z, d = z0-k*step/4, z0-(k+1)*step/4
            if k % 4:
                p.rod((x, top(x), z), (u, top(u), z), 34)
            tone = "sun" if x < 740 else "lit" if x < 2110 else "sky"
            p.mesh([(x, top(x)+19, z), (u, top(u)+19, z),
                    (u, top(u)+19, d), (x, top(x)+19, d)], [(0, 1, 2, 3)], tone+str(rng.randrange(4)))
    p.finish()


def light(base, title, loc, color, energy, radius):
    data = bpy.data.lights.new(PREFIX+title, "POINT")
    data.color, data.energy, data.shadow_soft_size = color, energy, radius
    data.use_custom_distance = True
    data.cutoff_distance = 4800
    return link(PREFIX+title, base, data, loc)


def lanterns(base, mats):
    p = Metalwork(base, "Lamp standards", mats)
    for x, depth in ((-824, 7360), (-852, 11170), (-879, 15180), (7590, 20400), (7590, 24920)):
        z = -depth
        p.upright(x, z, [(-1200, 146), (-1130, 146), (-1080, 99), (-680, 87),
                         (-625, 112), (-568, 104), (-520, 67), (-488, 73), (-428, 47),
                         (436, 32), (469, 59), (514, 45), (552, 95), (600, 101)], n=24)
        for h, r in ((-643, 117), (478, 61), (579, 105)):
            p.upright(x, z, [(h, r), (h+21, r)], "rim")
        p.upright(x, z, [(598, 82), (834, 139)], "amber", 6)
        for i in range(6):
            a = tau*i/6
            p.rod((x+87*cos(a), 590, z+87*sin(a)), (x+143*cos(a), 850, z+143*sin(a)), 12)
        p.upright(x, z, [(833, 154), (856, 154), (920, 65), (965, 30),
                         (983, 46), (1006, 40), (1044, 2)], n=6)
        p.upright(x, z+112, [(647, 6), (705, 32), (761, 17), (790, 1)], "mantle", 8)
        light(base, "Gaslight", (x, 726, z+190), (1, .425, .13), 1.65e6, 196)
    p.finish()


def train(base, mats):
    """Smokebox, buffers, cab and a short run of carriages across the line."""
    p = Metalwork(base, "Down train", mats)
    x, z = 5350, -16650
    p.disk(x, 90, 836, z-4930, z, "bottle", n=48)
    p.disk(x, 90, 860, z-1200, z+30, "frame", n=48)
    p.lathe(x, 90, [(0, z+29), (723, z+29), (717, z+142), (654, z+182),
                    (488, z+232), (306, z+252), (0, z+264)], "bottle", n=48)
    for r, dep in ((736, 39), (668, 169)):
        p.bead(x, 90, r, z+dep, 32, "rim")
    # Ring of dogs and a two-arm locking wheel on the convex smokebox door.
    for i in range(12):
        a = i*tau/12
        p.rod((x+760*cos(a), 90+760*sin(a), z+76), (x+634*cos(a), 90+634*sin(a), z+213), 40)
        p.disk(x+734*cos(a), 90+734*sin(a), 39, z+78, z+145, "rim", n=8)
    for y in (-168, 348):
        p.rod((x-747, y, z+178), (x-320, y, z+244), 37)
        p.rod((x-747, y-94, z+178), (x-747, y+94, z+178), 54, "rim")
    p.rod((x+90, -174, z+348), (x-90, 354, z+348), 32, "rim")
    p.rod((x-326, 90, z+330), (x+326, 90, z+330), 32)
    p.disk(x, 90, 118, z+252, z+382, "frame", n=16)
    p.disk(x, 90, 65, z+379, z+401, "rim", n=12)
    for dz in range(1650, 4750, 732):
        p.disk(x, 90, 852, z-dz, z-dz+61, "rim", n=48)
    p.upright(x, z-615, [(775, 413), (940, 239), (1325, 283), (1450, 385), (1530, 385)], n=24)
    p.upright(x, z-2190, [(790, 427), (986, 332), (1187, 243), (1228, 118)], "rim", 20)
    p.bar(x, -94, 2470, 2650, z-7090, z-4900, "bottle")
    p.bar(x, 1300, 2650, 148, z-7240, z-4680, "frame")
    p.bar(x, -840, 2480, 270, z-7750, z+221, "frame")
    p.bar(x, -1030, 2460, 301, z+174, z+270, "maroon")
    for side in (-1, 1):
        p.bar(x+side*957, 792, 364, 550, z-4921, z-4890, "glass")
        p.disk(x+side*692, -1052, 203, z+205, z+422, "frame")
        p.rod((x+side*891, 386, z-640), (x+side*891, -720, z-332), 45, "rim")
        for d in (481, 1310, 2863, 4485, 6106):
            p.rod((x+side*660, -1381, z-d), (x+side*804, -1381, z-d), 375)
    p.disk(x+373, -563, 143, z+95, z+258, "rim")
    p.disk(x+373, -563, 84, z+258, z+301, "amber")
    p.disk(x+373, -563, 42, z+301, z+304, "mantle")
    light(base, "Pilot light", (x+373, -563, z+329), (1, .465, .115), 1.2e6, 130)
    p.bar(9360, -185, 2020, 2420, -27710, -15320, "maroon")
    p.bar(9360, 1090, 2200, 150, -27723, -15240, "frame")
    for d in range(15500, 26750, 890):
        p.bar(8364, 466, 67, 756, -d-585, -d, "glass")
    p.finish()


def steam(base, center, size, tint, amount, *, cloud=False):
    """Heterogeneous volume with feathered edges. Density is per millimetre."""
    mat = surface("Drifting exhaust" if cloud else "Mist in the shed", (.9, .88, .8))
    tree = mat.node_tree
    tree.nodes.remove(tree.nodes["Principled BSDF"])
    def node(kind):
        return tree.nodes.new("ShaderNode"+kind)

    def arithmetic(op, *args, clamp=False):
        n = node("Math")
        n.operation, n.use_clamp = op, clamp
        for s, arg in zip(n.inputs, args):
            if isinstance(arg, bpy.types.NodeSocket):
                tree.links.new(arg, s)
            else:
                s.default_value = arg
        return n.outputs[0]

    coords = node("TexCoord").outputs["Generated"]
    grain = node("TexNoise")
    tree.links.new(coords, grain.inputs["Vector"])
    for key, value in (("Scale", 3.9), ("Detail", 4.1), ("Roughness", .59), ("Distortion", .54)):
        grain.inputs[key].default_value = value
    if cloud:
        radius = node("VectorMath")
        radius.operation = "DISTANCE"
        tree.links.new(coords, radius.inputs[0])
        radius.inputs[1].default_value = (.5, .5, .5)
        ragged = arithmetic("MULTIPLY_ADD", grain.outputs[0], 1.33, -.29)
        edge = arithmetic("SUBTRACT", ragged, radius.outputs["Value"])
        field = arithmetic("MULTIPLY", edge, 5.4, clamp=True)
    else:
        coverage = arithmetic("MULTIPLY_ADD", grain.outputs[0], 3.8, -1.45, clamp=True)
        field = arithmetic("MULTIPLY_ADD", coverage, 1.27, .33)
    density = arithmetic("MULTIPLY", field, amount)
    vol = node("VolumePrincipled")
    vol.inputs["Color"].default_value = (.54, .496, .424, 1)
    vol.inputs["Anisotropy"].default_value = .21
    vol.inputs["Emission Color"].default_value = (*tint, 1)
    tree.links.new(density, vol.inputs["Density"])
    tree.links.new(density, vol.inputs["Emission Strength"])
    tree.links.new(vol.outputs[0], tree.nodes["Material Output"].inputs["Volume"])
    mat.cycles.volume_step_rate = 2.8
    obj = studio.box(mat.name, center, size, mat)
    obj.parent = base
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_volume_scatter = False
    obj.display_type = "WIRE"


def build(values):
    support = railing()
    shed = link(PREFIX+"Through station")
    shed.rotation_euler.y = radians(6)
    mats, rng = station_stock(), Random(3159)
    trackside(shed, mats, rng)
    roof(shed, mats, rng)
    lanterns(shed, mats)
    train(shed, mats)
    light(shed, "Western sun", (-630, 1630, -9600), (1, .483, .132), 1.9e7, 574)
    light(shed, "Platform reflection", (3550, 825, -13400), (1, .61, .325), 1.15e7, 1263)
    haze = values["medium.density"]/.45
    if haze:
        steam(shed, (2270, 600, -15300), (17700, 8130, 22700), (.143, .119, .109), 1.07e-5*haze)
        steam(shed, (0, 470, -10300), (3420, 3600, 2890), (.694, .331, .106), .00047*haze, cloud=True)
        steam(shed, (5210, -1120, -15100), (4830, 1290, 3720), (.285, .237, .202), .00037*haze, cloud=True)
        steam(shed, (620, -737, -10100), (3240, 1080, 2720), (.46, .259, .136), .00046*haze, cloud=True)
        for center, size in (((5320, 1920, -17210), (960, 1410, 1370)),
                             ((4860, 2430, -17360), (2020, 1660, 1880)),
                             ((3970, 2760, -17870), (2270, 1860, 2330))):
            steam(shed, center, size, (.94, .67, .446), .0021*haze, cloud=True)
    return support
