"""One local pass over the original recorder and the writing table, in millimetres."""
from math import cos, sin, tau, pi, sqrt, radians
from mathutils import Vector as V

from library.trial.window import basis
from scenes.trial.instrument import BASE as P
from scenes.trial.reading import TEA
from scenes.trial.workshop import UP as Y, FRONT as Z, RIGHT as X, tilt


class Stock:
    """Replace stock in the original object's coordinate frame, keeping its identity."""
    def __init__(self, obj):
        self.obj = obj
        self.v, self.f = [], []

    def sweep(self, rings, hollow=False):
        a, n = len(self.v), len(rings[0])
        for ring in rings:
            self.v.extend(ring)
        b = len(self.v)-n
        for i in range(a, b + (n if hollow else 0), n):
            j = i+n if i < b else a
            for u in range(n):
                v = (u+1) % n
                self.f.append((i+u,i+v,j+v,j+u))
        if not hollow:
            self.f.extend((tuple(reversed(range(a,a+n))),tuple(range(b,b+n))))
        return self

    def turn(self, p, axis, profile, n=64, hollow=False):
        w,u,v = basis(axis)
        dirs = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
        return self.sweep([[p+w*h+d*r for d in dirs] for h,r in profile], hollow)

    def cut(self):
        data = self.obj.data
        assert data.users == 1
        data.clear_geometry()
        data.from_pydata(self.v, [], self.f)
        data.polygons.foreach_set('use_smooth', [True]*len(self.f))
        data.update()
        data.set_sharp_from_angle(angle=radians(33))


def eased(profile, reach=.42):
    """Quadratic roundover with straight lands retained on both sides."""
    out = [profile[0]]
    for a,b,c in zip(profile,profile[1:],profile[2:]):
        q = V(b)
        x,z = V(a)-q, V(c)-q
        x *= min(.42,reach/x.length)
        z *= min(.42,reach/z.length)
        out.extend(tuple(q+x*(1-t)**2+z*t*t) for t in (0,.25,.5,.75,1))
    return out+[profile[-1]]


def detail(obj, amount, angle=28):
    mod = obj.modifiers.new('Broken edge','BEVEL')
    mod.width, mod.segments = amount, 3
    mod.limit_method, mod.angle_limit = 'ANGLE', radians(angle)
    mod.harden_normals = True


def roller(objects, resolution, radius=None):
    for ob in objects:
        ob.data.bevel_resolution = resolution
        if radius:
            ob.data.bevel_depth = radius


def finish(objects, name, scale, depth, rough=None):
    """Local shallow relief on the previous finish, preserving existing texture links."""
    mat = objects[0].data.materials[0].copy()
    mat.name = name
    tree = mat.node_tree
    bs = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    coord = tree.nodes.new('ShaderNodeTexCoord')
    noise = tree.nodes.new('ShaderNodeTexNoise')
    bump = tree.nodes.new('ShaderNodeBump')
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = 2
    bump.inputs['Strength'].default_value = .29
    bump.inputs['Distance'].default_value = depth
    link = tree.links.new
    link(coord.outputs['Object'],noise.inputs['Vector'])
    link(noise.outputs['Fac'],bump.inputs['Height'])
    normal = bs.inputs['Normal']
    if normal.is_linked:
        link(normal.links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],normal)
    if rough is not None:
        bs.inputs['Roughness'].default_value = rough
    for ob in objects:
        ob.data.materials[0] = mat


def recorder(group):
    def shell(key, name, profile, n=160, radius=.7):
        Stock(group(key,name)[0]).turn(P,Y,eased(profile,radius),n).cut()

    shell('cobalt-press','Fired enamel',[(18,177),(25,179),(36,177),(74,165),
        (87,153),(93,132),(113,120),(125,118)],192,4)
    shell('press-foot','Spun foot',[(0,184),(3,189),(8,189),(11,182),(12,181.6),
        (12.55,180.8),(13.1,181.12),(20,178),(22,176)],160,.38)
    roller(group('press-trim','Trim',6),5)
    for k,n,b in [('press-glaze','Flakes in the glaze',.30),('press-stars','Stars in gold leaf',1.04)]:
        strokes = group(k,n)
        roller(strokes,3,b)
        for sp in strokes[0].data.splines:
            for pt in sp.points:
                v = pt.co.xyz-P
                y,v.y = v.y,0
                pt.co = (* (P+Y*y+v.normalized()*(177-(y-36)*12/38-.015)),1)
    for ob in group('press-foot-pins','Foot pin',48):
        Stock(ob).turn(V((0,0,0)),(ob.location-P+Y*29).normalized(),
            [(-1.6,1.8),(-.28,2.52),(.36,2.59),(.58,2.38),(.7,1.96),
             (1.18,1.81),(1.49,1.32),(1.67,.68)],24).cut()
    for i,ob in enumerate(group('press-seat-pegs','Seat peg',24)):
        a = i*tau/24
        p = P+V((cos(a),.24,sin(a))).normalized()*115
        Stock(ob).turn(p,Y,[(100,2.64),(106.6,2.64),(106.9,3.3),
            (107.5,3.38),(107.85,3.2),(108.12,2.72)],32).cut()
    shell('press-collector','Collector',[(115,116),(122,120),(133,118),(135,103),
        (138,103),(139,79),(144,79),(149,68),(155,68),(155.65,67.26),(156.35,68),
        (161,68),(164,55)],160,.6)
    shell('press-throat','Throat',[(144,62),(157,55),(161,44),(165,42),(169,29),
        (189,29),(198,21)],96,1.3)
    for ob in group('press-seals','Seal',7):
        detail(ob,.13)
    shell('press-spindle','Spindle',[(175,18),(198,18),(199,20),(201,20),(202,18),
        (206,18),(206.5,17.4),(207.2,18),(228,18),(229,17)],80,.35)
    roller(group('steam-lines','Steam line',2),5)
    for i,ob in enumerate(group('steam-sleeves','Sleeve',10)):
        a = -.47+.1*(i//5)
        h,k,r = [(17,34,10),(48,57,8),(105,117,8),(115,179,6),(175,183,12)][i%5]
        p = P+V((sin(a),0,cos(a)))*(181 if h<90 else 153)
        Stock(ob).turn(p,Y,eased([(h,r-.8),(h+.7,r),(h+1.6,r),(h+2,r-.46),
            (k-2,r-.46),(k-1.6,r),(k-.7,r),(k,r-.8)],.22)).cut()
    left,right = P+V((-76,179,128)),P+V((-39,179,147))
    shaft, *caps = group('valve-bridge','Valve bridge',1,('Cap nut',2))
    t = (right-left).length
    Stock(shaft).turn(left,right-left,eased([(0,8),(8,8),(9,9.1),(11,9.1),
        (12,8),(t-12,8),(t-11,9.1),(t-9,9.1),(t-8,8),(t,8)])).cut()
    for ob in caps:
        Stock(ob).turn(V((0,0,0)),right-left,[(-7,6),(-5,9.8),(5,9.8),(7,6)],6).cut()
        detail(ob,.4)
    pipe = group('valve-feed','Feed')[0].data
    sp = pipe.splines[0]
    path = eased([tuple(pt.co.xyz-P) for pt in sp.points],13)
    sp.points.add(len(path)-len(sp.points))
    for pt,q in zip(sp.points,path):
        pt.co = (*(P+V(q)),1)
    pipe.bevel_resolution = 5
    rod,pin = group('setting-needle','Needle',1,('Setting pin',1))
    Stock(rod).turn(P+V((-68,179,141)),(1,38,0),eased([(0,5),(9,5),(10,4.6),
        (11,3.1),(32,2.6),(33,3.4),(35,3.4),(36,2.5),(38,2.5)])).cut()
    Stock(pin).turn(V((0,0,0)),Y,[(-4,2.8),(-3,4),(-1,4.85),(1,4.85),
        (3,4),(4.1,2.9),(4.6,1.5)],48).cut()


def drive(group):
    # 32:16, 1.625 mm module. The half pitch offset faces the first tooth into a gap.
    a = P+V((51,167,35))
    b = a+X*39
    body = Stock(group('press-drive','Escapement housing')[0])
    body.turn(a,Z,eased([(0,30),(1,32),(23,32),(25,31),(37,31),(40,30)]),112)
    body.turn(a+X*21+Z*34,X,[(0,7),(18,7)])
    body.turn(b,Z,[(26,6),(27,8.5),(37,8.5),(39,7.5),(40,4),(48,4),(49,3)])
    # Stepped pinion face and the fixed shoulder behind its bearing.
    body.turn(b,Z,[(43.45,10.8),(47,10.8),(47.35,10.46),(47.35,6.6),
                   (47.86,6.1),(47.86,4.1),(43.45,4.1)],80,True)
    teeth = group('drive-teeth','Tooth',32)
    for k in (32,16):
        for i in range(k):
            c = a if k==32 else b
            stock = Stock(teeth[i]) if k==32 else body
            angle = tau*(i+(0 if k==32 else .5))/k
            r = k*.8125
            section = [(r-2.28,-.339),(r-1.29,-.307),(r,-.233),(r+1.35,-.118),
                       (r+1.51,-.08),(r+1.51,.08),(r+1.35,.118),(r,.233),
                       (r-1.29,.307),(r-2.28,.339)]
            outline = [c+(X*cos(angle+t*tau/k)+Y*sin(angle+t*tau/k))*d for d,t in section]
            stock.sweep([[v+Z*h for v in outline] for h in (43.56,46.94)])
            if k==32:
                stock.cut()
                detail(teeth[i],.105)
    body.cut()
    detail(body.obj,.09,36)
    bushings = group('drive-bushings','Bushing',6)
    roller(bushings,4)
    bushings[4].data.bevel_depth = 1.24
    for i,ob in enumerate(group('drive-spokes','Spoke',8)):
        d = X*cos(tau*i/8)+Y*sin(tau*i/8)
        Stock(ob).turn(a+Z*45,d,eased([(9,2.4),(13.6,2.4),(14.6,1.66),(19.5,1.44),
            (21.5,2.16),(23,2.16)],.5),28).cut()
    screw = Stock(group('drive-screw','Drive screw')[0])
    screw.turn(a,Z,eased([(10,11),(44,12),(50,13),(54,11),(55,9.9),
        (56,10.25),(57,10.25),(62,8),(64,6.7)]),80)
    for s in (-1,1):
        screw.sweep([[a+Z*z+s*(X*cos(.15+(pi-.30)*i/40)+Y*sin(.15+(pi-.30)*i/40))*r
                     for i in range(41)] for z,r in [(63.95,6.68),(65.7,5.75),(66,5.36)]])
    screw.cut()

def printing(group):
    yaw = tilt(28)
    for key,label,segments in [('printing-head','Printing head',10),('print-bezel','Bezel',8),
                               ('print-slot','Throat',7)]:
        group(key,label)[0].modifiers[0].segments = segments
    die,ink = group('print-die','Die',1,('Ink',1))
    # Rollers in the mouth of the pad. Each journal enters a turned cheek.
    rollers = Stock(ink)
    for y in (65.81,71.89):
        rollers.turn(V((-34,y-70,4.35)),X,[(0,1.3),(2,1.3),(2.3,2.77),(2.6,2.88),
            (65.4,2.88),(65.7,2.77),(66,1.3),(68,1.3)],48)
    def pad(stock, width, height, depth, corner):
        stock.sweep([[V((s*(width-corner)+corner*cos(a),t*(height-corner)+corner*sin(a),z))
                    for k,(s,t) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                    for a in ((k+j/7)*pi/2 for j in range(8))] for z in (-depth,depth)])
    pad(rollers,32,8,2.5,2.7)
    rollers.cut()
    ink.modifiers[0].width = .20
    cap = Stock(die)
    for x in (-33.6,33.6):
        for y in (65.81,71.89):
            cap.turn(V((x-1.42,y-70,7.35)),X,eased([(0,2.85),(.36,2.98),
                (2.49,2.98),(2.84,2.85),(2.84,1.39),(0,1.39)],.14),40,True)
            cap.turn(V((x,y-70,1.5)),Z,[(0,1.36),(4.1,1.36)])
    pad(cap,36.5,12.5,3.5,3)
    cap.cut()
    die.modifiers[0].width = .17
    fixings = group('print-fasteners','Screw',4,('Clamp',3))
    for ob in fixings[:4]:
        Stock(ob).turn(V((0,0,0)),yaw@Z,[(-1,2.75),(.8,2.75),(1.2,2.44),
            (2.66,2.44),(3.1,1.99)],6).cut()
        detail(ob,.15)
    for ob in fixings[4:]:
        detail(ob,.09)
    tape = group('almanac-strip','Indigo almanac')[0]
    mod = tape.modifiers.new('Silk backing','SOLIDIFY')
    mod.thickness,mod.offset = .23,1
    # Project onto the real ruled grid in its own y,z section. Original punches
    # are positioned above it by a variable world-space offset along the curl.
    across = yaw@X
    path = [v.co.copy() for v in list(tape.data.vertices)[2::5]]
    rails = []
    for a,b in zip(path,path[1:]):
        d = b-a
        d -= across*d.dot(across)
        rails.append((a,d,d.cross(across).normalized()))
    def land(q):
        best = 1e9
        for a,d,n in rails:
            v = q-a
            h = a+across*v.dot(across)+d*max(0,min(1,d.dot(v)/d.length_squared))
            dist = (q-h).length_squared
            if dist<best:
                best,hit,normal = dist,h,n
        return hit,normal
    for key,stem,num,r in [('strip-borders','Tape edge',1,.29),('strip-charts','Star chart',5,.20),
                            ('strip-ticks','Typeset',1,.19)]:
        group_lines = group(key,stem,num)
        roller(group_lines,2,r)
        for ob in group_lines:
            for i,sp in enumerate(ob.data.splines):
                for j,pt in enumerate(sp.points):
                    hit,n = land(pt.co.xyz)
                    if stem=='Typeset' and j:
                        major = (i//2+1)%10==0
                        hit += across*(-1 if i%2 else 1)*(1.55 if major else -.4)
                        pt.radius = 1.06 if major else .63
                    pt.co = (*(hit+n*.045),1)
    for key,stem,num in [('strip-glyphs','Glyph',35),('strip-speckles','Star print',120)]:
        for ob in group(key,stem,num):
            hit,n = land(ob.location)
            r = max(v.co.z for v in ob.data.vertices)
            coin = Stock(ob)
            profile = [(-.06,.87),(.015,1),(.09,.92),(.12,.7)] if num==35 else [
                (-.05,.72),(.025,1),(.08,.72)]
            count = 24 if num==35 else 12
            coin.sweep([[hit-ob.location+n*h+(across*cos(tau*j/count)+n.cross(across)*sin(tau*j/count))
                         *r*k*(1.34 if num==35 and j%6==0 else 1) for j in range(count)]
                        for h,k in profile])
            coin.cut()


def table(group):
    turn = tilt(9)
    for key,name,segments in [('desk-moulding','Bolection',9),('desk-fillet','Gold fillet',7),
                              ('desk-frieze','Frieze',8)]:
        group(key,name)[0].modifiers[0].segments = segments
    # A hand-burnished margin follows the desk's own rotated front arris.
    board = group('writing-table','Walnut writing surface')[0]
    board.modifiers[0].segments = 10
    mat = board.data.materials[0].copy()
    mat.name = 'Walnut · rubbed edge'
    tree = mat.node_tree
    rough = next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Roughness']
    tex = tree.nodes.new('ShaderNodeTexCoord')
    xyz = tree.nodes.new('ShaderNodeSeparateXYZ')
    roll = tree.nodes.new('ShaderNodeMapRange')
    roll.interpolation_type = 'SMOOTHERSTEP'
    for slot,value in [('From Min',289),('From Max',337),('To Min',1),('To Max',.74)]:
        roll.inputs[slot].default_value = value
    polish = tree.nodes.new('ShaderNodeMath')
    polish.operation = 'MULTIPLY'
    link = tree.links.new
    link(tex.outputs['Object'],xyz.inputs[0])
    link(xyz.outputs['Z'],roll.inputs[0])
    link(roll.outputs[0],polish.inputs[0])
    link(rough.links[0].from_socket,polish.inputs[1])
    link(polish.outputs[0],rough)
    board.data.materials[0] = mat
    roller(group('desk-inlay','Inlay',2),4,.51)
    wear = group('desk-wear','Rubbed wax')[0]
    roller([wear],2,.105)
    for sp in wear.data.splines:
        for pt in sp.points:
            pt.co.y = .003
    for ob in group('desk-drawers','Drawer',5):
        # Matched thumbnail moulding on a recessed, flat centre field.
        drawer = Stock(ob)
        def panel(w,h,z):
            return [V((s*(w-5)+5*cos(a),t*(h-5)+5*sin(a),z))
                    for k,(s,t) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                    for a in ((k+j/6)*pi/2 for j in range(7))]
        drawer.sweep([panel(138.5-d,49-d,z) for d,z in [(1.8,-4),(0,-2),(0,2.2),(.45,3.45),
            (1.6,4),(9,4),(9.8,4.6),(10.7,4.85),(11.6,4.6),(13.7,2.3),(15.1,2)]])
        drawer.cut()
        ob.modifiers[0].width = .09
    pulls = group('desk-pulls','Rose',5,('Pull',5))
    for i,ob in enumerate(pulls[:5]):
        q = pulls[i+5].location-Z*17
        Stock(ob).turn(q,turn@Z,eased([(0,15),(4,16),(5,15.9),(5.5,15),(5.65,13.4),
            (5.35,12.6),(6,11.8),(6.4,7),(7.5,5),(12,4.5)],.32)).cut()
    for ob in pulls[5:]:
        Stock(ob).turn(V((0,0,0)),turn@Z,eased([(-8,5.5),(-5,8),(-1,10),(2,9.9),
            (5,8.8),(6,7.5),(6.65,7.8),(7.2,7.6),(8.2,5.8),(8.8,3)],1.9)).cut()

def optics(group):
    at = V((9,12,58))
    rim = group('magnifier','Magnifying glass')[0]
    Stock(rim).turn(at,Y,[(-12,33),(-11.6,35),(-11,36),(-10,36),(-9.45,35.6),(-9.1,35.6),
        (-8.75,36),(.6,36),(1.6,35.8),(2.7,35.31),(3,35),(3,32),(2.6,31.55),
        (1.3,31),(-2.16,31),(-2.33,31.66),(-5.67,31.66),(-5.84,31),(-12,31)],144,True).cut()
    roller(group('magnifier-retainer','Retainer'),6,1.36)
    lens = group('magnifier-lens','Biconvex')[0]
    # Two equal spherical surfaces and a 3.3 mm cylindrical ground edge.
    radius = (31.55**2+4.8**2)/9.6
    half = [(6.45-radius+sqrt(radius**2-r*r),r) for r in (i*31.55/44 for i in range(1,45))]
    Stock(lens).turn(V((0,0,0)),Y,[(-h,r) for h,r in half]+half[::-1],144).cut()
    glass = lens.data.materials[0].copy()
    glass.name = 'Loupe · polished crown'
    for node in glass.node_tree.nodes:
        if node.type=='BSDF_REFRACTION':
            node.inputs['Roughness'].default_value = .009
            for link in node.outputs[0].links:
                if link.to_node.type=='MIX_SHADER':
                    link.to_node.inputs[0].default_value = .89
    lens.data.materials[0] = glass
    handle,*bands = group('magnifier-handle','Loupe handle',1,('Collar',5))
    d = tilt(-17)@X
    Stock(handle).turn(at-Y*5,d,eased([(-87,5.25),(-84,6),(-79,6),(-74,5.48),
        (-65,6.45),(-57,6.19),(-53,5.8),(-42,5.8),(-35,5)],3)).cut()
    for x,ob in zip((-86,-80,-53,-47,-38),bands):
        Stock(ob).turn(at-Y*5+d*x,d,[(-2,6.46),(-1.6,6.89),(-1.28,7),(-.95,6.75),
            (.95,6.75),(1.28,7),(1.6,6.89),(2,6.46)],56).cut()


def cup(group):
    def vessel(ob, profile, n=120, blend=.42):
        Stock(ob).turn(TEA,Y,eased(profile,blend),n).cut()
    vessel(group('saucer-stand','Saucer foot')[0],[(0,49),(1,51),(2.95,52.9),(4.5,53),
        (6,52.5),(6.6,51.4),(7,51.4),(8,52),(10,32),(16,28),(22,38),(24,38)],84,.65)
    saucer,gilt = group('saucer','Coaster',1,('Gilded saucer',1))
    vessel(saucer,[(24,38),(24.8,43),(28.4,54.7),(29.2,55),(30,55),(30.75,52.6),
        (30.4,50),(29,36),(28.8,32),(29,26),(29,15)],128,1)
    roller([gilt],5,.88)
    shape = [(29,18),(33,20),(35,18),(41,26),(55,32),(73,37),(80,40),(80,38),
             (74,35),(55,29),(43,23),(38,14)]
    bowl = group('teacup','Porcelain')
    vessel(bowl[0],shape,144,2.4)
    finish(bowl+[saucer],'Tea service · fired glaze',1.8,.012)
    lip,rule = group('cup-lip','Gilded lip',1,('Pattern border',1))
    roller([lip],5,1.14)
    roller([rule],4,.49)
    transfer = group('cup-transfer','Blue transfer')[0]
    roller([transfer],3,.57)
    outer = eased(shape,2.4)[:26]
    for sp in transfer.data.splines:
        for pt in sp.points:
            q = pt.co.xyz-TEA
            y,q.y = q.y,0
            radius = next(r+(s-r)*(y-a)/(b-a) for (a,r),(b,s) in zip(outer,outer[1:]) if a<=y<=b)
            pt.co = (*(TEA+Y*y+q.normalized()*(radius-.012)),1)
    handle = group('cup-handle','Loop')[0]
    roller([handle],5,2.86)
    for i,pt in enumerate(handle.data.splines[0].points):
        t = i/36
        x = 35.1-9*t+23.4*sin(pi*t)
        y = 57+14*cos(pi*t)+6*sin(pi*t)
        pt.co = (*(TEA+V((x,y,0))),1)
        pt.radius = 1+.47*(1-sin(pi*t))**7
    vessel(group('tea','Tea')[0],[(68,33.18),(73.9,35.02),(74.61,35.34),
        (74.74,35.35),(74.55,35.08),(74.15,34.4),(74.02,33.55),(74,32)],128,.24)
    mist = group('tea-steam','Steam')[0]
    vapor = mist.data.materials[0].copy()
    vapor.name = 'Steam · soft onset'
    tree = vapor.node_tree
    density = next(n for n in tree.nodes if n.bl_idname=='ShaderNodeVolumeScatter').inputs['Density']
    source = density.links[0].from_socket
    uv = tree.nodes.new('ShaderNodeTexCoord')
    xyz = tree.nodes.new('ShaderNodeSeparateXYZ')
    ramp = tree.nodes.new('ShaderNodeMapRange')
    ramp.interpolation_type = 'SMOOTHERSTEP'
    ramp.inputs['From Max'].default_value = .085
    blend = tree.nodes.new('ShaderNodeMath')
    blend.operation = 'MULTIPLY'
    wire = tree.links.new
    wire(uv.outputs['Generated'],xyz.inputs[0])
    wire(xyz.outputs['Y'],ramp.inputs[0])
    wire(ramp.outputs[0],blend.inputs[0])
    wire(source,blend.inputs[1])
    wire(blend.outputs[0],density)
    mist.data.materials[0] = vapor


def apply(scene, materials):
    changes = {}
    def in_section(label):
        objects = scene.collection.children[label].objects
        def select(key,stem,count=1,*others):
            chosen = []
            for name,size in ((stem,count),*others):
                parts = sorted((o for o in objects if o.name.split('.')[0]==name),key=lambda ob:ob.name)
                if name=='Throat':
                    parts = [ob for ob in parts if bool(len(ob.modifiers))==(key=='print-slot')]
                assert len(parts)==size, (key,name,len(parts))
                chosen.extend(parts)
            changes[key] = [o.name for o in chosen]
            return chosen
        return select
    press = in_section('01 · Cobalt press')
    desk = in_section('03 · Writing table')
    recorder(press)
    drive(press)
    printing(press)
    table(desk)
    optics(desk)
    cup(desk)
    assert len(changes)==52
    return changes
