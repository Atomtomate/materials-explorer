"""03 · Writing table. One physical reading light, in observatory millimetres."""
from math import cos, sin, tau, radians, pi, sqrt, asin

import bpy
from mathutils import Vector as V

from library.trial.window import Finish, alloy
from scenes.trial.reading import LAMP, BULB
from scenes.trial.workshop import UP, FRONT, RIGHT, solid
from .machining import Shop, link, arc, bezier
from .spindle import turned_head, graduation

DEFAULTS = {'angleDeg': 0, 'shade': 'bell', 'finish': 'brass', 'reachMm': 76}
FOOT = V((526,0,-54))
PIVOT = FOOT + UP*270
NORMAL = V((.28,.95,-.14)).normalized()
ROD = V((.54,-.84,-.22)).normalized()


def resolve(settings=None):
    """Reject the entire edit before allocating anything in Blender."""
    if settings is None:
        settings = {}
    if not isinstance(settings,dict):
        raise ValueError('settings must be an object')
    values = DEFAULTS.copy()
    for key, value in settings.items():
        if key not in DEFAULTS:
            raise ValueError(f'unknown setting {key!r}')
        values[key] = value
    for key, low, high in [('angleDeg',-12,12),('reachMm',70,82)]:
        v = values[key]
        if type(v) not in (int,float) or not low <= v <= high:
            raise ValueError(f'{key} must be a number in [{low}, {high}]')
    for key, options in [('shade',('bell','dome','cone')),('finish',('brass','ink','jade'))]:
        if type(values[key]) is not str or values[key] not in options:
            raise ValueError(f'{key} must be one of {options}')
    return values


def _spun_brass():
    """Broken turning lines, crosswise wiping and fine oxide on the bell."""
    g = Finish('Bell · lathe lines')
    cloud = g.grain((13,13,9),3.7,.45)
    lathe = g.grain((19,19,.25),2.3,.12)
    stain = g.cut(g.add(cloud,g.mul(g.noise(.92,3),.26)),.595,4.2)
    grain = g.add(g.mul(lathe,.27),g.mul(stain,.7))
    marks = g.grain((12,12,.43),2.7,.14)
    hatching = g.cut(g.grain((.38,4,4.4),2.2,.26),.64,7)
    scuffs = g.cut(g.add(g.noise(4,3),g.mul(hatching,.25)),.661,6)
    pits = g.cut(g.noise(.33,2),.626,7)
    relief=g.add(g.add(marks,g.mul(pits,-.53)),g.mul(scuffs,.39))
    g.relief(relief,.054,.48)
    clean=g.mix(stain,(.69,.374,.108,1),(.425,.194,.053,1))
    gold=g.mix(g.mul(scuffs,.33),clean,(.85,.495,.161,1))
    rough=g.add(g.linear(grain,.139,.129),g.add(g.mul(marks,.19),g.mul(pits,.085)))
    g.finish(gold,rough,g.linear(stain,-.16,1),.065)
    return g.material


def _hardware(m):
    return {
        'oxide': alloy('Blued hub',(.026,.034,.046),(.014,.011,.017),.31),
        'friction': solid('Fibre drag washer',(.135,.032,.011),.04,.61),
        'ruby': solid('Garnet',(.36,.009,.006),.26,.17,.54),
        'lining': m['lining'], 'bulb': m['bulb'],
    }


def _stock(m, finish):
    # Object-space grain follows every movement. A broad bloom of tarnish is
    # cut by the much finer circular lines left by spinning the sheet.
    g = Finish('Spun sheet')
    cloud = g.grain((13,13,9),3.7,.45)
    lathe = g.grain((19,19,.25),2.3,.12)
    stain = g.cut(g.add(cloud,g.mul(g.noise(.92,3),.26)),.595,4.2)
    grain = g.add(g.mul(lathe,.27),g.mul(stain,.7))
    g.relief(grain,.03,.35)
    g.finish(g.mix(stain,(.69,.374,.108,1),(.425,.194,.053,1)),
             g.linear(grain,.20,.205),g.linear(stain,-.16,1),.065)
    # Drawn and milled stock has tighter grain than the spun sheet. Keep
    # its specular break fine enough to retain the uninterrupted stem line.
    h = Finish('Drawn brass')
    marks = h.grain((.48,.48,6.1),2.6,.19)
    aged = h.cut(h.add(h.noise(4.6,3),h.mul(marks,.31)),.65,3.8)
    h.relief(marks,.012,.31)
    h.finish(h.mix(aged,(.704,.383,.119,1),(.433,.223,.060,1)),
             h.linear(h.add(aged,h.mul(marks,.5)),.122,.182),.976,.085)
    mats = {
        'sheet': g.material,
        'brass': h.material,
        'bright': alloy('Cut edge',(.87,.543,.192),(.52,.246,.043),.146),
        'steel': alloy('Silvered fastener',(.59,.62,.65),(.121,.108,.122),.225),
        **_hardware(m),
    }
    for key, rgb in [('ink',(.009,.036,.087)),('jade',(.006,.098,.066))]:
        enamel = Finish('Fired '+key)
        field = enamel.grain((7,7,10),3.2,.44)
        enamel.relief(enamel.noise(.37,2),.011,.32)
        enamel.finish(enamel.mix(field,(*(v*.32 for v in rgb),1),(*(v*1.6 for v in rgb),1)),
                      enamel.linear(field,.12,.19),.19,.47)
        enamel.put('Coat Roughness',.137)
        mats[key] = enamel.material
    mats['shade'] = _spun_brass() if finish=='brass' else mats[finish]
    return mats


def _stand(f):
    p = FOOT
    f.lathe('foot',p,UP,[
        (0,49),(.7,50.4,'oxide'),(1.8,50.5),(2,51.3,'bright'),(2.7,52),(3.8,52),
        (4.4,51.5),(4.9,50.8,'oxide'),(5.2,49.8,'ink'),(10.3,49.8,'oxide'),
        (10.7,50.5,'bright'),(11.25,51),(12.3,50.9),(12.9,50.2,'sheet'),
        (15.8,47.9,'sheet'),(17.6,45.9,'sheet'),(18.9,43.9),(19.5,42.4,'ink'),
        (19.5,26.2,'bright'),(20.3,25.9),(21.2,25),(22,22.3,'sheet'),
        (23.7,18.6,'sheet'),(26,15.1,'sheet'),(29.3,12.3,'sheet'),(34,10.6,'sheet'),
        (39,10.1,'oxide'),(39.6,9.3),(41,9.2)],'brass',count=192,name='Lamp foot')
    f.ring('foot.line',p,UP,6.45,7.18,49.95,'bright',49.72,.09,count=192)
    f.ring('foot.fillet',p,UP,19.41,19.72,41.7,'bright',41.12,.08,count=192)
    f.ring('foot.inset',p,UP,19.45,19.71,27.7,'bright',27.31,.07,count=144)
    # A momentary push switch. The room clock owns the electrical state.
    k = p+V((-18,19.5,29))
    f.lathe('switch.bezel',k,UP,[(0,6.55),(.39,6.76),(.74,6.76),(1.6,5.98),
            (2,5.33,'oxide'),(2.03,4.54,'oxide'),(1.54,4.25,'oxide'),(0,4.25)],'bright',hole=True)
    f.lathe('switch.button',k,UP,[(0,4.12),(2.6,4.12),(3.14,3.98),(3.62,3.45),
            (4.05,2.4),(4.3,.68)],'ruby')
    zero = -.5555
    for i in range(4):
        angle = zero+pi*(i+.5)/2
        q = p+19.5*UP+34*(RIGHT*sin(angle)+FRONT*cos(angle))
        f.ring(f'foot.eye.{i}',q,UP,0,.39,2.92,'bright',2.24,.11,count=56)
        f.screw(f'foot.screw.{i}',q+UP*.19,UP,2,angle)
    # Three gilt stars and a recessed switch at the fourth cardinal point.
    stars = []
    for i in (1,2,3):
        t = zero+i*pi/2
        path = []
        for j in range(16):
            s = (1 if j%4==0 else .54 if j%2==0 else .22)
            along = 34.2+4.3*s*cos(pi*j/8)
            cross = 6.8*s*sin(pi*j/8)
            path.append((along*sin(t)+cross*cos(t),-along*cos(t)+cross*sin(t)))
        stars.append(path)
    f.slabs('foot.stars',p,UP,stars,19.48,19.67,'bright',.032)
    cuts = []
    for i in range(48):
        if abs(i-24)>21 or i%6 == 0:
            continue
        t = (zero+pi+i*tau/48)*180/pi
        cuts.append(arc(t-.58,t+.58,39.58,39.94))
    f.slabs('foot.border',p,UP,cuts,19.48,19.62,'brass',.022)
    f.lathe('stem',p,UP,[(41,8.2),(44,7.4),(49,6.1),(214,6.1),(216,7.5),(220,7.5)],
            'brass')
    f.lathe('stem.grip',p,UP,[(49,6.5),(50.5,7.37),(53,7.65),(56,7.57),(62,7.32),
            (93,7.32),(99,7.57),(102,7.65),(105,7.37),(106,6.48),(106,6.12),(49,6.12)],
            'ink',hole=True,count=144,flute=lambda j,a: .26*cos(16*a) if 3<=j<=6 else 0)
    for i,(h,r) in enumerate(((40,10.2),(103,8.5),(211,8.3))):
        f.lathe(f'stem.collar.{i}',p+UP*h,UP,[(0,r-.81),(.6,r),(1.7,r),(2.3,r-.83,'oxide'),
                (3.3,r-.82),(4,r-.11),(6,r-.19),(7.7,r-1.07,'oxide'),(8.6,r-1.3)],
                'bright')
    # Cast offset keeps the stationary cheek behind the rocking arm.
    h = p+UP*219
    f.tube('stem.crank',bezier(h,h+UP*17,PIVOT-20*FRONT-UP*40,PIVOT-20*FRONT-UP*12,
           120 if f.density==2 else 40),
           6.9,'brass')
    f.lathe('stem.gland',PIVOT-FRONT*20,UP,[(-26,7.2),(-25,8.3),(-23.6,8.4),
            (-22,7.76,'oxide'),(-20.3,7.81),(-18,8.77),(-13,8.8)],'bright')


def _clutch(f,a):
    c = PIVOT
    # A 7.8 mm shoulder in an 8 mm bore. Friction faces abut the carrier.
    f.ring('pivot.cheek',c,FRONT,-28,-7.5,16.5,'brass',bevel=1.15,count=144)
    f.lathe('pivot.pin',c,FRONT,[(-7.5,3.9),(11.5,3.9),(11.58,4),(14.92,4),
                                  (15.08,3.76),(16.03,3.76)],'steel')
    f.ring('pivot.fibre',c,FRONT,-7.5,-5.5,15.8,'friction',4.04)
    a.lathe('pivot.wheel',c,FRONT,[(-5.5,17.1),(-5,18.3),(-4.3,18.9,'bright'),
            (-3.15,18.9),(-2.7,18.5),(3.2,18.5,'bright'),(3.9,19.35),(5.8,19.35),
            (6.6,18.55),(6.9,17.95,'oxide'),(6.9,17.21,'ink'),(6.9,10.6,'oxide'),
            (6.9,4),( -5.5,4)],'brass',count=144,hole=True)
    f.ring('pivot.pad',c,FRONT,6.9,8.52,10.52,'friction',4.04)
    f.ring('pivot.plate',c,FRONT,8.52,11.55,11.2,'bright',4.04,.32)
    # Mate along radial faces: 17° from centre − 5° of dog = 12° of travel.
    for sign,key in ((1,'left'),(-1,'right')):
        f.slabs('pivot.'+key,c,FRONT,[arc(sign*17,sign*38,10.9,18.6)],8.52,11.5,'bright',.19)
        t = radians(sign*27.5)
        f.screw('pivot.'+key+'.bolt',c+FRONT*11.5+(UP*cos(t)-RIGHT*sin(t))*15,FRONT,1.56,sign*.71)
    a.slabs('pivot.tongue',c,FRONT,[arc(-5,5,12.04,19.48)],6.9,12.4,'steel',.12)
    a.slabs('pivot.index',c,FRONT,[[(0,18.93),(-.83,13.3),(.83,13.3)]],12.39,12.54,'ruby',.04)
    graduation(f,a,c)
    f.knurl('pivot.nut',c,FRONT,11.55,15,9.48,'brass',52,.48,4)
    f.ring('pivot.welt',c,FRONT,15,15.62,9.54,'bright',5.9,.2)
    # Back the small annular screw seat all the way to its 3.79 mm bore.
    f.ring('pivot.well',c,FRONT,15.62 if f.density else 15.61,15.79,8.8,'oxide',
           3.79 if f.density else 5.4,.08)
    turned_head(f,c)


def _balance(a,reach):
    c, n = PIVOT,ROD
    a.lathe('balance.rod',c,n,[(17.48,3.42),(19,4.7),(27,4.6),(29,3.95),
            (44,3.95),(47,3.5),(102,3.5)],'brass',count=144)
    a.ring('balance.ferrule',c,n,18.7,24,5.94,'bright',bevel=.57)
    a.ring('balance.collet',c,n,24,26,5.22,'oxide')
    p = c+n*reach
    a.knurl('balance.lock',p,n,-22,-18,6.15,'bright',36,.38,3.5)
    a.lathe('balance.weight',p,n,[(-18,7.4),(-16,8.83),(-14.6,11.3),(-12,14.18),
        (-9,15.95),(-7,16.56,'bright'),(-5.6,16.75,'oxide'),(-5.1,16.47,'ink'),
        (5.1,16.47,'oxide'),(5.6,16.75,'bright'),(7,16.56),(9,15.95),(12,14.18),
        (14.6,11.3),(16,8.83),(18,7.4),(18,3.5),(-18,3.5)],'sheet',count=144,hole=True)
    for i,z in enumerate((-3.9,3.9)):
        a.ring(f'balance.line.{i}',p,n,z-.24,z+.24,16.61,'bright',16.43,.07)
    a.lathe('balance.finial',c,n,[(102,4.32),(103,5.11),(104,5.1),(105,4.66),
            (105.7,2.77),(106,1.31)],'bright')


def _chasing(a):
    """Raised gilt in the blue waist. Map the inlays to the actual tapered skirt."""
    verts, faces = [], []
    pooled=a.m.get('pooled',False)
    ridges=set()
    if pooled:
        from .glaze import elevation
    def stamp(theta,path):
        v, k = len(verts),len(path)
        if a.density:
            # A die-struck crest. Follow the actual cone and ease the
            # edges onto a shallow crown. One flat ngon here triangulates
            # across a curved surface and leaves visible facets in macro.
            centre = sum(x for x,_ in path)/k
            def insert(x,h,thickness):
                ang = theta+x/51
                r = 51-h*.25+thickness+(elevation(h) if pooled else 0)
                verts.append((r*cos(ang),r*sin(ang),h))
            faceted=k==16 and a.m.get('coined',False)
            # The die forms an eight-point compass rose. Its 16 alternating
            # ridges and valleys carry different reflections right to the hub.
            levels=(((1,-.048),(1,.032),(.968,.057),(.86,.079),
                     (.7,.106),(.51,.139),(.32,.172),(.13,.205)) if faceted else
                    ((1,-.048),(1,.045),(.925,.093),(.73,.132),(.40,.147)))
            for j,(scale,z) in enumerate(levels):
                b = len(verts)
                for x,y in path:
                    insert(centre+(x-centre)*scale,(y+1.6)*scale-1.6,z)
                if j:
                    for i in range(k):
                        nxt = (i+1)%k
                        faces.append((b-k+i,b-k+nxt,b+nxt,b+i))
                        if faceted and j>=2:
                            ridges.add((b-k+i,b+i))
                else:
                    faces.append(tuple(reversed(range(v,v+k))))
            top = len(verts)
            insert(centre,-1.6,.226 if faceted else .15)
            if faceted:
                ridges.update((top-k+i,top) for i in range(k))
            faces.extend((top-k+i,top-k+(i+1)%k,top) for i in range(k))
            return
        for thickness in (-.06,.128):
            for x,h in path:
                ang = theta+x/51
                r = 51-h*.25+thickness
                verts.append((r*cos(ang),r*sin(ang),h))
        faces.extend((tuple(reversed(range(v,v+k))),tuple(range(v+k,v+2*k))))
        faces.extend((v+i,v+(i+1)%k,v+k+(i+1)%k,v+k+i) for i in range(k))
    for j in range(24):
        t = j*tau/24
        compass = []
        for i in range(16):
            s = (1 if i%4==0 else .52 if i%2==0 else .226)
            compass.append((s*cos(i*pi/8)*3.35,s*sin(i*pi/8)*2.77-1.6))
        stamp(t,compass)
        for sign in (-1,1):
            u = sign*4.77
            dx = 1.15 if a.density else 1.28
            stamp(t,[(u-dx,-1.6),(u,-1.88),(u+dx,-1.6),(u,-1.32)])
        segments = 48 if a.density==2 else 12
        stamp(t+pi/24,[(.62*cos(i*tau/segments),.62*sin(i*tau/segments)-1.6)
                       for i in range(segments)])
    obj=a.shape('shade.chasing',LAMP,NORMAL,verts,faces,'bright',bool(a.density))
    if ridges:
        for edge in obj.data.edges:
            if tuple(sorted(edge.vertices)) in ridges:
                edge.use_edge_sharp=True


def _head(a, model):
    n, p = NORMAL, LAMP
    # Spun shade, a single closed solid. The lining shares its boundary and all
    # profile vertices with the metal, so it cannot protrude through the bell.
    outer = {
        'bell': [(4,48.76),(7.5,46.6),(11,45.21),(15,43.98),(19,42.38),(22.5,40.44),
                 (25.5,38.04),(28.2,34.49),(30.75,29.89),(33,23.91),(34.5,18.3)],
        'dome': [(4,49.57),(7.5,49.02),(11,48.1),(15,46.45),(19,44.31),(22.5,41.78),
                 (25.5,38.82),(28.2,35.04),(30.75,30.23),(33,23.91),(34.5,18.3)],
        'cone': [(4,48.37),(7.5,45.72),(11,43.07),(15,40.04),(19,37.01),(22.5,34.36),
                 (25.5,32.09),(28.2,30.04),(30.75,27.7),(33,23.91),(34.5,18.3)]}[model]
    top = [(-8.9,52.46),(-8.68,53.42),(-7.94,54.1),(-7.18,54.22),(-6.48,53.97),
           (-5.85,53.35),(-5.57,52.39,'oxide'),(-5.12,52.28),(-4.81,52.2025,'ink'),
           (1.61,50.5975),(2.09,50.48,'oxide'),(2.35,50.38,'shade')]
    outside = [(h,r,'shade') for h,r in outer]
    crown = [(35.5,14.4),(35.5,10.15),(33.85,10.15),(33.85,14.05,'lining')]
    inner = [(h-1.4,r-1.36,'lining') for h,r in reversed(outer)]
    inner.extend([(1.6,48.82,'lining'),(-4.9,50.45,'lining'),(-7.23,51.05,'lining'),
                  (-8.36,51.61)])
    def ribs(i,theta):
        j = i-len(top)
        if 0<=j<11:
            return .36*sin(j*pi/10)**2*(cos(theta*24)-.4)
        return 0
    if a.density:
        from .forming import shell
        shell(a,p,n,outer)
    else:
        a.lathe('shade',p,n,top+outside+crown+inner,'bright',count=288,hole=True,
                name='Spun shade',flute=ribs)
    _chasing(a)
    # Captive socket seats on the crown. The glass retains its original optical
    # centre. Its short offset neck returns to the centre of the collar.
    # Give the full 1.31 mm retaining nut a 20 mm land. The mating thread
    # is represented by its nominal envelope, with .02 mm radial clearance.
    taper,land = (31.8,32.1) if a.density else (33.6,33.8)
    a.lathe('socket',p,n,[(23.4,8.85),(23.9,9.37),(25.2,9.52,'oxide'),(26,9.52),
            (taper,9.52),(land,10),(35.5,10),(35.5,15.55),(36.24,16.75),
            (37.9,16.78),(39.1,15.82,'oxide'),(39.6,14.08,'brass'),
            (41.3,13.43,'brass'),(43.4,12.76,'oxide'),(44,11.76,'ink'),
            (53,11.76,'oxide'),(53.6,12.06),(54,12.69),(55.5,12.69),
            (56,12.08,'brass'),(58,10.8,'brass'),(59.6,8.65),(60,7.36)],'bright',count=128)
    a.ring('socket.nut',p,n,32.54,33.85,13.78,'brass',10.02,.28)
    a.knurl('socket.ring',p,n,45.72,50.55,12.23,'brass',56,.34,11.76)
    a.lathe('socket.gland',p,n,[(60,7.84),(60.5,8.24),(62.2,8.24),(63,7.72),
            (65,6.37),(65.7,5.79,'oxide'),(66.2,5.04)],'bright')
    # Truncate a 14 mm sphere on its 11.6 mm latitude; meet this ring exactly.
    h = 11.6
    alpha = asin(h/14)
    if a.density:
        from .forming import diffuser
        diffuser(a,BULB,n,alpha)
    else:
        sphere = [(-14*cos(t),14*sin(t)) for t in ((pi/2+alpha)*i/40 for i in range(1,41))]
        a.lathe('bulb',BULB,n,sphere,'bulb',count=96,name='Frosted bulb')
    delta = BULB-p
    height = delta.dot(n)
    v = FRONT.rotation_difference(n).inverted()@(delta-n*height)
    a.lathe('globe.neck',p,n,[(height+h,sqrt(196-h*h)),(14.5,7.01),(17.2,6.39),
            (20.8,6.48),(23.4,7.25)],'bulb',shift=lambda i: v*(1,.82,.39,.07,0)[i])
    # A bent brass tube starts tangent to the pivot union and ends normal to
    # the socket. The rearward rake in Z is significant from the room gate.
    start = V((-.785,.615,-.064)).normalized()
    end = p+n*65.6
    a.tube('neck',bezier(PIVOT+start*24,PIVOT+start*73,end+n*34,end,
           192 if a.density==2 else 64),4.59,'brass')
    a.lathe('neck.union',PIVOT,start,[(17.1,5.1),(19,6.21),(20,6.48),(21.2,6.41,'oxide'),
            (21.9,5.92,'brass'),(26,5.89),(27,6.23),(27.95,6.21),(28.6,5.04)],'bright')


def checkpoint(m, settings=None):
    """Sparse pivot checkpoint. Retained for reproducible material comparisons."""
    return _assemble(m, settings, 0, False)


def coarse(m, settings=None):
    """Same continuous design as dense, sampled at the earlier resolution."""
    return _assemble(m, settings, 1, False)


def dense(m, settings=None):
    """Intermediate part study with the checkpoint's exact material recipes."""
    return _assemble(m, settings, 2, False)


def control(m, settings=None):
    """First ceramic finish with a straight star band, kept for the optical trials."""
    return _assemble(m, settings, 2, True)


def build(m, settings=None):
    """Drop-in for reading.lamp. Called inside the host writing-table section."""
    return _assemble(m, settings, 2, True, 'coined')


def experiment(m, settings=None, *, finish):
    """Matched 18× surface trials, outside the four public settings."""
    return _assemble(m,settings,2,True,finish)


def _assemble(m, settings, density, physical, trial=None):
    values = resolve(settings)
    if physical:
        from .surfaces import turned_stock
        stock = turned_stock(m,values['finish'],trial)
    else:
        stock = _stock(m,values['finish'])
        if density:
            stock['return'] = stock['lining']
            from .surfaces import clear
            stock['diffuser'] = clear()
    root = link('Reading lamp · pedestal',origin=FOOT)
    root['componentId'] = 'nocturne.reading-lamp@1'
    for k,v in values.items():
        root[k] = v
    joint = link('Reading lamp · rocker',root,origin=PIVOT-FOOT)
    joint['jointId'] = 'arm'
    joint.rotation_euler.z = radians(values['angleDeg'])
    stop = joint.constraints.new('LIMIT_ROTATION')
    stop.name = 'Face stops ±12°'
    stop.owner_space = 'LOCAL'
    stop.use_limit_x = stop.use_limit_y = stop.use_limit_z = True
    stop.min_z, stop.max_z = radians(-12),radians(12)
    fixed, arm = Shop(root,FOOT,stock), Shop(joint,PIVOT,stock)
    fixed.density = arm.density = density
    _stand(fixed)
    _clutch(fixed,arm)
    _balance(arm,values['reachMm'])
    _head(arm,values['shade'])
    return root


def aim_light(root, light):
    """Optional study adapter. Invoke *after* lighting.build in an isolated scene.

    Keep the supplied area panel and its spread, power, colour and local pose.
    The host's original zero pose needs no adapter. Binding a nonzero pose is
    idempotent and subsequent motion follows the evaluated joint, stops included.
    """
    joint = next(child for child in root.children if child.get('jointId')=='arm')
    if light.parent == joint or joint.rotation_euler.z == 0:
        return
    if light.type != 'LIGHT' or light.data.type != 'AREA' or light.parent:
        raise ValueError('expected the free reading panel from lighting.build')
    bpy.context.view_layer.update()
    local = light.matrix_world.copy()
    local.translation -= PIVOT
    light.parent = joint
    light.matrix_basis = local
