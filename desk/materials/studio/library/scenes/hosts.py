"""Three physical sockets for a single rear-mounted instrument, in millimetres."""
from math import atan, cos, pi, sin
from random import Random

import bpy
from mathutils import Matrix

import studio as s
from library.components.machining import FONT, Part, link


def floor(z, mat):
    plane = s.mesh('Charcoal slate', [(-520,-520,z),(520,-520,z),(520,520,z),(-520,520,z)],
                   [(0,1,2,3)], mat)
    # A studio cyclorama. The rear strip light can pass through the sweep.
    plane.visible_shadow = False
    return plane


def control(m):
    # A full-bleed control surface at the same physical datum as the leather.
    floor(0, m['ground'])


def ease(x, start, end):
    u = min(1, max(0, (x-start)/(end-start)))
    return u*u*(3-2*u)


def bend(x):
    """The centre of the saddle is machined flat. The belt lies on the bench at both ends."""
    return -23.8*ease(abs(x), 36, 82)


def slope(x):
    return -atan((bend(x+.01)-bend(x-.01))/.02)


def edge(x):
    return 26.8 - 3.15*ease(abs(x), 8, 39) - 4.7*ease(abs(x), 45, 54)


def pad(x):
    return 22.35 - 4.15*ease(abs(x), 11, 34) - 3.85*ease(abs(x), 35, 40)


def ribbon(name, m, start, end, y, radius, depth, thickness, holes=(), bevel=.26):
    """Closed curved hide. Two rails join between punched-through holes.

    Each opening is sampled on its true circle (more stations close to the tips).
    Sharing centre vertices gives a single watertight solid, including the lining.
    """
    stations = []
    left = start
    def run(a, b):
        n = max(1, round((b-a)*1.3))
        stations.extend((a+(b-a)*i/n, 0) for i in range(n))
    for x, r in holes:
        run(left, x-r)
        stations.extend((x-r*cos(i*pi/20), r*sin(i*pi/20)) for i in range(20))
        left = x+r
    run(left, end)
    stations.append((end, 0))
    verts, faces, slots = [], [], []
    def face(ids, slot):
        faces.append(ids)
        slots.append(slot)
    # Per station use four points across the width, front and back.
    prev = None
    for x, hole in stations:
        w = radius(x) if callable(radius) else radius
        z = bend(x)+depth
        row = []
        for delta in (0, -thickness):
            indices = []
            for side in (-w, -hole, hole, w):
                if not hole and len(indices) == 2:
                    indices.append(indices[-1])
                    continue
                indices.append(len(verts))
                verts.append((x, y+side, z+delta))
            row += indices
        if prev is None:
            for a in (0, 2):
                face((row[a], row[a+1], row[a+5], row[a+4]), 1)
        else:
            for a in (0, 2):
                face((prev[a], row[a], row[a+1], prev[a+1]), 0)
                face((prev[a+5], row[a+5], row[a+4], prev[a+4]), 1)
            for a in (0, 3, 1, 2):
                if a in (1, 2) and row[1] == row[2] and prev[1] == prev[2]:
                    continue
                f = (prev[a], prev[a+4], row[a+4], row[a])
                face(f if a in (0, 2) else f[::-1], 1)
        prev = row
    for a in (0, 2):
        face((row[a+4], row[a+5], row[a+1], row[a]), 1)
    obj = s.mesh(name, verts, faces, m['leather'], True)
    obj.data.materials.append(m['leatherEdge'])
    obj.data.polygons.foreach_set('material_index', slots)
    # No overlap clamping by the tiny stations on the lips of the punched holes.
    s.soften(obj, bevel, 3)
    mod = obj.modifiers[-1]
    mod.use_clamp_overlap = False
    mod.limit_method = 'ANGLE'
    mod.angle_limit = .77
    obj.modifiers.new('Smooth hide', 'WEIGHTED_NORMAL').keep_sharp = True
    return obj


def seam(name, m, start, end, y, z, rng, step=2.65):
    """Diagonal saddle stitch. Each waxed thread dips into the punched bed at both ends."""
    n = round((end-start)/step)
    step = (end-start)/n
    data = bpy.data.curves.new(name, 'CURVE')
    data.dimensions = '3D'
    data.bevel_depth = .145
    data.bevel_resolution = 2
    data.use_fill_caps = True
    data.materials.append(m['thread'])
    for i in range(n):
        sp = data.splines.new('POLY')
        sp.points.add(6)
        mid = start + (i+.5)*step + rng.uniform(-.03,.03)
        bias = rng.uniform(-.05,.05)
        for p, k in zip(sp.points, (-1,-.93,-.7,0,.7,.93,1)):
            x = mid + k*step*.47
            p.co = (x, y(x) + .105*k + bias, bend(x)+z+.096-.375*k**6, 1.)
            p.radius = 1-.3*k**6
    link(name, data=data)


def stud(name, x, y, z, r, angle, m):
    """Hollow turned washer, shadow well and a recessed, split steel head."""
    p = Part(None, {'id': name, 'slots': ['hardware','steel','shadow']},
             (x,y,bend(x)+z), m)
    p.obj.rotation_euler.y = slope(x)
    p.lathe(0,0, [(0,-.4),(r*.94,-.4),(r,.02),(r,.24),(r*.94,.39),
                  (r*.84,.44),(r*.80,.39),(r*.77,.28),(0,.28)], 'hardware')
    p.disk(0,0,r*.72,.25,.49,'shadow',.045)
    for a in (angle, angle+pi):
        path = [(r*.66*cos(a+t),r*.66*sin(a+t)) for t in
                (.115+(pi-.23)*i/22 for i in range(23))]
        p.prism(path, .4, .94, 'steel', .12)
    p.finish()


def buckle(m, y):
    """Forged frame around the return, with a bright pivot and tapered steel tongue."""
    x0, x1, w = -72.0, -58.7, 7.65
    z = -.74
    path = []
    for x,y0,start in ((x1-2,w-2,0),(x0+2,w-2,pi/2),(x0+2,2-w,pi),(x1-2,2-w,3*pi/2)):
        for i in range(10):
            ang = start + pi*i/18
            k = x+2*cos(ang)
            path.append((k,y+y0+2*sin(ang),bend(k)+z))
    s.tube('Forged buckle', path, 1.05, m['hardware'], True)
    for side in (-1,1):
        for x in (x0, x1):
            o = s.ball('Roller collar',(x,y+side*5.68,bend(x)+z),
                       (1.24,.47,1.24),m['steel'])
            o.rotation_euler.y = slope(x)
    s.tube('Pivot barrel', [(x1,y+q,bend(x1)+z,r) for q,r in
                            [(-5.4,.85),(-5,1.0),(5,1.0),(5.4,.85)]],1.29,m['hardware'])
    s.tube('Buckle pin', [(x,y,bend(x)+z+h,r) for x,h,r in
                          [(x1,.1,1.3),(-60,1.13,1.28),(-62,1.41,1.05),
                           (-68,1.39,.94),(-72,1.32,.82),(-73,.93,.68),(-73.7,.45,.23)]],
           .59, m['steel'])


def cuff(m):
    floor(-29, m['ground'])
    rng = Random(23)
    # Three distinct hides. Raised centre pad contacts the back of the gauge at z=0.
    ribbon('Wrist lining',m,-54,54,0,edge,-3.3,3.8,bevel=.68)
    ribbon('Instrument saddle',m,-40,40,0,pad,0,3.32,bevel=.47)
    for side in (-1,1):
        seam('Perimeter seam',m,-52.5,52.5,lambda x: side*(edge(x)-1.68),-3.3,rng)
        seam('Inset seam',m,-37.4,37.4,lambda x: side*(pad(x)-1.37),0,rng,2.1)
        for width, h, gauge in ((.8,-3.31,.105),(2.5,-3.35,.105)):
            s.tube('Edge crease',[(x*.5,side*(edge(x*.5)-width),bend(x*.5)+h)
                                  for x in range(-105,106)],gauge,m['leatherEdge'])
        y = side*10.4
        ribbon('Punch strap',m,39.85,116,y,6.45,-1.59,3.61,
               [(x,1.48) for x in range(57,114,10)],.22)
        ribbon('Buckle strap',m,-90,-39.85,y,6.45,-1.59,3.61,bevel=.29)
        for offset in (-5.35,5.35):
            for a,b in ((-89,-40.4),(40.4,115)):
                seam('Rein stitching',m,a,b,lambda x: y+offset,-1.59,rng,2.17)
        buckle(m, y)
        for direction in (-1,1):
            x = direction*44.6
            stud('Anchor',x,y,-1.59,3.35,rng.uniform(0,pi),m)
            stud('Corner',direction*35.9,side*13.8,0,1.66,rng.uniform(0,pi),m)
            # A rolled strap keeper. The rectangular loop returns under the belt.
            k = direction*51.75
            keeper = [(k,y+t,bend(k)+q) for t,q in
                      [(-7.3,-4.5),(-7.3,-1.37),(-7.21,-.57),(-6.47,.05),(-5.66,.26),
                       (5.66,.26),(6.47,.05),(7.21,-.57),(7.3,-1.37),(7.3,-4.5)]]
            s.tube('Keeper',keeper,.78,m['hardware'])


def cabinet(m, base):
    """Retain the original case, drawer, pulls and insects. Only the dial is exchanged."""
    import cabinet as joinery
    import chasing
    import hardware
    base.update(brass=m['hardware'], plaque=m['hardware'], steel=m['steel'], black=m['shadow'])
    joinery.cabinet(base,'new')
    for key, slot in [('wood','wood'),('hide','leather'),('silk','thread'),('ebony','shadow')]:
        base[key].user_remap(m[slot])
        base[key] = m[slot]
    hardware.build(base)
    chasing.build(base)
    # Bring the 1,200-unit drawing into millimetres. Bake the factor into shared
    # meshes exactly once so local mapping frequencies are also in millimetres.
    scaled = set()
    for obj in list(bpy.context.scene.objects):
        if obj.name == 'Backboard':
            obj.scale = (1320/1730, 732/1200, 1)
        obj.location = ((obj.location.x-600)/6, (obj.location.y-432)/6, obj.location.z/6)
        if obj.data in scaled:
            continue
        if obj.type == 'MESH':
            obj.data.transform(Matrix.Scale(1/6,4))
        elif obj.type == 'CURVE':
            obj.data.transform(Matrix.Scale(1/6,4),shape_keys=True)
            obj.data.bevel_depth /= 6
        scaled.add(obj.data)
    # The insert is original panel stock, rolled just below the mount.
    for y in (-36.2,36.2):
        s.tube('Piping',[(-87.2,y,-.01),(87.2,y,-.01)],.15,m['leatherEdge'])
    inscription = bpy.data.curves.new('Cartouche inscription','FONT')
    inscription.font = bpy.data.fonts.load(str(FONT), check_existing=True)
    inscription.body = 'M U S I C'
    inscription.align_x = 'CENTER'
    inscription.align_y = 'CENTER'
    inscription.size = 6.7
    inscription.extrude = .033
    inscription.bevel_depth = .014
    inscription.materials.append(m['shadow'])
    link('Cartouche lettering',data=inscription,origin=(0,(103-432)/6,1.097))
    floor(-13,m['ground'])


def build(host, m, base):
    """Called before the gauge. The root origin is the host's instrument socket."""
    if host == 'cabinet':
        cabinet(m,base)
    else:
        {'cuff':cuff,'control':control}[host](m)
    root = link('host')
    root['instanceId'] = 'host'
    root['socket'] = 'instrument'
    for obj in bpy.context.scene.objects:
        if obj.parent is None and obj != root:
            obj.parent = root
    return root
