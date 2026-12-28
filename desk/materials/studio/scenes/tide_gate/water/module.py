"""T3 • Tide Gate. All lengths in metres, all volume coefficients per metre."""
import math
import random

import bpy

PREFIX = "Water · "
IOR = 1.333
# Stylised harbour values, distinct from the measured water in optics.py.
INLET_A = (.54, .12, .079)
INLET_B = (.032, .105, .125)
G = .52
STAIRS = ((3.23, .14), (4.27, .35), (5.25, .61), (6.10, .93))
SKEW = .34
MOUTH = (-3.9, 19.0, 0.0)
IMPACT = (-1.17, 19.0, 0.0)
# Amplitude, wavelength, direction from +Y, initial phase.
SWELL = ((.016, 3.27, -.29, .3), (.010, 1.62, .08, 3.1),
         (.007, 1.11, .46, .7), (.004, .82, -.61, 2.6), (.003, .63, -.11, 4.1))


def _mat(name):
    m = bpy.data.materials.new(PREFIX + name)
    m.use_nodes = True
    tree = m.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    out.location = (720, 0)
    return m, tree.nodes.new, tree.links.new, out


def _stone(name, rgb, rough=.64, chalk=False):
    m, new, link, out = _mat(name)
    p = new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.location = (350, 50)
    if chalk:
        geo = new("ShaderNodeNewGeometry")
        geo.location = (-690, 130)
        grain = new("ShaderNodeTexNoise")
        grain.location = (-455, 135)
        grain.inputs["Scale"].default_value = 5.2
        grain.inputs["Detail"].default_value = 5
        grain.inputs["Roughness"].default_value = .7
        link(geo.outputs['Position'], grain.inputs["Vector"])
        ramp = new("ShaderNodeValToRGB")
        ramp.location = (-150, 135)
        lo, hi = ramp.color_ramp.elements
        lo.position, lo.color = .31, (.18,.24,.17,1)
        hi.position, hi.color = .535, (*rgb,1)
        link(grain.outputs[0],ramp.inputs[0])
        link(ramp.outputs[0],p.inputs["Base Color"])
        relief = new("ShaderNodeBump")
        relief.location = (-130, -180)
        relief.inputs["Distance"].default_value = .003
        link(grain.outputs[0],relief.inputs["Height"])
        link(relief.outputs[0],p.inputs["Normal"])
    link(p.outputs[0], out.inputs["Surface"])
    return m


def _volume(new, link, out, absorption, scatter, g):
    node = new("ShaderNodeVolumeCoefficients")
    node.location = (340, -460)
    node.inputs["Absorption Coefficients"].default_value = absorption
    node.inputs["Scatter Coefficients"].default_value = scatter
    node.inputs["Anisotropy"].default_value = g
    link(node.outputs[0], out.inputs["Volume"])
    return node


def _water(seconds, moving, absorption, scatter, g, shadows):
    m, new, link, out = _mat("Inlet")
    glass = new("ShaderNodeBsdfGlass")
    glass.inputs["Color"].default_value = (1, 1, 1, 1)
    glass.inputs["IOR"].default_value = IOR
    glass.inputs["Roughness"].default_value = .032 if moving else 0
    glass.location = (0, 370)
    if moving:
        pos = new("ShaderNodeNewGeometry")
        pos.location = (-1110, 320)
        stretch = new("ShaderNodeVectorMath")
        stretch.operation = 'MULTIPLY'
        stretch.location = (-910, 340)
        stretch.inputs[1].default_value = (4.7, 9.2, 1)
        link(pos.outputs['Position'], stretch.inputs[0])
        drift = new("ShaderNodeVectorMath")
        drift.operation = 'ADD'
        drift.location = (-690, 340)
        drift.inputs[1].default_value = (.31*seconds, 1.44*seconds, 0)
        link(stretch.outputs[0], drift.inputs[0])
        noise = new("ShaderNodeTexNoise")
        noise.location = (-480, 340)
        noise.inputs["Scale"].default_value = 1
        noise.inputs["Detail"].default_value = 2.2
        noise.inputs["Roughness"].default_value = .46
        noise.inputs["Distortion"].default_value = .22
        link(drift.outputs[0], noise.inputs["Vector"])
        bump = new("ShaderNodeBump")
        bump.location = (-245, 340)
        bump.inputs["Distance"].default_value = .024
        bump.inputs["Strength"].default_value = .74
        link(noise.outputs["Fac"], bump.inputs["Height"])
        link(bump.outputs[0], glass.inputs["Normal"])
    surface = glass.outputs[0]
    if shadows:
        # Keep incident shadows on the bed in a scene with ordinary lights.
        # Straight shadow paths approximate a refracted sun and sky, no focusing.
        path = new("ShaderNodeLightPath")
        path.location = (-215, -110)
        trans = new("ShaderNodeBsdfTransparent")
        trans.location = (45, -35)
        trans.inputs["Color"].default_value = (.81, .81, .81, 1)
        mix = new("ShaderNodeMixShader")
        mix.location = (365, 215)
        link(path.outputs["Is Shadow Ray"], mix.inputs[0])
        link(surface, mix.inputs[1])
        link(trans.outputs[0], mix.inputs[2])
        surface = mix.outputs[0]
    link(surface, out.inputs["Surface"])
    if any(absorption) or any(scatter):
        _volume(new, link, out, absorption, scatter, g)
    return m


def _object(col, name, verts, faces, materials, slots=None, bevel=0):
    mesh = bpy.data.meshes.new(PREFIX + name)
    mesh.from_pydata(verts, [], faces)
    for m in materials:
        mesh.materials.append(m)
    if slots:
        mesh.polygons.foreach_set('material_index', slots)
    mesh.update()
    obj = bpy.data.objects.new(mesh.name, mesh)
    col.objects.link(obj)
    if bevel:
        b = obj.modifiers.new(PREFIX+"Worn arris", 'BEVEL')
        b.width, b.segments = bevel, 2
        b.harden_normals = True
    return obj


def _axis(lo, hi, focus, pitch):
    # Constant pitch across the close patch, geometric falloff offshore.
    values = []
    for sign, limit in ((-1, -lo), (1, hi)):
        dist = 0
        while dist < limit:
            dist = min(limit, dist + max(pitch, (dist-focus)*.072))
            values.append(sign*dist)
    return sorted(values + [0.])


def _sea(col, mat, seconds, moving, spring):
    xs = _axis(-220, 220, 6, .124)
    ys = _axis(-4, 280, 21, .095)
    if not moving:
        xs, ys = [xs[0], xs[-1]], [ys[0], ys[-1]]
    nx, ny = len(xs), len(ys)
    waves = []
    for amp, length, angle, phase in SWELL:
        k = math.tau / length
        waves.append((amp, k*math.sin(angle), k*math.cos(angle),
                      phase + seconds*math.sqrt(9.81*k)))
    verts = []
    for y in ys:
        for x in xs:
            z = 0.
            if moving:
                # Suppress unresolved mesh waves beyond the fine grid.
                pitch = max(.095, (y-21)*.072, (abs(x)-6)*.072)
                for amp, kx, ky, phase in waves:
                    fade = max(0., min(1., 2.0 - pitch*ky))
                    z += amp*fade*math.sin(kx*x + ky*y + phase)
                if spring and 13 < y < 25 and -7 < x < 4:
                    r = math.hypot(x-IMPACT[0], y-IMPACT[1])
                    z += .016*max(0., 1-r/5)**2*math.cos(5.2*r - 4.4*seconds)
            verts.append((x, y, z))
    faces = [(i, i+1, i+nx+1, i+nx)
             for j in range(ny-1) for i in range(j*nx, j*nx+nx-1)]
    top = len(faces)
    # Shared perimeter vertices, sharp sides, no internal water/air seams.
    rim = (list(range(nx-1)) + [j*nx+nx-1 for j in range(ny-1)]
           + list(range(nx*ny-1, nx*(ny-1), -1)) + [j*nx for j in range(ny-1, 0, -1)])
    offset = len(verts)
    verts.extend((verts[i][0], verts[i][1], -13.) for i in rim)
    for j, i in enumerate(rim):
        k = (j+1) % len(rim)
        faces.append((i, j+offset, k+offset, rim[k]))
    faces.append(tuple(reversed(range(offset, len(verts)))))
    sea = _object(col, "Open tide", verts, faces, [mat])
    sea.data.polygons.foreach_set('use_smooth', [True]*top + [False]*(len(faces)-top))
    return sea


class _Masonry:
    def __init__(self):
        self.verts, self.faces, self.slots = [], [], []

    def block(self, x0, x1, y0, y1, z0, z1, slot=0):
        n = len(self.verts)
        for z in (z0, z1):
            for x, q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                self.verts.append((x, max(2.45, q+SKEW*(x-.9)), z))
        for side in ((3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)):
            self.faces.append(tuple(n+i for i in side))
            self.slots.append(slot)

    def finish(self, col, name, materials, bevel):
        return _object(col, name, self.verts, self.faces, materials, self.slots, bevel)


def _strand(col):
    """A few leeward pockets of shingle and olive ribbons. Keep the rod seat clear."""
    rng = random.Random(938)
    pebbles = [_stone("Shingle "+str(i), color) for i, color in enumerate(
        ((.09,.12,.099), (.48,.355,.195), (.62,.56,.36), (.058,.131,.147)))]
    blades = [_stone("Kelp "+str(i), color) for i, color in enumerate(
        ((.21,.28,.036), (.081,.177,.024), (.35,.4,.055)))]
    rocks, grass = _Masonry(), _Masonry()
    # x, q and tread number in sheltered pockets beside a riser.
    for x, q, j in ((1.24,2.77,0), (2.59,2.49,0), (3.3,2.62,0),
                    (1.51,3.54,1), (3.53,3.44,1), (2.75,4.52,2), (3.96,5.51,3)):
        base = -STAIRS[j][1]
        for i in range(10):
            xc = x+rng.uniform(-.24,.24)
            yc = q+rng.uniform(-.09,.13) + SKEW*(xc-.9)
            r = rng.uniform(.023,.078)
            if math.hypot(xc-2.12,yc-3.98)<.29:
                continue
            start = len(rocks.verts)
            tint = rng.randrange(4)
            rocks.verts.append((xc,yc,base+.58*r))
            for ring in range(1,5):
                a = ring*math.pi/6
                for k in range(9):
                    t = math.tau*k/9
                    d = r*math.sin(a)*rng.uniform(.84,1.08)
                    rocks.verts.append((xc+d*math.cos(t),yc+.71*d*math.sin(t),
                                        base+.58*r*math.cos(a)))
            for k in range(9):
                u, v = start+1+k, start+1+(k+1)%9
                rocks.faces.append((start,u,v))
                for _ in range(3):
                    rocks.faces.append((u,u+9,v+9,v))
                    u,v = u+9,v+9
                rocks.slots.extend([tint]*4)
        for i in range(7):
            xc = x + rng.uniform(-.052,.052)
            yc = q + SKEW*(xc-.9)
            length = rng.uniform(.19,.46)
            height = rng.uniform(.034,.074) * (1 if not j else 2.45)
            phase = rng.random()*math.tau
            tint = rng.randrange(3)
            for k in range(10):
                t = k/9
                offset = .019*math.sin(9*t+phase)
                z = base-.007 + height*math.sin(t*2.7) + offset*.29
                spread = .019*(1-.89*t)
                for side in (-1,1):
                    grass.verts.append((xc+length*t, yc+length*.37*t+offset+side*spread,
                                        z+side*spread*math.sin(6*t+phase)))
                if k:
                    u = len(grass.verts)
                    grass.faces.append((u-4,u-2,u-1,u-3))
                    grass.slots.append(tint)
    for batch,name,mats in ((rocks,"Shingle",pebbles),(grass,"Kelp",blades)):
        obj = batch.finish(col,name,mats,0)
        obj.data.polygons.foreach_set('use_smooth', [True]*len(batch.faces))


def _bed(col):
    # A scalloped rock apron below the masonry rolls into the shipping channel.
    # The sand on its near side catches the strongly refracted bottommost rays.
    rng = random.Random(1837)
    nx, ny = 83, 87
    xs = [-220] + [-1.6+i*.12 for i in range(nx-2)] + [220]
    ys = [-4] + [-.4+j*.12 for j in range(ny-2)] + [280]
    vertices, faces, slots = [], [], []
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):
            u, v = x+rng.uniform(-.041,.041), y+rng.uniform(-.041,.041)
            if i in (0,nx-1) or j in (0,ny-1):
                u,v = x,y
            d = max(0.,v-2.5)
            h = (.50 + .155*d + .041*d*d + .037*math.cos(9*u+3*v)
                 + .053*math.sin(11*v-8*u) + rng.uniform(-.044,.044))
            wall = max(.87-u+.16*math.cos(4*v),u-5.22+.24*math.sin(v*2),
                       v-6.57+.42*math.cos(u*2.35),1.31-v,0.)
            depth = min(11.6, h+4.4*wall**2)
            vertices.append((u,v,-depth))
            if i and j:
                n = len(vertices)-1
                faces.append((n-nx-1,n-nx,n,n-1))
                slots.append(0 if depth>3.5 else (1 if depth>1.3 else 2))
    mats = [_stone("Indigo shale", (.024,.067,.135)),
            _stone("Marl", (.105,.24,.18), chalk=True),
            _stone("Shell sand", (.55,.52,.33), chalk=True)]
    _object(col, "Sounding 11.6 m", vertices, faces, mats, slots)


def _shelf(col):
    rng = random.Random(4601)
    rock = [_stone("Calcite "+str(i), rgb, chalk=True) for i, rgb in enumerate(
        ((.82,.76,.59), (.76,.69,.52), (.92,.845,.671), (.70,.69,.56)))]
    tiles = [_stone("Tessera "+str(i), rgb, .29) for i, rgb in enumerate(
        ((.012,.063,.32), (.018,.14,.42), (.022,.27,.39), (.74,.63,.36)))]
    riser, mosaic, backing, inlay = (_Masonry() for _ in range(4))
    last = 1.
    for j, (q, depth) in enumerate(STAIRS):
        backing.block(.91, 4.99, last, q, -11.9, -depth-.038)
        x = .9
        while x < 4.99:
            end = min(5., x+rng.uniform(.49,.91))
            if end > 4.68:
                end = 5.
            riser.block(x, end-.009, last+.008, q-.006, -depth-.17,
                        -depth, rng.randrange(len(rock)))
            x = end
        for i in range(32):
            x = .9 + 4.1*i/32
            mosaic.block(x+.003, x+.125, q-.215, q-.032, -depth-.012,
                         -depth+.008, rng.randrange(3))
            # A four-point tide star on every fourth tessera, linked by a fine rule.
            xc, yc = x+.064, q-.123
            if i%4==1:
                n = len(inlay.verts)
                inlay.verts.append((xc,yc+SKEW*(xc-.9),-depth+.011))
                for k in range(8):
                    a = k*math.pi/4
                    r = .054 if k%2==0 else .024
                    u = xc+r*math.cos(a)
                    inlay.verts.append((u,yc+1.5*r*math.sin(a)+SKEW*(u-.9),-depth+.011))
                    inlay.faces.append((n,n+1+k,n+1+(k+1)%8))
                    inlay.slots.append(0)
            else:
                inlay.block(x+.004,x+.124,yc-.009,yc+.009,-depth+.006,-depth+.010)
        last = q
    backing.finish(col, "Stair core", [_stone("Basalt", (.065,.105,.102))], .009)
    riser.finish(col, "Limestone", rock, .014)
    mosaic.finish(col, "Cobalt rim", tiles, .004)
    inlay.finish(col, "Star rule", [tiles[3]], 0)
    _strand(col)
    _bed(col)


def _spring(col):
    # Additional scattering only, all lobes below even the lowest trough.
    m, new, link, out = _mat("Entrained air")
    _volume(new, link, out, (0,0,0), (2.25, 2.53, 2.45), .32)
    for j, (dx, dy, rx, ry, depth) in enumerate((
            (IMPACT[0]-MOUTH[0],0.,.77,1.23,.54), (1.52,-.2,1.22,1.35,.38),
            (0.,0.,1.43,1.05,.26), (-1.5,-.69,1.31,1.24,.15),
            (-2.45,-1.47,1.44,.63,.084), (-.95,-1.81,.94,.71,.13))):
        verts, faces = [], []
        count, rings = 42, 10
        x, y = MOUTH[0]+dx, MOUTH[1]+dy
        verts.extend([(x,y,-.066), (x,y,-.066-2*depth)])
        for k in range(1,rings):
            a = math.pi*k/rings
            for i in range(count):
                t = math.tau*i/count
                r = math.sin(a)*(1+.12*math.sin(5*t+j)+.08*math.cos(9*t-3*a))
                verts.append((x+rx*r*math.cos(t), y+ry*r*math.sin(t),
                              -.066-depth*(1-math.cos(a))))
        for i in range(count):
            u,v = 2+i, 2+(i+1)%count
            faces.append((0,u,v))
            for k in range(rings-2):
                faces.append((u,u+count,v+count,v))
                u,v = u+count,v+count
            faces.append((1,v,u))
        _object(col, "Spring "+str(j), verts, faces, [m])


def _assemble(scene, state, *, moving, absorption, scatter, g=G, spring=False, shadows=True,
              seconds=0):
    col = bpy.data.collections.new(PREFIX+"Tidal shelf")
    scene.collection.children.link(col)
    mat = _water(seconds, moving, absorption, scatter, g, shadows)
    sea = _sea(col, mat, seconds, moving, spring)
    _shelf(col)
    if spring:
        _spring(col)
    return dict(state=state, mood=scene.get("tideMood", "dawn"), lights=0, ior=IOR,
                absorption_m_inv=absorption, scattering_m_inv=scatter, g=g, seconds=seconds,
                surface=sea.name, moving=moving, spring=spring, meanLevel_m=0,
                plumeVia_m=MOUTH if spring else None, springImpact_m=IMPACT if spring else None,
                maxWave_m=.056 if moving else 0, bedDepth_m=11.6,
                treads_m=[d for _, d in STAIRS], rodSeatZ_m=-.35,
                shadowApproximation=shadows)


def build(scene, state="field"):
    """Build once per scene. tideWaterTime (s) selects a wave snapshot."""
    if state == "control":
        return _assemble(scene, state, moving=False, absorption=(0,0,0), scatter=(0,0,0), g=0)
    if state != "field":
        raise ValueError("state must be 'control' or 'field'")
    return _assemble(scene, state, moving=True, absorption=INLET_A, scatter=INLET_B,
                     spring=True, seconds=float(scene.get("tideWaterTime", 0.)))
