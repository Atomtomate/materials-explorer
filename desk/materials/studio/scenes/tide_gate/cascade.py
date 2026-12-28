"""Tide Gate • the cliff aqueduct, free nappe and splash at its foot.

The travelling water is a posed cross-section sweep. Time runs from zero
at the sill to one at the sea. Closed refracting tongues carry the bulk,
with partial lengths of entrained air and small independent spray paths.
"""
from math import cos, sin, sqrt, hypot, pi, tau
from random import Random

import bpy
from mathutils import Vector


LIP = (-1.92, 21.60, 4.0)
IMPACT = (-1.17, 19.0, 0.0)
WIDTH = 2.25
G = 9.81
THROW = LIP[1] - IMPACT[1]
DRIFT = IMPACT[0] - LIP[0]
HEIGHT = LIP[2] - IMPACT[2]
FLIGHT = sqrt(2 * HEIGHT / G)
PREFIX = 'Cascade • '


def _finish(label, color, roughness, metal=0, grain=0, dark=None, transmission=None, scatter=0):
    """A wet air / water boundary or a weathered solid in linear RGB."""
    mat = bpy.data.materials.new(PREFIX + label)
    mat.diffuse_color = (*color, 1)
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    surface = tree.nodes.get('Principled BSDF')
    surface.inputs['Base Color'].default_value = (*color, 1)
    surface.inputs['Roughness'].default_value = roughness
    surface.inputs['Metallic'].default_value = metal
    if grain:
        coord = add('ShaderNodeNewGeometry')
        coord.location = (-980, 100)
        noise = add('ShaderNodeTexNoise')
        noise.location = (-765, 100)
        noise.inputs['Scale'].default_value = grain
        noise.inputs['Detail'].default_value = 3.0
        link(coord.outputs['Position'], noise.inputs['Vector'])
        if dark:
            ramp = add('ShaderNodeValToRGB')
            ramp.location = (-495, 400)
            a, b = ramp.color_ramp.elements
            a.position, a.color = .29, (*dark, 1)
            b.position, b.color = .63, (*color, 1)
            link(noise.outputs['Fac'], ramp.inputs['Fac'])
            link(ramp.outputs['Color'], surface.inputs['Base Color'])
        bump = add('ShaderNodeBump')
        bump.location = (-350, -50)
        bump.inputs['Strength'].default_value = .47
        bump.inputs['Distance'].default_value = .009 if transmission is None else .018
        link(noise.outputs['Fac'], bump.inputs['Height'])
        link(bump.outputs['Normal'], surface.inputs['Normal'])
    if transmission is not None:
        surface.inputs['IOR'].default_value = 1.333
        surface.inputs['Transmission Weight'].default_value = transmission
    if scatter:
        # A thin, diffusely transmitting lobe represents backlit bubbles.
        air = add('ShaderNodeBsdfTranslucent')
        air.location = (80, 505)
        air.inputs['Color'].default_value = (*color, 1)
        mix = add('ShaderNodeMixShader')
        mix.location = (394, 380)
        mix.inputs[0].default_value = scatter
        output = tree.nodes.get('Material Output')
        output.location = (680, 380)
        link(surface.outputs[0], mix.inputs[1])
        link(air.outputs[0], mix.inputs[2])
        link(mix.outputs[0], output.inputs['Surface'])
    return mat


class _Mesh:
    """Collect all parts of one finish group into one native mesh."""

    def __init__(self):
        self.verts, self.faces, self.slots, self.indices = [], [], [], []

    def sweep(self, sections, material):
        """Consecutive rings are wound in the direction of travel."""
        if material not in self.slots:
            self.slots.append(material)
        start = len(self.faces)
        prev = None
        for ring in sections:
            offset = len(self.verts)
            self.verts.extend(ring)
            ids = tuple(range(offset, len(self.verts)))
            if prev is None:
                self.faces.append(ids[::-1])
            else:
                for j in range(len(ids)):
                    self.faces.append((prev[j-1], prev[j], ids[j], ids[j-1]))
            prev = ids
        self.faces.append(prev)
        self.indices.extend([self.slots.index(material)] * (len(self.faces)-start))

    def link(self, collection, label, smooth=False, bevel=0):
        mesh = bpy.data.meshes.new(PREFIX + label)
        mesh.from_pydata(self.verts, [], self.faces)
        for mat in self.slots:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index', self.indices)
        if smooth:
            mesh.polygons.foreach_set('use_smooth', [True] * len(self.faces))
        mesh.update()
        obj = bpy.data.objects.new(mesh.name, mesh)
        collection.objects.link(obj)
        if bevel:
            edge = obj.modifiers.new('Worn arrises', 'BEVEL')
            edge.width, edge.segments = bevel, 2
            edge.harden_normals = True
            edge.angle_limit = .36
        return obj


def _outlet(collection, dressed=False):
    chalk = _finish('Sun bleached limestone', (.93,.81,.56), .61, grain=5, dark=(.61,.473,.29))
    chalk2 = _finish('Shell limestone', (.88,.70,.46), .57, grain=6, dark=(.481,.32,.196))
    foot = _finish('Waterlogged masonry', (.23,.255,.24), .34, grain=7, dark=(.055,.084,.093))
    copper = _finish('Hammered copper lining', (.96,.384,.111), .27, .86, 3.7, (.534,.149,.05))
    patina = _finish('Oxidised coping', (.12,.296,.233), .46, .22, 7, (.024,.067,.067))
    bronze = _finish('Bronze joints', (.255,.089,.034), .30, .88)
    gold = _finish('Brass wear strips', (.98,.572,.164), .215, .95)
    stone, metal = _Mesh(), _Mesh()
    centre = 4.026

    def point(x, y, z):
        # The barrel recedes on the centreline of the stream.
        return LIP[0]+x-DRIFT*(y-LIP[1])/THROW, y, z

    def block(mesh, mat, x0, x1, y0, y1, z0, z1):
        poly = [(x0,z0), (x1,z0), (x1,z1), (x0,z1)]
        mesh.sweep([[point(x,y,z) for x,z in poly] for y in (y1,y0)], mat)

    def arch(mesh, mat, lo, hi, y0, y1, a=0, b=pi, n=40):
        profile = [(lo,y0), (hi,y0), (hi,y1), (lo,y1)]
        mesh.sweep(([point(r*cos(t), y, centre+r*sin(t)) for r,y in profile]
                    for t in (a+(b-a)*i/n for i in range(n+1))), mat)

    def boss(x, y, z, radius, depth, mat):
        metal.sweep([[(LIP[0]+x-DRIFT*(y-LIP[1])/THROW+radius*cos(i*tau/10),
                       yy, z+radius*sin(i*tau/10)) for i in range(10)]
                     for yy in (y, y-depth)], mat)

    # Real semicircular void, copper interior, recessed shadow at the throat.
    # The rough rock beyond this piece can meet the back of the lining.
    arch(metal, copper, 1.178, 1.265, 21.79, 22.56)
    # Flared mouth with a narrow rolled seam. The inclined copper shows
    # through the large opening even at the low angle from the jetty.
    flare = [(.794,22.265), (.876,22.211), (1.019,22.099),
             (1.105,21.981), (1.157,21.812), (1.188,21.812),
             (1.188,22.329), (.794,22.329)]
    metal.sweep(([point(r*cos(t), y, centre+r*sin(t)) for r,y in flare]
                 for t in (i*pi/48 for i in range(49))), copper)
    arch(metal, bronze, .773, .834, 22.249, 22.297)
    arch(metal, gold,   .821, .845, 22.225, 22.247)
    arch(metal, bronze, 1.064, 1.093, 22.010, 22.032)
    arch(metal, bronze, 1.16, 1.275, 21.76, 21.83)
    arch(metal, gold,   1.148, 1.203, 21.737, 21.797)
    arch(metal, copper, 1.20, 1.302, 21.731, 21.779)
    arch(metal, gold,   1.287, 1.317, 21.719, 21.78)
    arch(metal, bronze, 1.254, 1.603, 21.963, 22.50)
    if dressed:
        from .spillway import throat
        throat(metal,point,arch,boss,centre,bronze,copper,patina,gold)
    else:
        # Dark curved backplate reads like a spring emerging below the arch.
        rear = [(1.18*cos(i*pi/40), centre+1.18*sin(i*pi/40)) for i in range(41)]
        rear.extend([(-1.18,3.8),(1.18,3.8)])
        metal.sweep([[point(x,y,z) for x,z in rear] for y in (22.425,22.304)], bronze)

    for i in range(15):
        a,b = (i+.018)*pi/15, (i+.982)*pi/15
        key = i == 7
        arch(stone, chalk2 if i%4 == 2 else chalk,
             1.277, 1.703 if key else 1.586, 21.745 if key else 21.816,
             22.05, a,b,4)
        t = (a+b)/2
        boss(1.245*cos(t),21.733,centre+1.245*sin(t),.023,.024,gold)
    arch(metal, bronze, 1.584, 1.626, 21.842, 21.983)
    arch(metal, gold, 1.582, 1.598, 21.809, 21.862)
    boss(0,21.746,5.50,.126,.055,bronze)
    boss(0,21.707,5.50,.103,.059,gold)
    boss(0,21.65,5.50,.072,.054,patina)
    boss(0,21.608,5.50,.026,.032,gold)

    # Spandrels, dressed arch feet, side walls, projecting corbels.
    for sign in (-1, 1):
        def side(mesh, mat, x0, x1, *args):
            block(mesh, mat, *sorted((sign*x0,sign*x1)), *args)

        outline = [(1.59,centre),(1.74,centre),(1.74,5.772),(0,5.772)]
        outline += [(1.59*cos(i*pi/40),centre+1.59*sin(i*pi/40)) for i in range(20,0,-1)]
        stone.sweep([[point(sign*x,y,z) for x,z in outline[::sign]]
                     for y in (22.60,21.974)], chalk2)
        side(stone, chalk,  1.15,1.74,21.738,22.60,3.53,4.0)
        side(stone, foot,   1.19,1.68,21.817,22.57,3.15,3.526)
        side(stone, foot,   1.24,1.65,22.026,22.57,2.77,3.153)
        side(stone, chalk,  1.128,1.787,21.616,22.55,3.988,4.116)
        side(metal, bronze, 1.123,1.752,21.601,22.49,3.914,3.992)
        side(metal, gold,   1.112,1.779,21.581,22.52,3.97,4.001)
        side(metal, copper, 1.108,1.202,21.529,22.55,3.68,4.05)
        side(metal, gold,   1.10,1.222,21.514,22.56,4.029,4.093)
        side(metal, patina, 1.38,1.515,21.716,21.779,3.58,3.895)
        side(metal, bronze, 1.583,1.661,21.911,22.005,4.115,5.77)
        side(metal, gold,   1.597,1.629,21.897,21.921,4.17,5.73)
        for z in (4.22,5.0,5.707):
            side(metal, copper, 1.551,1.701,21.866,21.985,z-.048,z+.048)
            boss(1.626*sign,21.867,z,.029,.028,gold)
        boss(1.448*sign,21.721,3.74,.083,.05,gold)
        boss(1.448*sign,21.68,3.74,.046,.054,bronze)
    block(stone, foot, -1.32,1.32,21.701,22.61,3.35,3.687)
    block(metal, bronze,-1.23,1.23,21.59,22.56,3.635,3.75)
    block(metal, copper,-1.20,1.20,21.56,22.56,3.707,3.808)
    block(metal, bronze,-1.78,1.78,21.815,22.55,5.75,5.822)
    block(stone, chalk, -1.82,1.82,21.784,22.63,5.807,5.942)
    block(metal, patina,-1.85,1.85,21.747,22.67,5.94,6.021)
    block(metal, gold,  -1.85,1.85,21.729,21.783,5.947,5.975)
    stone.link(collection, 'Stone arch and abutments', bevel=.018)
    metal.link(collection, 'Copper barrel and brass flanges', bevel=.006)


def _path(t):
    """Time is normalised by the flight time. The upstream reach is level."""
    return (LIP[0]+DRIFT*t, LIP[1]-THROW*t, LIP[2]-HEIGHT*max(t,0)**2)


def _water(collection, field, dressed=False, water=None):
    rng = Random(621903)
    uniform = rng.uniform
    blue = _finish('Spring water', (.492,.823,.968), .119, grain=13,
                   transmission=.716 if field else 1, scatter=.137 if field else 0)
    if field:
        jade = _finish('Air in the stream', (.508,.839,.964), .176, grain=15,
                       transmission=.39, scatter=.175)
        pale = _finish('Churned water', (.675,.925,.99), .228, grain=17,
                       transmission=.18, scatter=.265)
        white = _finish('Burst of foam', (.97,.992,.99), .344,
                        transmission=.028, scatter=.23)
    river, froth, spray = _Mesh(), _Mesh(), _Mesh()
    drops = 0

    def drop(position, direction, radius, length, mat):
        """One low-poly velocity-aligned bead, with smoothed corner normals."""
        nonlocal drops
        axis = Vector(direction).normalized()
        a = axis.orthogonal().normalized() * radius
        b = axis.cross(a)
        p, v = Vector(position), length*axis
        rim = (a,b,-a,-b)
        spray.sweep([[p + j*v + k*radius_vector for radius_vector in rim]
                     for j,k in ((-1,.32),(.03,1),(.98,.31))], mat)
        drops += 1

    def channel(t, u, h):
        # The sheet narrows in the plane normal to its fall. The phase
        # rides with a filament, so folds follow the trajectory at the lip.
        d = max(t, 0)
        x,y,z = _path(t)
        x += origin*(1+.098*d) + half*u*(1-.06*d*d)
        x += d*(splay+.018*sin(9*d+phase+u)+.007*sin(27*d+phase)+.008*sin(41*d+.93*phase))
        y += d*stagger
        speed = hypot(THROW, 2*HEIGHT*d)
        scale = THROW/speed
        ripple = (.017*sin(u*3.82-6*t+phase) + .008*sin(u*7.135+phase+11*t) +
                  .013*sin(23*t+phase-u*.7) + .007*sin(51*t+1.6*u+phase))
        depth = .104*scale*(1+.17*sin(24*t+phase+u))*(h-1)
        depth += (.42+1.12*d)*ripple
        return (x, y-depth*2*HEIGHT*d/speed, z+depth*scale)

    # Offset velocities allow adjacent tongues to open into narrow cracks
    # after leaving the common ledge. Their widths sum to the sill opening.
    spans = (.185, .381, .256, .443, .153, .361, .269, .202)
    finishes = (jade,blue,jade,blue,pale,jade,blue,jade) if field else (blue,)*len(spans)
    flow = Random(22175)
    rupture = Random(8783).uniform
    left = -WIDTH/2
    for lane, span in enumerate(spans):
        origin = left + span/2
        left += span
        half = span/2 + .004
        phase = flow.uniform(0,tau)
        stagger = flow.uniform(-.096,.158)
        splay = flow.uniform(-.029,.029)
        if dressed:
            # At the two edges a change of heading disturbs the straight
            # outline. The inlet width, average throw and flight time remain.
            def rake(offset):
                return offset[lane]-sum(a*b for a,b in zip(spans,offset))/WIDTH
            stagger += rake((.296,.122,.041,-.246,-.136,-.309,.053,.245))
            splay += rake((-.203,-.12,-.07,-.025,.018,.052,.09,.18))
        count = 24 if span>.30 else 16
        profile = [(v, (1 if sin(t)>=0 else -1)*max(0,1-v**4)**.5)
                   for t in (tau*i/count for i in range(count)) for v in (cos(t),)]
        river.sweep(([channel(t,u,h) for u,h in profile]
                     for t in (-.295+i*.0177 for i in range(75))), finishes[lane])
        if not field:
            continue
        # Torn streaks of trapped air sit above those same moving ridges.
        for j in range(3+int(span*4)):
            u = uniform(-.87,.87)
            t0 = uniform(-.175,.21) if j==0 else uniform(.009,.948)
            t1 = min(1.019, t0+(uniform(.53,1.14) if j==0 else uniform(.12,.48)))
            size = uniform(.011,.026) if j else uniform(.024,.043)
            separation = uniform(.012,.11)
            seed = uniform(0,tau)
            steps = max(7,int((t1-t0)*77))
            sections = []
            for step in range(steps+1):
                q = step/steps
                t = t0+q*(t1-t0)
                c = u+.177*sin(9*t+seed)+.086*sin(31*t+phase)
                x,y,z = channel(t, c, max(0,1-c**4)**.5)
                d = max(0,t)
                size_now = size*(.09+.91*sin(pi*q)**.46)
                size_now *= 1+.318*sin(39*t+seed)+.198*sin(93*t+phase)
                speed = hypot(THROW, 2*HEIGHT*d)
                arc = []
                for i in range(6):
                    a = tau*i/6
                    w = separation*d*d+size_now*(.42+.69*sin(a))
                    arc.append((x+size_now*cos(a), y-w*2*HEIGHT*d/speed, z+w*THROW/speed))
                sections.append(arc)
            froth.sweep(sections, white if j in (0,2) else pale)
        for i in range(28):
            t = uniform(.23,1.012)
            u = uniform(-1,1)
            if lane==0:
                u -= uniform(0,1.1)*t
            if lane==len(spans)-1:
                u += uniform(0,1.15)*t
            x,y,z = channel(t,u,1)
            spread = t*uniform(.02,.31)
            r = uniform(.007,.027)
            drop((x,y-spread,z+.135*spread/t), (DRIFT, -THROW, -2*HEIGHT*t),
                 r, r*uniform(1.26,3.3), white if i%4 else jade)
        # A crest sheds a small string of bubbles with a common heading.
        # The time offset here is in seconds, measured from detachment.
        for side in (-1, 1):
            t = rupture(.29,.83)
            x,y,z = channel(t,side*rupture(.72,1.04),1)
            vx = DRIFT/FLIGHT + side*rupture(.52,1.86)
            vy = -THROW/FLIGHT - rupture(.45,1.33)
            vz = -G*t*FLIGHT + rupture(.06,.81)
            for step in range(7):
                dt = (step+rupture(.21,.89))*.014
                p = (x+vx*dt+rupture(-.015,.015), y+vy*dt-.014, z+vz*dt-G*dt*dt/2)
                r = rupture(.021,.039)*(1-step*.094)
                drop(p, (vx,vy,vz-G*dt),r,r*rupture(1.1,2.1), white if step%5 else pale)

    river.link(collection,'Falling tongues',smooth=True)
    if not field:
        return {'tongues':len(spans),'drops':0}

    def swell(x,y,r,s,h,phase,material):
        """Lobed water displaced around the impact line, extending below mean sea level."""
        rings = []
        for dz, scale in ((-.10,.76),(.14,1),(.66,.65),(.88,.16)):
            ring = []
            for i in range(12):
                a = tau*i/12
                u = scale*(1+.162*sin(3*a+phase+dz)+.13*sin(5*a+phase))
                ring.append((x+r*u*cos(a), y+s*u*sin(a),
                             -.055 if dz<0 else dz*h*(1+.24*cos(4*a+phase))))
            rings.append(ring)
        froth.sweep(rings,material)

    px,py,pz = IMPACT
    # The roller breaks up to the left towards the separate receiving plume.
    for i in range(21):
        u = uniform(-1.28,1.28)
        swell(px+u, py+uniform(-.239,.156), uniform(.25,.55), uniform(.19,.412),
              uniform(.154,.402), uniform(0,tau), pale if i%3==0 else white)
    for i in range(74):
        spread = rng.random()
        left = i<35
        u = -1.13-1.446*spread if left else uniform(-1.39,1.32)
        swell(px+u, py-uniform(.16,.76)+(.35*spread if left else 0),
              uniform(.068,.236), uniform(.036,.105),
              uniform(.042,.146)*(1-.32*spread), uniform(0,tau),
              pale if i%4==0 else white)

    # Rebound fans. Particles from one fan share a launch point and a cone
    # of velocities. Thin irregular jets taper off before the apex.
    for fan in range(32):
        u = uniform(-1.15,1.15)
        x0,y0 = px+u, py+uniform(-.23,.12)
        vx = .946*u + uniform(-1.15,.85)
        vy = uniform(-1.8,.78)
        vz = uniform(1.93,4.17)
        if fan%6==0:
            vx -= 1.24
            vz += .72
        radius = uniform(.024,.103)
        sections = []
        for i in range(9):
            q = i/8
            f = q*.41*vz/G
            x,y,z = x0+vx*f,y0+vy*f,.048+vz*f-G*f*f/2
            r = radius*(1.18-.87*q)*uniform(.83,1.38)
            sections.append([(x+r*cos(a),y+r*sin(a),z) for a in (j*tau/6 for j in range(6))])
        froth.sweep(sections, white if fan%3 else pale)
        for j in range(15):
            a,b,c = vx+uniform(-.56,.56), vy+uniform(-.65,.65), vz*uniform(.68,1.22)
            t = uniform(.118,1.98)*c/G
            dx,dy = a*t,b*t
            if u+dx>1.82:
                continue
            r = uniform(.009,.033)*(1.28-.63*t)
            drop((x0+dx,y0+dy,c*t-G*t*t/2), (a,b,c-G*t),
                 r, r*uniform(1.06,2.16), white if j%5 else pale)
    froth.link(collection, 'Aeration, roller and rebound', smooth=True)
    spray.link(collection, 'Falling and rebounding droplets', smooth=True)
    extra = {}
    if dressed:
        from .spillway import aeration
        extra = aeration(collection,white,pale,water)
    return {'tongues':len(spans),'drops':drops,**extra}


def build(scene, state='field', *, spillway=False, water=None):
    """Add the spring in situ. The control isolates the clear, unaerated fall."""
    if state not in ('field','control'):
        raise ValueError(f'Unsupported cascade state {state!r}')
    group = bpy.data.collections.new(PREFIX+'Spillway')
    scene.collection.children.link(group)
    _outlet(group, spillway)
    stats = _water(group, state=='field',spillway,water)
    if spillway:
        stats['vanes'] = 13
    return {'id':'cascade', 'state':state, 'mood':scene.get('tideMood','dawn'),
            'lip_m':list(LIP), 'impact_m':list(IMPACT), 'width_m':WIDTH,
            'flight_s':round(FLIGHT,5), 'exit_m_s':[round(DRIFT/FLIGHT,4),round(-THROW/FLIGHT,4),0],
            'collection':group.name, 'objects':len(group.objects),
            'faces':sum(len(obj.data.polygons) for obj in group.objects),
            'method':'Posed ballistic tongues', 'aeration':state=='field',
            'lights':0, **stats}
