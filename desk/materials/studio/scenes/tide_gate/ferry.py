"""Tide Gate's dawn launch. Metres, +X to the bow, -Y towards the jetty."""

from math import cos, exp, pi, radians, sin, tau
from random import Random

import bpy
from mathutils import Vector


_ORIGIN = (1.80, 14.5, 0)
_YAW = radians(20.5)
_PREFIX = "Tide Ferry · "


def _palette(lit):
    paints = {}

    def enamel(key, name, colour, rough=.25, metal=0, coat=0, light=0):
        mat = bpy.data.materials.new(_PREFIX + name)
        paints[key] = mat
        mat.diffuse_color = (*colour, 1)
        if mat.node_tree is None:
            mat.use_nodes = True
        nodes = mat.node_tree.nodes
        body = nodes.get("Principled BSDF")
        body.inputs["Base Color"].default_value = (*colour, 1)
        body.inputs["Roughness"].default_value = rough
        body.inputs["Metallic"].default_value = metal
        body.inputs["Coat Weight"].default_value = coat
        body.inputs["Coat Roughness"].default_value = .115
        if light and lit:
            body.inputs["Emission Color"].default_value = (*colour, 1)
            body.inputs["Emission Strength"].default_value = light
        return mat

    def blend(mat, other_type, tint, ratio):
        tree = mat.node_tree
        mix = tree.nodes.new("ShaderNodeMixShader")
        other = tree.nodes.new(other_type)
        other.inputs["Color"].default_value = (*tint, 1)
        other.location = (0, -370)
        mix.location = (340, 100)
        output = tree.nodes.get("Material Output")
        output.location = (560, 100)
        if isinstance(ratio, float):
            mix.inputs[0].default_value = ratio
        else:
            tree.links.new(ratio, mix.inputs[0])
        tree.links.new(tree.nodes.get("Principled BSDF").outputs[0], mix.inputs[1])
        tree.links.new(other.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], output.inputs["Surface"])

    enamel("blue", "Midnight vitreous enamel", (.009, .052, .30), .21, .22, .45)
    enamel("chine", "Keel blue", (.009, .026, .089), .29, .33, .28)
    enamel("rim", "Ultramarine fairings", (.018, .105, .48), .20, .26, .40)
    enamel("brass", "Spun brass", (.92, .48, .105), .23, .86, .20)
    enamel("gold", "Burnished inlay", (1, .605, .125), .23, .62, .23)
    enamel("pearl", "Pearl centres", (.96, .795, .425), .26, .12, .39)
    enamel("bronze", "Bronze sockets", (.26, .076, .024), .32, .82)
    enamel("iron", "Blued steel", (.055, .074, .108), .29, .83)
    enamel("leather", "Walnut upholstery", (.165, .042, .017), .44)
    enamel("milk", "Opaline cabin strips", (1, .34, .051), .33, light=4.8)
    enamel("honey", "Amber valances", (1, .227, .027), .31, light=2.5)
    enamel("lamp", "Running lights", (1, .57, .162), .20, coat=.5, light=10.0)
    # Thin, aerated sheets scatter the backlight through the breaking edge.
    foam = enamel("froth", "Aerated crests", (.95, .984, 1), .52, coat=.08)
    lace = enamel("lace", "Foam troughs", (.72, .87, .94), .41, coat=.17)
    blend(foam, "ShaderNodeBsdfTranslucent", (.98, .99, 1), .38)
    blend(lace, "ShaderNodeBsdfTranslucent", (.86, .97, 1), .46)
    spray = enamel("spray", "Spindrift", (.82, .946, 1), .10, coat=.36)
    spray.node_tree.nodes.get("Principled BSDF").inputs["Transmission Weight"].default_value = .42
    blend(spray, "ShaderNodeBsdfTranslucent", (.95, .97, 1), .26)

    # A thin observation pane. Its two surfaces are unresolved at the harbour
    # camera. Keep the sky reflection and tint the straight transmitted ray.
    glass = enamel("glass", "Rooflights", (.53, .78, .96), .14, 1)
    fresnel = glass.node_tree.nodes.new("ShaderNodeFresnel")
    fresnel.location = (-400, 290)
    fresnel.inputs["IOR"].default_value = 1.48
    through = glass.node_tree.nodes.new("ShaderNodeMath")
    through.operation = "SUBTRACT"
    through.location = (-180, 300)
    through.inputs[0].default_value = .97
    through.use_clamp = True
    glass.node_tree.links.new(fresnel.outputs[0], through.inputs[1])
    blend(glass, "ShaderNodeBsdfTransparent", (.916, .963, .995), through.outputs[0])
    # Copper gauze on translucent silk catches the low sun from behind.
    for key, name, colour in (
        ("copper", "Copper sail", (.91, .247, .063)),
        ("rose", "Annealed sail", (.75, .138, .045)),
        ("peach", "Sunward sail", (1, .42, .13)),
    ):
        panel = enamel(key, name, colour, .30, .67, .13)
        blend(panel, "ShaderNodeBsdfTranslucent", colour, .45)
    return paints


class _Part:
    """Collect all the little turned parts of one assembly in one editable mesh."""

    def __init__(self):
        self.vertices = []
        self.faces = []
        self.skins = []
        self.smooth = []

    def face(self, indices, key, smooth=True):
        self.faces.append(indices)
        self.skins.append(key)
        self.smooth.append(smooth)

    def skin(self, rows, key, *, loop=True, caps=True, smooth=True):
        start = len(self.vertices)
        n = len(rows[0])
        for i, row in enumerate(rows):
            self.vertices.extend(row)
            if not i:
                continue
            a = start + (i - 1) * n
            for j in range(n if loop else n - 1):
                k = (j + 1) % n
                material = key(i - 1, j) if callable(key) else key
                self.face((a + j, a + k, a + n + k, a + n + j), material, smooth)
        if caps:
            cap = key(0, 0) if callable(key) else key
            self.face(tuple(reversed(range(start, start + n))), cap, False)
            end = len(self.vertices)
            self.face(tuple(range(end - n, end)), cap, False)

    def tube(self, path, r, key, n=7):
        line = list(map(Vector, path))
        rows = []
        radial = None
        for i, p in enumerate(line):
            tangent = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
            if radial is None:
                radial = tangent.orthogonal()
            normal = tangent.cross(radial).normalized()
            radial = normal.cross(tangent)
            rows.append([p + r * (radial * cos(tau*j/n) + normal * sin(tau*j/n))
                         for j in range(n)])
        self.skin(rows, key)

    def turn(self, x, y, z, profile, key, n=16):
        self.skin([[(x + dx, y + r*cos(tau*j/n), z + r*sin(tau*j/n)) for j in range(n)]
                   for dx, r in profile], key)

    def bead(self, p, radii, key, n=7):
        x, y, z = p
        a, b, c = radii
        self.skin([[(x + a*cos(v)*cos(tau*j/n), y + b*cos(v)*sin(tau*j/n), z + c*sin(v))
                    for j in range(n)] for v in (-1.36, -.55, .55, 1.36)], key)

    def fleck(self, x, y, z, a, b, c, key):
        start = len(self.vertices)
        self.vertices.extend(((x+a, y, z), (x, y+b, z), (x-a, y, z), (x, y-b, z),
                              (x, y, z+c), (x, y, z-c)))
        for j in range(4):
            u, v = start+j, start+(j+1)%4
            self.face((u, v, start+4), key)
            self.face((v, u, start+5), key)

    def finish(self, name, collection, palette):
        mesh = bpy.data.meshes.new(_PREFIX + name)
        mesh.from_pydata(self.vertices, [], self.faces)
        slots = {key: i for i, key in enumerate(dict.fromkeys(self.skins))}
        for key in slots:
            mesh.materials.append(palette[key])
        mesh.polygons.foreach_set("material_index", [slots[k] for k in self.skins])
        mesh.polygons.foreach_set("use_smooth", self.smooth)
        mesh.update()
        obj = bpy.data.objects.new(mesh.name, mesh)
        obj.location = _ORIGIN
        obj.rotation_euler.z = _YAW
        collection.objects.link(obj)
        return len(mesh.polygons)


def _waterlines(x):
    t = (x + 1.975) / 3.95
    bell = max(0, sin(pi*t))
    width = .013 + .628 * bell**.77 * (1.25 - .52*t)
    crown = .59 + .044*t + .021*(2*t - 1)**2
    depth = .014 + .32 * bell**.72 * (1.38 - .82*t)
    return width, crown, depth


def _flank(x, side, fraction, relief=.005):
    w, z, d = _waterlines(x)
    return Vector((x, side * (w * (1 - .51*fraction) + relief), z - d*fraction))


def _hull():
    p = _Part()
    stations = [-1.975*cos(pi*i/48) for i in range(49)]
    # At the chine the section flattens out into a shallow keel. The upper
    # topside is straight so each piece of the brass star chart lies on it.
    sections = []
    for x in stations:
        w, z, d = _waterlines(x)
        crown = min(.068, .27*w)
        sections.append([
            (x, w, z), (x, .9*w, z+.38*crown), (x, .55*w, z+.9*crown),
            (x, 0, z+crown), (x, -.55*w, z+.9*crown), (x, -.9*w, z+.38*crown),
            (x, -w, z), (x, -.643*w, z-.7*d), (x, -.48*w, z-.878*d),
            (x, -.16*w, z-.983*d), (x, 0, z-d), (x, .16*w, z-.983*d),
            (x, .48*w, z-.878*d), (x, .643*w, z-.7*d)])
    p.skin(sections, lambda i, j: "rim" if j < 6 else "blue" if j in (6, 13) else "chine")
    chart = [(-1.60, .30), (-1.37, .49), (-1.15, .22), (-.68, .35),
             (-.38, .20), (-.25, .48), (.08, .37), (.205, .18), (.48, .40),
             (.695, .30), (.88, .53), (1.14, .21), (1.44, .42)]
    for side in (-1, 1):
        for fraction, r, key in ((0, .026, "brass"), (.022, .010, "gold"), (.69, .009, "gold")):
            p.tube([_flank(x, side, fraction, .027 if fraction == .022 else 0)
                    for x in stations], r, key, 9)
        for i, (x, f) in enumerate(chart):
            if i:
                ax, af = chart[i-1]
                p.tube([_flank(ax+(x-ax)*j/4, side, af+(f-af)*j/4) for j in range(5)],
                       .005, "gold", 6)
            wide = i in (2, 6, 9, 11)
            r = .049 if wide else .024
            # A slightly domed centre and eight alternating diamond points.
            start = len(p.vertices)
            p.vertices.append(_flank(x, side, f, .017))
            scale = r / _waterlines(x)[2]
            for j in range(16):
                a = tau*j/16
                ray = 1 if j % 4 == 0 else .58 if j % 2 == 0 else .26
                p.vertices.append(_flank(x + r*ray*cos(a), side, f - scale*ray*sin(a)))
            for j in range(16):
                face = (start, start+1+j, start+1+(j+1)%16)
                p.face(face if side < 0 else face[::-1], "gold", False)
            if wide:
                p.bead(_flank(x, side, f, .021), (.015, .016, .016), "pearl")
        for i in range(24):
            p.bead(_flank(-1.60+i*.138, side, .105), (.011, .011, .011), "gold", 5)
    for x, z in ((1.966, .65), (-1.964, .61)):
        p.bead((x, 0, z), (.043, .048, .032), "brass")
        p.bead((x, 0, z+.023), (.032, .027, .024), "lamp")
    return p


def _cabin():
    p = _Part()
    stations = [-.67, -.55, -.37, -.12, .13, .38, .63, .88, 1.10, 1.30, 1.44, 1.54, 1.60]

    def arch(x):
        # The last bays contract into the pointed end of the observation car.
        f = max(.13, 1 - .85*max((x-.84)/.76, (-.37-x)/.35, 0)**2)
        w = min(.43*f**.68, .84*_waterlines(x)[0])
        base = .657
        rail = base + .146*f
        return ([(x, w, base)] +
                [(x, w*cos(pi*j/16), rail+.286*f*sin(pi*j/16)) for j in range(17)] +
                [(x, -w, base)])

    rows = [arch(x) for x in stations]
    p.skin(rows, lambda i, j: "blue" if i == 0 or j == 18 else "glass")
    for row in rows:
        p.tube(row, .019, "brass", 9)
        p.tube([(x-.009, y, z+.013) for x, y, z in row], .006, "gold", 6)
    for j in (0, 3, 9, 15, 18):
        p.tube([row[j] for row in rows], .022 if j in (0, 18) else .012, "gold")
    for side in (-1, 1):
        for i in range(1, len(rows)-2):
            # Two-sided, bevelled light boxes under the eaves. Real glowing
            # geometry, with shallow amber borders, behind separate glazing.
            a, b = rows[i:i+2]
            banks = []
            for row, dx in ((a, .011), (b, -.011)):
                x, w, z = row[0]
                h = row[9][2] - z
                banks.append([(x+dx, side*.67*w + dy, z + h*f) for dy, f in (
                    (.013, .02), (.013, .42), (.013, .53), (0, .56),
                    (-.013, .53), (-.013, .42), (-.013, .02))])
            p.skin(banks, lambda k, j: "milk" if j in (0, 5) else "honey", smooth=False)
            x, w, z = a[0]
            seat = min(.074, .36*(b[0][0]-x))
            p.bead((x+seat, side*.826*w, z+.041), (seat, .028, .078), "leather")
            if i in (2, 5, 8):
                p.bead((x+.12, side*.84*w, z+.151), (.024, .023, .028), "lamp")
        # A long gasket separates the cabin brass from the painted hull.
        ledge = [row[0 if side > 0 else -1] for row in rows]
        p.tube(ledge, .032, "chine")
        p.tube([(x, y + side*.022, z+.022) for x, y, z in ledge], .012, "gold")
    return p


def _machinery():
    p = _Part()
    # Turtleback over the aft turbine. Clamp below the bright rub rail.
    bonnet = []
    for i in range(25):
        t = i/24
        x = -1.926 + 1.30*t
        w, z, _ = _waterlines(x)
        h = .255 * sin(pi*t*.84)**.85 + .01
        bonnet.append([(x, .86*w*cos(pi*j/16), z+h*sin(pi*j/16)) for j in range(17)])
    p.skin(bonnet, "blue")
    for j in (2, 6, 8, 10, 14):
        p.tube([row[j] for row in bonnet], .008, "gold", 6)
    for i in (9, 15, 21):
        p.tube(bonnet[i], .011, "brass")
    p.turn(-1.07, 0, .972, [(-.205, .103), (-.158, .129), (.06, .117), (.14, .096)], "bronze")
    for x in (-1.25, -1.14, -.98):
        p.turn(x, 0, .972, [(-.018, .123), (0, .143), (.029, .139), (.039, .124)], "brass")
    for a in range(8):
        p.tube([(-1.268, 0, .972), (-1.286, .096*sin(a*pi/4), .972+.096*cos(a*pi/4))],
               .007, "gold", 5)
    p.bead((-1.283, 0, .972), (.033, .045, .045), "lamp")
    for side in (-1, 1):
        p.tube([(-1.13, .088*side, 1), (-.96, .236*side, 1.124),
                (-.68, .31*side, 1.165), (.245, .31*side, 1.165)], .036, "bronze")
        p.tube([(-1.145, .099*side, .975), (-.977, .26*side, 1.09),
                (-.66, .35*side, 1.123), (.22, .35*side, 1.123)], .012, "gold")
        p.tube([(-1.18, side*.13, .805), (-1.10, side*.075, .946)], .044, "brass")
    for x in (-.545, .131):
        p.tube([(x, -.425, 1.166), (x, .425, 1.166)], .037, "brass")
        for side in (-1, 1):
            p.tube([(x, .29*side, .986), (x, .25*side, 1.166)], .026, "iron")
            p.bead((x, .312*side, 1.166), (.051, .059, .053), "gold")
    return p


def _sails():
    p = _Part()
    for side in (-1, 1):
        shift = .265 if side < 0 else 0

        def sail(u, v):
            # A bowed trailing edge and a forward hinge. Camber each gore
            # separately so the light breaks across the hammered panels.
            aft = -.96 - .405*v*v + shift
            x = aft + (.08 + shift - aft)*u
            z = 1.238 + .062*u + (.555-.041*(side < 0))*(1-u)**.81*v + .023*v
            z += .052*sin(pi*u)*(2*v-1)
            y = .37 + .31*v*(1-u) + .042*(1-u) + .046*sin(pi*v)
            y += .022*abs(sin(pi*u*4))*sin(pi*v)
            return (x, side*y, z)

        shades = (("rose", "copper", "peach", "rose"),
                  ("copper", "peach", "copper", "peach"))
        rows = [[sail(i/24, j/8) for j in range(9)] for i in range(25)]
        p.skin(rows, lambda i, j: shades[j//4][i//6], loop=False, caps=False)
        for j in (0, 4, 8):
            path = [row[j] for row in rows]
            p.tube(path, .019 if j != 4 else .012, "bronze")
            p.tube([(x, y + side*.012, z+.008) for x, y, z in path], .008, "gold", 6)
        for i in (0, 6, 12, 18, 24):
            p.tube(rows[i], .014 if i == 0 else .009, "brass")
        for k in range(4):
            path = [sail((k+j/8)/4, j/8 if k%2 == 0 else 1-j/8) for j in range(9)]
            p.tube(path, .005, "gold", 5)
        for v in (0, 1):
            p.bead(sail(0, v), (.026, .026, .026), "gold")
        p.tube([(-.545, .383*side, 1.164), sail(0, 0)], .024, "brass")
        p.tube([(-.545, .383*side, 1.164), sail(.53, 0)], .020, "iron")
        p.tube([(.131, .383*side, 1.164), sail(1, .5)], .026, "brass")
        p.tube([(-1.115, .106*side, 1.013), sail(0, 1)], .006, "iron", 5)
        p.turn(.08 + shift, .37*side, 1.306,
               [(-.052, .058), (.07, .054), (.104, .041), (.118, .017)], "brass")
        p.turn(.08 + shift, .37*side, 1.306,
               [(-.042, .059), (-.014, .062), (.011, .059)], "iron")
    return p


def _runner(front, side, height):
    return ((1.046 if front else -1.118) + height*.54,
            side*((.375 if front else .59) - .31*height), height)


def _foils():
    p = _Part()
    for front in (False, True):
        for side in (-1, 1):
            rows = []
            for h, width in ((-.23, .052), (0, .074), (.284, .093), (.42, .133), (.54, .194)):
                x, y, z = _runner(front, side, h)
                rows.append([(x + width*cos(tau*j/14), y + width*.43*sin(tau*j/14), z)
                             for j in range(14)])
            p.skin(rows, lambda i, j: "brass" if j in (0, 1, 5, 6, 7, 8, 12, 13) else "iron")
            for j in (0, 7):
                p.tube([row[j] for row in rows], .012, "gold", 6)
            x, y, z = _runner(front, side, .465)
            p.turn(x, y, z, [(-.271, .011), (-.178, .048), (.101, .083), (.23, .012)], "brass")
            p.tube([(x-.14, y, z), (x+.09, y*.7, z+.12)], .048, "blue")
        # A submerged cambered blade joins each pair of swept struts.
        rows = []
        for i in range(-10, 11):
            a = i/10
            w = .152 - .105*a*a
            x, y, z = _runner(front, 1, -.216)
            rows.append([(x + w*cos(tau*j/10) - .12*a*a, y*1.38*a,
                          z + .064*a*a - w*.16*sin(tau*j/10)) for j in range(10)])
        p.skin(rows, lambda i, j: "brass" if j in (0, 9) else "iron")
    return p


def _wake():
    """Aerated streaks over the mean surface, split into threads as they age."""
    p = _Part()
    rng = Random(829)
    flakes = Random(35)
    for front in (False, True):
        for side in (-1, 1):
            ox, oy, _ = _runner(front, side, 0)
            length = 2.45 if front else 6.46
            for lane in (-1, 0, 1):
                phase = rng.uniform(0, tau)
                steps = int(length*24)
                rows = []
                for i in range(steps+1):
                    t = i/steps
                    d = length*t
                    x = ox+.107-d
                    # The whole pair follows the same turn out of the harbour.
                    y = oy + side*d*.088 - d*d*.045
                    y += lane*(.052 + .072*d) + (.025+.056*t)*sin(phase+12*d)
                    width = (.129 if not front else .076)*(1-.91*t)*rng.uniform(.53, 1.35)
                    if lane:
                        width *= .52
                    z = .015 + (.032+.077*exp(-5*d))*rng.random()*(1-t)
                    if lane == 0 and flakes.random() > t*.84:
                        w = width*flakes.uniform(.28, .84)
                        p.fleck(x, y+width*flakes.uniform(-1, 1), .65*z,
                                1.5*w, .78*w, .021+.37*w, "froth")
                    rows.append([(x, y-width, -.013), (x, y-.34*width, z*.61),
                                 (x, y, z), (x, y+.57*width, z*.39), (x, y+width, -.017)])
                    if (i == steps or rng.random() < t*t*.32) and len(rows) >= 2:
                        p.skin(rows, lambda k, j: "froth" if j in (1, 2) else "lace",
                               loop=False, caps=False, smooth=False)
                        rows = []

            # A broken crest just behind each strut with sparse suspended spray.
            for i in range(65 if front else 139):
                t = rng.random()**2
                d = length*t*.77
                x = ox+.089-d
                s = side*rng.uniform(-1, 1)
                y = oy + side*d*.088 - d*d*.045 + s*(.127+.21*d)
                h = .07 + .147*exp(-4*(d-.31)**2)
                z = rng.uniform(.013, .057) + h*rng.random()**2
                size = rng.uniform(.004, .022)*(1-.48*t)
                key = "froth" if z < .086 else "spray"
                p.fleck(x, y, z, size*1.66, size, size, key)
    return p


def build(scene, state="field", *, broken=False, water=None):
    """Build once in a clean scene. Control keeps the same craft with lights off."""
    if state not in ("field", "control"):
        raise ValueError(f"Unknown Tide Ferry state {state!r}")
    mood = scene.get("tideMood", "dawn")
    lit = bool(state == "field" and scene.get("tideCabin", True) and mood != "day")
    palette = _palette(lit)
    collection = bpy.data.collections.new(_PREFIX + "The dawn launch")
    scene.collection.children.link(collection)
    counts = {}
    wake = _wake
    if broken:
        from .spindrift import trail
        wake = lambda: trail(water)
    for name, make in (
        ("Enamel and gold", _hull),
        ("Observation car", _cabin),
        ("Aft turbine", _machinery),
        ("Celestial sails", _sails),
        ("Runners", _foils),
        ("Spray and wake", wake),
    ):
        counts[name] = make().finish(name, collection, palette)
    return {"state": state, "mood": mood, "lit": lit, "faces": counts,
            "centre_m": list(_ORIGIN), "yaw_deg": 20.5, "hull_length_m": 3.95,
            "light": "Luminous cabin panels and running lights behind thin glazing",
            "wake": ("Broken crests over the swell" if broken else
                     "Fixed surface foam and spray at the nominal waterline")}
