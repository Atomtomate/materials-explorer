"""The Tide Gate • the high waterworks and the Meridian Observatory.

A handful of mesh batches with real openings and silhouette detail, in metres.
The terraces have their own local random seeds. Optional lights in the occupied rooms.
"""
from math import cos, sin, tau, pi, sqrt
from random import Random

import bpy
from mathutils import Vector as V


# Linear base colours. A fourth entry controls the spatial frequency of
# mineral deposits or rolling patina variation in the stone and sheet copper.
_FINISH = {
    #                              metal   roughness
    "ivory":   ((.88, .705, .49),   .00, .57, 2.1),
    "cream":   ((.97, .855, .62),   .00, .46),
    "sand":    ((.58, .388, .226),  .02, .56),
    "honey":   ((.98, .537, .139),  .74, .247),
    "copper":  ((.73, .275, .07),   .73, .29),
    "bronze":  ((.28, .116, .045),  .67, .33),
    "sea":     ((.089, .403, .365), .42, .39, 2.6),
    "bloom":   ((.194, .523, .437), .46, .38, 2.6),
    "seam":    ((.027, .131, .131), .57, .33),
    "blue":    ((.014, .053, .23),  .27, .29),
    "glaze":   ((.012, .038, .074), .28, .158),
    "watch":   ((.012, .038, .074), .28, .158),
    "ink":     ((.009, .019, .042), .09, .59),
    "spruce":  ((.037, .106, .044), .00, .79),
    "needle":  ((.108, .217, .049), .00, .78),
    "sunbud":  ((.282, .373, .047), .00, .75),
    "bark":    ((.132, .059, .019), .00, .78),
    "moss":    ((.182, .253, .061), .00, .84, 5.3),
    "flint":   ((.193, .179, .179), .00, .76, 1.6),
    "shale":   ((.348, .326, .295), .00, .71, 1.7),
    "bluff":   ((.593, .49, .342),  .00, .68, 1.8),
    "chalk":   ((.774, .621, .458), .00, .65, 1.5),
    "ridge":   ((.248, .25, .294),  .00, .85),
    "spur":    ((.43, .409, .399),  .00, .81),
    "mesa":    ((.56, .54, .544),   .00, .77),
    "peak":    ((.737, .679, .559), .00, .73),
}
_UP = V((0, 0, 1))
_FRONT = V((0, -1, 0))


def _finish(key):
    rgb, metal, rough, *strata = _FINISH[key]
    mat = bpy.data.materials.new("City • " + key)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    nodes, wire = mat.node_tree.nodes, mat.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    if strata:
        # The object's coordinates are metres, shared across every slab.
        tc = nodes.new("ShaderNodeTexCoord")
        tc.location = (-1060, 200)
        scale = nodes.new("ShaderNodeVectorMath")
        scale.location = (-830, 200)
        scale.operation = 'MULTIPLY'
        scale.inputs[1].default_value = (2.1, 1.6, .59)
        wire(tc.outputs["Object"], scale.inputs[0])
        noise = nodes.new("ShaderNodeTexNoise")
        noise.location = (-620, 200)
        noise.inputs["Scale"].default_value = strata[0]
        noise.inputs["Detail"].default_value = 3.2
        noise.inputs["Roughness"].default_value = .66
        wire(scale.outputs[0], noise.inputs[0])
        mix = nodes.new("ShaderNodeValToRGB")
        mix.location = (-385, 200)
        a, b = mix.color_ramp.elements
        a.position, b.position = .299, .655
        floor = .71 if key == "ivory" else .435
        a.color = (*(v*floor for v in rgb), 1)
        b.color = (*(min(1.0, v*1.13) for v in rgb), 1)
        wire(noise.outputs["Fac"], mix.inputs[0])
        wire(mix.outputs[0], shader.inputs["Base Color"])
    return mat


def _basis(n):
    k = V(n).normalized()
    x = (_UP if abs(k.z) < .98 else _FRONT).cross(k).normalized()
    return x, k.cross(x), k


class _Batch:
    """Assemble local shapes in memory and link just one editable mesh per site."""
    def __init__(self, collection, materials, name):
        self.name = "City • " + name
        self.collection = collection
        self.materials = materials
        self.slots = {}
        self.pts, self.faces, self.ids, self.smooth = [], [], [], []

    def face(self, key, loop, smooth=False):
        self.faces.append(loop)
        self.ids.append(self.slots.setdefault(key, len(self.slots)))
        self.smooth.append(smooth)

    def loops(self, key, rings, smooth=False, closed=False):
        """Join CCW rings along their normal. Optionally cycle back for a torus."""
        base = len(self.pts)
        n = len(rings[0])
        self.pts.extend(p for row in rings for p in row)
        for j in range(len(rings) - (not closed)):
            a = base + j*n
            b = base + ((j+1) % len(rings))*n
            for i in range(n):
                u = (i+1) % n
                self.face(key, (a+i, a+u, b+u, b+i), smooth)
        if not closed:
            self.face(key, tuple(reversed(range(base, base+n))))
            last = len(self.pts)
            self.face(key, tuple(range(last-n, last)))

    def bar(self, key, center, size, yaw=0):
        c = V(center)
        u = V((cos(yaw), sin(yaw), 0)) * (.5*size[0])
        v = V((-sin(yaw), cos(yaw), 0)) * (.5*size[1])
        w = _UP * (.5*size[2])
        self.loops(key, [[c+h+d for d in (-u-v, u-v, u+v, -u+v)] for h in (-w, w)])

    def rod(self, key, start, end, r, r2=None, n=10):
        p, q = V(start), V(end)
        u, v, _ = _basis(q-p)
        directions = [cos(a*tau/n)*u + sin(a*tau/n)*v for a in range(n)]
        self.loops(key, [[pt+d*radius for d in directions]
                         for pt, radius in ((p, r), (q, r if r2 is None else r2))], n >= 12)

    def drum(self, key, x, y, z, h, r, r2=None, n=48):
        self.rod(key, (x, y, z), (x, y, z+h), r, r2, n)

    def hoop(self, key, center, normal, radius, wire, n=40, sides=6):
        u, v, k = _basis(normal)
        rings = []
        for i in range(n):
            radial = cos(i*tau/n)*u + sin(i*tau/n)*v
            rings.append([V(center) + radial*(radius + wire*cos(tau*j/sides))
                          - k*(wire*sin(tau*j/sides)) for j in range(sides)])
        self.loops(key, rings, True, closed=True)

    def lump(self, key, center, axes, rng=None, n=7):
        """A low broad tuft or a smooth finial with small pole flats."""
        c = V(center)
        rough = rng is not None
        radii = [rng.uniform(.73, 1.21) if rough else 1 for _ in range(n)]
        levels = (-.81, .02, .75) if rough else (-.986, -.83, -.5, 0, .5, .83, .986)
        rings = []
        for t in levels:
            ring = []
            for i in range(n):
                a = tau*(i+.22*t)/n
                k = sqrt(1-t*t)*radii[i]
                h = t + (rng.uniform(-.21, .22) if rough else 0)
                ring.append(c+V((axes[0]*cos(a)*k, axes[1]*sin(a)*k, axes[2]*h)))
            rings.append(ring)
        self.loops(key, rings, not rough)

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.pts, [], self.faces)
        for key in self.slots:
            if key not in self.materials:
                self.materials[key] = _finish(key)
            mesh.materials.append(self.materials[key])
        mesh.polygons.foreach_set('material_index', self.ids)
        mesh.polygons.foreach_set('use_smooth', self.smooth)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        self.collection.objects.link(obj)
        return len(mesh.loop_triangles)


def _drum_windows(b, x, y, z, height, radius, count):
    """Round-headed panes deeply framed by pilasters on the sea façade."""
    for i in range(-count//4, count//4+1):
        a = i*tau/count+.18
        f = V((sin(a), -cos(a), 0))
        c = V((x, y, z)) + f*radius
        w = radius*pi/count*.49
        h = height - w
        pane = "watch" if i%5 in (0,1,3) else "glaze"
        b.bar(pane, c+_UP*h*.5, (2*w, radius*.067, h), a)
        b.rod(pane, c+_UP*h-f*.04, c+_UP*h+f*(.032*radius), w, n=14)
        b.bar("honey", c+_UP*.5*height+f*.039*radius,
              (.024*radius, radius*.026, height), a)
        b.bar("cream", c+f*.025*radius, (w*2.7, radius*.085, .046*radius), a)
        a += pi/count
        pier = V((x, y, z)) + V((sin(a), -cos(a), 0))*radius
        b.bar("cream", pier+_UP*(.48*height),
              (w*.66, radius*.114, height*1.41), a)
        b.bar("sand", pier+_UP*(height*1.064),
              (w*1.12, radius*.156, .063*radius), a)


def _dome(b, x, y, z, r, tall=False):
    """Ribbed copper shell. Omit a sector for the planetarium's telescope."""
    count = 24 if tall else 16
    steps = 10 if tall else 7
    centre = V((x, y, z))
    aim = .857

    def point(a, lat, s):
        return centre + r*s*V((sin(a)*cos(lat), -cos(a)*cos(lat), sin(lat)))

    if tall:
        # The dark inner lining is substantially recessed behind the shutter.
        b.loops("ink", [[point(tau*i/32, 1.51*j/10, .759) for i in range(32)]
                       for j in range(11)], True)
    for i in range(count):
        if tall and i in (0, 1, count-2, count-1):
            continue
        a, d = aim+i*tau/count, tau/count
        base = len(b.pts)
        for j in range(steps+1):
            b.pts.extend(point(a+d*k/3, 1.541*j/steps, 1) for k in range(4))
        key = "bloom" if i % 5 in (1, 2) else "sea"
        for j in range(steps):
            for k in range(3):
                u = base+j*4+k
                b.face(key, (u, u+1, u+5, u+4), True)
        # Separate raised standing seams. The two edges flanking the shutter
        # are wider and brass capped, including the clockwise closing edge.
        for side in ([a, a+d] if tall and i == count-3 else [a]):
            edge = tall and (i == 2 or side > a)
            half = .020 if edge else .009
            b.loops("honey" if edge else "seam",
                    [[point(side+da, 1.544*j/steps, offset)
                      for da, offset in ((-half, 1.018), (half, 1.018),
                                         (half, .986), (-half, .986))]
                     for j in range(steps+1)])
    b.drum("seam", x, y, z+.973*r, .041*r, .226*r, .121*r, n=24)
    b.drum("honey", x, y, z+1.01*r, .024*r, .136*r, .103*r, n=20)
    if not tall:
        b.drum("honey", x, y, z+1.025*r, .16*r, .039*r, .012*r, n=8)
        return
    # Taper, stepped draw tube, bright collar and a recessed blue objective.
    q = V((sin(aim)*cos(.345), -cos(aim)*cos(.345), sin(.345)))
    origin = centre + _UP*.084*r
    for start, end, width, end_width, key in (
            (.42, 1.05, .083, .087, "bronze"), (.85, 1.01, .137, .13, "honey"),
            (1, 1.42, .109, .101, "copper"), (1.11, 1.36, .116, .106, "honey"),
            (1.375, 1.474, .131, .13, "bronze"), (1.46, 1.66, .122, .14, "honey"),
            (1.657, 1.665, .110, .11, "glaze")):
        b.rod(key, origin+q*(start*r), origin+q*(end*r), width*r, end_width*r, n=24)
    b.hoop("honey", origin+q*1.665*r, q, .128*r, .016*r, n=24)


def _observatory(b):
    for x, y, z, r, tall in ((-7.24, 40.55, 12.14, 2.26, True),
                             (-4.12, 35.1, 8.86, .869, False)):
        for h, thickness, rel, end, key in (
                (-1.38, .36, 1.17, 1.159, "sand"),
                (-1.056, .073, 1.183, 1.155, "cream"),
                (-.995, .867, 1.091, 1.068, "ivory"),
                (-.202, .078, 1.078, 1.152, "cream"),
                (-.139, .051, 1.154, 1.154, "sand"),
                (-.091, .019, 1.16, 1.161, "honey"),
                (-.074, .089, 1.03, 1.03, "blue"),
                (.008, .041, 1.044, 1.001, "honey")):
            b.drum(key, x, y, z+h*r, thickness*r, rel*r, end*r)
        _drum_windows(b, x, y, z-.827*r, .53*r, 1.075*r, 18 if tall else 14)
        _dome(b, x, y, z, r, tall)
        for i in range(15 if tall else 9):
            angle = -.89 + i*(.16 if tall else .236)
            p = (x+1.043*r*sin(angle), y-1.043*r*cos(angle), z-.035*r)
            b.lump("honey", p, (.016*r,)*3, n=6)

    # Stepped portico, retaining walls and the outer rim of the smaller dome.
    for x, y, z, width, depth in ((-8.8, 39.9, 10.1, 7.2, 4.65),
                                   (-4.66, 35.95, 8.02, 4.72, 4.1),
                                   (-2.03, 42.24, 9.02, 5.86, 4.57)):
        b.bar("ivory", (x, y, z-.74), (width, depth, 1.52))
        b.bar("cream", (x, y, z+.032), (width+.12, depth+.15, .12))
        for i in range(int(width/.76)):
            q = V((x-width*.5+.37+i*.76, y-depth*.5, z))
            b.bar("sand", q-.58*_UP, (.103, .177, 1.21))
            b.bar("cream", q+.144*_UP, (.15, .172, .337))
            b.bar("honey", q+.33*_UP, (.139, .158, .058))
        b.bar("bronze", (x, y-depth*.5, z+.238), (width, .045, .045))
    for x, y, z in ((-12.77, 45, 14.2), (-12.08, 46, 14.74), (-11.34, 46, 13.97)):
        _spire(b, x, y, 9.43, z-9.43, .235, True)


def _meridian_clock(b):
    """Clock and wire armillary above the sunset terraces."""
    a = -.31
    u, f = V((cos(a), sin(a), 0)), V((sin(a), -cos(a), 0))
    c = V((-2.84, 45.4, 11.43))

    def block(key, offset, w, d, h):
        b.bar(key, c+_UP*offset, (w, d, h), a)

    block("sand", -1.94, 2.235, 2.14, 1.2)
    block("ivory", -.79, 1.85, 1.72, 4.44)
    block("blue", .16, 1.96, 1.766, 1.914)
    for sx in (-1, 1):
        for sy in (-1, 1):
            corner = c+sx*u*.893+sy*f*.815
            b.bar("cream", corner-.686*_UP, (.195, .178, 4.26), a)
            b.bar("honey", corner+1.144*_UP, (.256, .25, .143), a)
            b.rod("bronze", corner+1.54*_UP, corner+2.234*_UP, .07, .018)
            b.lump("honey", corner+2.117*_UP, (.081, .081, .114))
    for off, key, w, h in ((-.96, "cream", 2.05, .18), (-.80, "honey", 2, .073),
                           (1.248, "sand", 2.07, .17), (1.39, "cream", 2.201, .16),
                           (1.504, "honey", 2.23, .107), (1.6, "blue", 1.90, .13)):
        block(key, off, w, w*.95, h)
    p = c+1.023*f
    b.rod("bronze", p-.2*f, p+.028*f, .868, n=40)
    b.rod("cream", p+.025*f, p+.052*f, .745, n=40)
    b.hoop("honey", p+.067*f, f, .786, .071, n=48)
    b.hoop("copper", p+.068*f, f, .554, .028, n=40)
    for i in range(12):
        direction = u*sin(tau*i/12)+_UP*cos(tau*i/12)
        tick = p+.074*f
        b.rod("bronze", tick+.566*direction, tick+.683*direction,
              .046 if i % 3 == 0 else .024, n=6)
        if i % 3 == 0:
            b.rod("honey", tick+.133*direction, tick+.55*direction, .04, .011, n=6)
    for du, dz in ((-.318, .412), (.347, .128)):
        b.rod("ink", p+f*.117, p+f*.117+du*u+dz*_UP, .066, .025, n=8)
    b.lump("honey", p+f*.16, (.137,)*3, n=10)

    # A bronze axle, gilt orbit nodes and two non-coplanar great circles.
    q = c+2.665*_UP+.129*u
    b.rod("bronze", q-1.113*_UP, q+1.493*_UP, .113, .045)
    b.hoop("honey", q+.294*u, (.01, -.983, .17), .872, .043, n=48)
    b.hoop("copper", q-.31*u, (.699, -.641, -.249), .736, .044)
    b.hoop("honey", q-.188*f, (0, -.338, .90), 1.213, .033)
    for off, radius in ((0, .255), (1.163, .134), (1.361, .193)):
        b.lump("honey", q+_UP*off, (radius, radius, radius*1.081), n=12)
    b.rod("honey", q+1.47*_UP, q+2.011*_UP, .087, .013)
    for dx, dz in ((1.149, .126), (-.86, -.158), (.57, .806)):
        b.lump("honey", q+u*dx+_UP*dz, (.103,)*3)


def _spire(b, x, y, z, h, r, near=False):
    base, roof, cap = ("ivory", "sea", "honey") if near else ("spur", "ridge", "peak")
    if not near:
        # Sink a narrow foundation into the highly irregular far ridgelines.
        b.drum(base, x, y, z*.36, z*.64, r*1.13, r*.98, n=8)
    for start, dz, w1, w2, key in (
            (-.13, .73, 1, .812, base), (.472, .049, 1.046, 1.034, cap),
            (.52, .177, .726, .693, roof), (.676, .039, .932, 1.053, cap),
            (.715, .228, .924, .108, roof), (.911, .089, .183, .056, cap)):
        b.drum(key, x, y, z+start*h, dz*h, r*w1, r*w2, n=8)


def _waterworks(b):
    # The outermost springers lap the back of the great gate's 3.8 m piers.
    y, pitch, bay_count = 65, 3.073, 5
    rx, rz, spring = 1.179, 1.354, 6.991
    for start in (10.623-pitch*bay_count, 32.377):
        width = pitch*bay_count
        for i in range(bay_count+1):
            x = start+i*pitch
            b.bar("ivory", (x, y, 3.144), (pitch-2*rx, 1.292, (spring-3.144)*2))
            b.bar("cream", (x, y-.685, 3.015), (.356, .192, 7.24))
            for z, h, w, key in ((.485, .632, 1.107, "sand"), (.902, .216, .932, "cream"),
                                 (6.838, .167, .754, "sand"), (6.986, .126, .791, "honey"),
                                 (7.914, 1.803, .409, "ivory"), (8.736, .148, .569, "cream"),
                                 (9.119, .403, .186, "sand"), (9.357, .093, .184, "honey")):
                b.bar(key, (x, y-.109, z), (w, 1.418, h))
            if i == bay_count:
                break
            c = x+pitch*.5

            def arch(a, t=0):
                return c+(rx+t)*sin(a), spring+(rz+t)*cos(a)

            # A spandrel with a genuine curved lower edge and an open soffit.
            outline = [arch(pi*(j/24-.5)) for j in range(25)]
            outline += [(c+rx, 8.82), (c-rx, 8.82)]
            b.loops("ivory", [[(u, d, z) for u, z in outline]
                               for d in (y+.609, y-.611)])
            for j in range(13):
                left = pi*(j/13-.5)
                right = pi*((j+1)/13-.5)
                relief = .261 if j == 6 else .156
                p = [arch(left, -.023), arch(right, -.023),
                     arch(right-.005, relief), arch(left+.005, relief)]
                key = "honey" if j == 6 else ("sand" if j % 3 == 2 else "cream")
                b.loops(key, [[(u, d, z) for u, z in p]
                              for d in (y-.60, y-.705)])
            for j in range(12):
                p, q = (arch(pi*((j+k)/12-.5), -.026) for k in (0, 1))
                b.rod("honey", (p[0], y-.702, p[1]), (q[0], y-.702, q[1]), .034, n=6)
            for dx in (-.88, 0, .88):
                b.bar("bronze", (c+dx, y-.57, 9.131), (.06, .081, .299))
        for z, d, h, key in ((8.863, 1.493, .158, "sand"), (8.966, 1.615, .068, "cream")):
            b.bar(key, (start+width*.5, y, z), (width+.451, d, h))
        b.bar("honey", (start+width*.5, y-.568, 9.238), (width, .065, .061))
    for x, h in ((3.475, 3.041), (4.063, 1.97), (35.21, 2.487)):
        _spire(b, x, 65.284, 9.0, h, .182, True)


def _crag(b, rng, x, y, z, width, depth, key, *, base=-1.38, far=False):
    """Split, leaning rock with jointed flanks, a broken lip and an uneven crown."""
    n = 7 if far else 9
    bearing = rng.uniform(-.45, .45)
    lean = rng.uniform(-.377, .23)*width
    h = z-base
    offsets = []
    for i in range(n):
        a = bearing + tau*(i+rng.uniform(-.179, .179))/n
        length = rng.uniform(.81, 1.15)
        offsets.append((cos(a)*length, sin(a)*length, rng.uniform(-.09, .035)))
    rings = []
    for t, r in ((0, 1.53), (.27, 1.171), (.72, 1.028), (.924, .937), (1, .618)):
        row = []
        for u, v, dz in offsets:
            k = r*rng.uniform(.896, 1.093)
            row.append((x+(1-t)*lean+u*width*k, y+v*depth*k,
                        base+h*(t+dz*t+rng.uniform(-.022, .022))))
        rings.append(row)
    b.loops(key, rings)


def _brush(b, rng, x, y, z, scale):
    for i in range(4):
        k = scale*rng.uniform(.63, 1.14)
        p = x+rng.uniform(-.64, .62)*scale, y+rng.uniform(-.44, .42)*scale, z+i*.079*scale
        b.lump(("spruce", "needle", "needle", "sunbud")[i], p, (k, k*.82, k*.571), rng, 6)


def _pine(b, x, y, z, size, seed):
    """Windswept umbrella crown. Form the silhouette with a few clusters of
    asymmetric sprays on forked limbs, leaving windows of sky under the crown."""
    rng = Random(seed)
    foot = V((x, y, z))

    def p(i, j, h):
        return foot+size*V((i, j, h))

    def limb(a, c, r, r2):
        b.rod("bark", a, c, r*size, r2*size, n=6)

    bend = p(.089, -.016, .241)
    elbow = p(.273, .033, .451)
    top = p(.205, -.014, .696)
    limb(p(-.04, 0, -.084), bend, .069, .056)
    limb(bend, elbow, .058, .042)
    limb(elbow, top, .043, .025)
    for i in range(8):
        a = i*2.39
        spread = rng.uniform(.505, .792) if i < 6 else .274
        end = p(.286+spread*cos(a), .637*spread*sin(a), .819-.282*spread+rng.uniform(-.078, .052))
        root = elbow if i % 2 == 0 else top
        fork = root.lerp(end, .55) - _UP*(.056*size)
        limb(root, fork, .022, .014)
        limb(fork, end, .015, .009)
        for j in range(3):
            s = (1.01-j*.23)*rng.uniform(.175, .282)*size
            twig = end + size*V((rng.uniform(-.127, .141), rng.uniform(-.127, .111), .053+.045*j))
            limb(fork, twig, .009, .004)
            b.lump(("spruce", "needle", "sunbud")[j], twig, (s, .669*s, .327*s), rng, 6)


def _ledge(b, rng, points, keys, density=.8, far=False):
    """A continuous jagged coastline, enriched with smaller outcroppings."""
    samples = []
    for a, end in zip(points, points[1:]):
        p, q = V(a), V(end)
        count = max(1, round((q-p).length/density))
        for i in range(count):
            samples.append(p.lerp(q, i/count))
    samples.append(V(points[-1]))
    for i, (x, y, z) in enumerate(samples):
        w = rng.uniform(.672, 1.064)*density
        d = rng.uniform(.886, 1.487)*density
        h = z+rng.uniform(-.256, .19)*density
        _crag(b, rng, x, y, h, w, d, rng.choice(keys), far=far)
        if far:
            continue
        if rng.random() < .83:
            q = z*rng.uniform(.37, .88)
            _crag(b, rng, x+.38*w, y-.99*d, q, .567*w, .571*d, rng.choice(keys))
            if i % 4 == 2:
                _brush(b, rng, x+.38*w, y-.99*d, q-.079, .327*w)
        _crag(b, rng, x, y, h+.036, w*.762, d*.734, "moss", base=h-.372*w)
        if i % 2 == 0:
            _brush(b, rng, x, y, h, .512*w)


def _coast(b):
    rng = Random(4853)
    dark = ("flint", "shale", "bluff", "shale")
    sun = ("shale", "bluff", "chalk", "bluff")
    # Left promontory. The last buttress stands back from the spillway mouth.
    _ledge(b, rng, [(-15.5, 18.6, 6.29), (-11.6, 18.8, 5.254), (-9.8, 21.3, 5.75),
                    (-7.81, 20.818, 6.132), (-6.5, 22.05, 5.349), (-5.136, 22.8, 5.81)],
           dark, .718)
    _ledge(b, rng, [(-19.1, 25.9, 7.923), (-11.74, 26.1, 7.42), (-9.413, 26, 6.71),
                    (-6.142, 25.4, 6.438), (-3.82, 25.595, 6.712), (-2.03, 26.16, 5.954),
                    (-.466, 26.62, 5.94), (.676, 28.9, 4.187), (1.32, 30.1, 3.312)],
           dark, .93)

    # Recessed bed for the copper lining. Keep the 22.304 m rear plate visible.
    b.bar("flint", (-2.111, 24.36, 2.64), (3.654, 4.02, 6.49))
    for i in range(13):
        x = -4.25+.362*i
        w = rng.uniform(.287, .48)
        y = 22.34+rng.uniform(-.13, .23)
        h = rng.uniform(2.077, 2.884)
        _crag(b, rng, x, y, h, w, w*1.32, rng.choice(dark))
        _crag(b, rng, x+.164, y-.444, h*rng.uniform(.43, .724), w*.898, w, rng.choice(dark))
    for i in range(8):
        _crag(b, rng, -4.476+i*.08, 23.613+i*.187, 5.3+rng.uniform(-.229, .744),
              .55, .578, rng.choice(dark))
    for i in range(7):
        x = -.21+.134*i
        h = 5.073-i*.371
        _crag(b, rng, x, 23.39+i*.32, h, .41, .501, rng.choice(dark))
        _brush(b, rng, x, 23.39+i*.32, h, .212)

    # Warm terrace above the sea cliffs and the two receding outcrops.
    _ledge(b, rng, [(-18.4, 34.8, 8.67), (-10.37, 33.616, 9.228), (-8.006, 33.4, 8.963),
                    (-6.95, 31.7, 7.533), (-3.981, 31.3, 7.215), (-1.132, 32.8, 6.225),
                    (.938, 34.49, 5.261)], sun, 1.061)
    _ledge(b, rng, [(-12.2, 39.16, 9.915), (-7.59, 39.961, 9.81), (-5.748, 39.65, 8.649),
                    (-1.24, 39.7, 8.012), (.314, 40.776, 8.746), (1.4, 42.8, 8.546),
                    (2.12, 45.65, 6.671), (3.118, 49.402, 5.345)], sun, 1.174)
    _ledge(b, rng, [(-8.33, 45.983, 9.632), (-2.918, 45.8, 9.273),
                    (.817, 46.68, 8.836), (2.01, 50.187, 7.136), (3.93, 56.456, 6.571),
                    (6.631, 60.488, 5.3)], sun, 1.418)
    # Right bank. The water gap runs between this toe and the gate pier.
    _ledge(b, rng, [(31.93, 59.14, 4.7), (33.09, 58.77, 5.457), (34.13, 57.478, 5.838),
                    (36.59, 57.25, 4.859), (39.344, 56.82, 6.26)], dark, .989)
    for i in range(40):
        x = rng.uniform(-12.747, -5.76) if i < 26 else rng.uniform(-4.481, .416)
        y = rng.uniform(17.968, 20.901) if i < 26 else rng.uniform(21.442, 22.3)
        _crag(b, rng, x, y, rng.uniform(.084, .759), rng.uniform(.131, .591),
              rng.uniform(.187, .676), rng.choice(dark), base=-.495)
    _crag(b, rng, -12.07, 23.7, 5.326, 1.858, 2.98, "shale")
    _crag(b, rng, -11.94, 45.62, 9.881, 3.345, 3.624, "bluff")


_PINES = (
    (-12.07, 23.7, 5.328, 1.967), (-10.45, 26.08, 7.177, 1.65),
    (-7.653, 33.59, 8.86, 1.316), (-5.933, 31.854, 7.252, 1.02),
    (-4.882, 26.064, 6.238, 1.132), (.365, 41.342, 9.074, 2.469),
    (2.201, 49.819, 7.491, 1.519), (6.24, 65.33, 9, 1.468),
    (36.416, 65.3, 9, 1.812),
)


def _groves(b):
    for i, pos in enumerate(_PINES):
        _pine(b, *pos, 419+i)


def _far(b):
    rng = Random(7651)
    # Stack the rim of the caldera behind the bridge and keep a continuous
    # channel beyond it. No kind of scenery crosses the two lighthouse rays.
    _ledge(b, rng, [(-42, 114, 18), (-14, 111, 12.3), (2, 114, 13.2), (7.4, 115, 16.03),
                    (11.733, 116, 19.8), (14.933, 115.1, 21.43), (18.7, 116, 18.21),
                    (21.441, 119.642, 11.31)], ("ridge", "spur"), 2.151, True)
    _ledge(b, rng, [(-39.734, 194, 19.84), (-10.24, 193, 21.1), (6.48, 191, 24.44),
                    (18.028, 194, 28.38), (28.185, 194.5, 23.61), (32.132, 196.2, 17.42),
                    (35.8, 201, 8.19)], ("mesa", "peak", "spur"), 3.481, True)
    _ledge(b, rng, [(52.185, 117.41, 5.318), (55.629, 116.345, 8.364),
                    (58.995, 115, 11.93), (66.113, 113, 12.6), (72.15, 112.9, 15.26)],
           ("ridge", "spur"), 1.861, True)
    _ledge(b, rng, [(85.593, 189, 9.91), (91.13, 184, 12.472), (98.18, 184.44, 21.736),
                    (103.89, 190, 27.1), (109.851, 191.8, 31.7), (123.25, 197, 26.167)],
           ("mesa", "peak", "spur"), 3.296, True)
    for x, y, z, h, r in (
            (12.917, 115.4, 19.89, 2.24, .49), (14.63, 115.48, 20.48, 3.301, .461),
            (15.96, 116.13, 19.11, 3.605, .528), (16.71, 116.2, 18.37, 2.38, .382),
            (31.7, 196.31, 16.126, 4.657, .613), (33.4, 197.163, 13.04, 5.931, .49),
            (53.231, 117.763, 5.239, 5.161, .428), (54.234, 117.33, 6.131, 2.258, .378),
            (55.146, 117.34, 7.437, 5.896, .568), (56.631, 116.356, 7.94, 3.266, .417),
            (57.353, 115.1, 8.321, 3.412, .517), (92.614, 184.142, 12.73, 4.43, .73)):
        _spire(b, x, y, z, h, r)


def build(scene, state="field"):
    """Keep the domes dark unless the host enables the watch. Control omits the groves."""
    if state not in ("field", "control"):
        raise ValueError(f"Unknown city state {state!r}")
    collection = bpy.data.collections.new("City • The high waterworks")
    scene.collection.children.link(collection)
    mats, triangles = {}, {}
    sites = [("Headlands", _coast), ("Copper domes", _observatory),
             ("Meridian clock", _meridian_clock), ("Aqueduct", _waterworks),
             ("Outer caldera", _far)]
    if state == "field":
        sites.append(("Stone pines", _groves))
    for title, make in sites:
        batch = _Batch(collection, mats, title)
        make(batch)
        triangles[title] = batch.finish()
    active = scene.get('tideMood') in ('dawn','night') and bool(scene.get('tideWatch',False))
    lit = mats["watch"].node_tree.nodes["Principled BSDF"]
    lit.inputs["Emission Color"].default_value = (1.,.452,.121,1.)
    lit.inputs["Emission Strength"].default_value = 3.1 if active else 0.
    return {
        "watch": active, "state": state, "mood": scene.get("tideMood", "dawn"),
        "collection": collection.name, "triangles": triangles, "materials": len(mats),
        "walkZ": 9, "shelfY": 22.35, "domes": 2, "bays": 10, "lights": 0,
    }
