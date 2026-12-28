"""Opt-in transit clock balcony and spring terrace. All additions are passive.

Build once on the dressed harbour after hill and ridgeline. The collection can
be disabled independently. The clock, small dome, their panels and the planted
ledges remain intact, including their original Watch control.
"""
from math import cos, sin, tau, pi
from random import Random

import bpy
from mathutils import Vector

from . import hill
from .joinery import Hull, X, Y, Z, collection


_TITLE = 'Loggia · Meridian terraces'
_CLOCK, _U, _F = hill._CLOCK, hill._U, hill._F


def _needle(h, foot, height, size):
    """Tapered lightning rod with bronze insulators and a scalloped base."""
    z = height*Z
    for key, a, b, r, s in (
            ('cream', -.071, .101, 1., .796), ('honey', .097, .137, .917, .899),
            ('seam', .133, .307, .709, .55), ('honey', .302, .347, .794, .652),
            ('bronze', .335, .79, .393, .174), ('honey', .787, .859, .5, .164),
            ('bronze', .851, 1., .164, .041)):
        h.pin(key, foot+a*z, foot+b*z, size*r, 7, size*s)


def _clock(h):
    """Cantilevered bow, turned clock case and hood over the original dial."""
    c,u,f = _CLOCK,_U,_F

    # A recessed lip sits behind the stock hour ring. Widen it towards the
    # viewer to keep a clear oblique view all the way to the circumference.
    axle = c+f*1.024
    for key, profile in (
            ('bronze', ((-.161,.884),(.002,.947),(.118,.975),(.17,.966),
                        (.252,.897),(.244,.865),(.087,.823),(-.155,.834))),
            ('honey', ((.069,.964),(.092,.988),(.126,.983),(.142,.959))),
            ('honey', ((.185,.946),(.225,.941),(.264,.906),(.254,.879),(.203,.913)))):
        h.lathe(key,axle,profile,32,f,cap=False,seam=True)
    for i in range(8):
        d = u*sin(i*tau/8)+Z*cos(i*tau/8)
        k = 'copper' if i%2 else 'honey'
        h.pin(k, axle+.072*f+.911*d, axle+.169*f+1.04*d, .081, 7, .058)

    # South-facing balcony. The turned lower stone courses run halfway
    # around the corner to join the east window's existing sill.
    for key, profile in (
            ('sand', ((-1.566,.699),(-1.296,1.128),(-1.207,1.166))),
            ('cream', ((-1.213,1.181),(-1.115,1.283),(-1.013,1.287))),
            ('bronze', ((-1.027,1.297),(-.931,1.302))),
            ('honey', ((-.965,1.313),(-.949,1.335),(-.906,1.313)))):
        h.lathe(key,c+.336*f,profile,20)
    for side in (-1,1):
        col = c+u*(1.008*side)+f*.822
        h.pin('cream',col-.992*Z,col+.973*Z,.123,7,.108)
        h.pin('bronze',col-.813*Z,col+.914*Z,.131,7,.117)
        for z,r,key in ((-.878,.175,'sand'),(-.761,.183,'honey'),
                        (.896,.156,'honey'),(1.047,.182,'cream')):
            h.pin(key,col+z*Z,col+(z+.184)*Z,r,7,r*(.77 if z<0 else 1.24))
        # Two short stays under the east and west shoulders of the hood.
        h.pin('copper',col+.681*Z,col+.37*f+1.124*Z,.058,6,.092)
        h.pin('sand',col-1.72*Z-.296*f,col-1.065*Z+.224*f,.127,7,.181)

    # The long return on the sun side presents an angled cream face as
    # well as the shadow of the hood. A moulded edge caps the clock case.
    for key, z0,z1,r0,r1 in (
            ('bronze',1.045,1.135,1.123,1.325),
            ('cream',1.128,1.323,1.358,1.301),
            ('honey',1.318,1.39,1.303,1.262)):
        h.stack(key,[[c+u*r*a+f*(.051+r*b)+Z*z for a,b in (
                     (.814,.889),(1.,.557),(1.,-.72),(.78,-.89),
                     (-.78,-.89),(-1.,-.72),(-1.,.557),(-.814,.889))]
                     for r,z in ((r0,z0),(r1,z1))], soft=False)
    # A high telegraph pole on the keeper's stair. Its open gap beside the
    # astronomical rings and the clock's eastern windows is intentional.
    p = hill._STAIR_EAVE+.893*X-.332*Y
    for key,profile in (
            ('bluff',((-3.14,.529),(-1.912,.468))),
            ('cream',((-1.925,.461),(-1.598,.397),(-.336,.327))),
            ('bronze',((-.346,.386),(-.282,.394))),
            ('cream',((-.288,.388),(.123,.308))),
            ('honey',((.117,.313),(.162,.427),(.217,.402))),
            ('cream',((.21,.405),(.528,.315))),
            ('sea',((.524,.316),(.65,.316),(.812,.118)))):
        h.lathe(key,p,profile,8,soft=False,angle=-.328-pi/8)
    _needle(h,p+.788*Z,1.833,.149)
    h.pin('bronze',p-.347*X+Z*1.638,p+.351*X+Z*1.638,.036,6)
    for s in (-1,1):
        b = p+.301*s*X+Z*1.638
        h.pin('honey',b-.022*Z,b+.119*Z,.051,6,.042)


def _cupola(h):
    """Rain lip and a slender cap following the small dome's existing ribs."""
    c,r,_ = hill._DOMES[1]
    h.lathe('bronze',c,((-.169,r*1.108),(-.115,r*1.15),(-.075,r*1.064),
                        (-.071,r*1.019),(-.159,r*1.02)),24,cap=False,seam=True)
    h.lathe('honey',c,((-.097,r*1.144),(-.077,r*1.159),(-.059,r*1.108),
                       (-.085,r*1.069)),24,cap=False,seam=True)
    _needle(h,c+Z*(r*1.151),.582,.076)


def _walk(h):
    """The short ramp from the upper orchard to the spring's inspection walk."""
    # The three arches face east along the return. The parapet feet lap
    # the existing bronze coping at Z=6.021. Each spandrel leans into the
    # stair so the visible side can take the same key as the upper stone.
    p = Vector((-3.589,20.697,0.))
    u = Vector((.357,.934,0.)).normalized()
    f = u.cross(Z)
    dx = .363

    def z(t):
        return 6.534-.252*t

    def at(t,lift,distance=0.):
        return p+u*t+f*(distance-.173*(lift-6.02))+lift*Z

    def cut(key,outline,back,front):
        h.stack(key,[[at(t,r,d) for t,r in outline] for d in (back,front)],soft=False)

    # A stone bracket under the overhanging walk ties it to the old pilaster.
    h.box('bronze',(-3.59,21.319,5.963),(.352,1.386,.088))
    h.pin('sand',(-3.624,21.83,5.561),(-3.61,20.764,5.952),.123,7,.087)
    cut('cream',((-.034,5.934),(1.2,5.934),(1.2,6.019),(-.034,6.019)),-.227,.051)
    for k in range(3):
        x = dx*(k+.5)
        r = .127-.005*k
        rise = z(x)-.051-r
        outline = [(x-.5*dx,5.99),(x-r,5.99)]
        outline += [(x-r*cos(i*pi/8),rise+r*sin(i*pi/8)) for i in range(9)]
        outline += [(x+r,5.99),(x+.5*dx,5.99),(x+.5*dx,z(x+.5*dx)),
                    (x-.5*dx,z(x-.5*dx))]
        cut('cream',outline,-.138,.013)
        h.pin('bronze',at(x-.15,6.093,-.059),at(x+.15,6.093,-.059),.017,5)
    for k in range(4):
        x = dx*k
        h.pin('ivory',at(x,5.979),at(x,z(x)),.056,7,.041)
        h.pin('sand',at(x,z(x)-.042),at(x,z(x)+.014),.049,7,.064)
        if k in (0,3):
            h.pin('honey',at(x,z(x)+.003),at(x,z(x)+.18),.038,7,.023)
    for key, base, high, width in (('bronze',-.019,.015,.013),('cream',.011,.088,.046),
                                    ('honey',.087,.114,.021)):
        a,b = -.036,3*dx+.078
        cut(key,((a,z(a)+base),(b,z(b)+base),(b,z(b)+high),(a,z(a)+high)),-.157,width)
    # From the last pier a fine open rail follows the cistern's front edge.
    for i in range(4):
        a = Vector((-3.214+i*.269,21.734,5.99))
        h.pin('bronze',a,a+Z*.291,.022,6)
        h.pin('honey',a+Z*.261,a+Z*.343,.039,6,.021)
    h.pin('bronze',(-3.268,21.734,6.245),(-2.401,21.734,6.245),.026,6)

    # A short brass safety rail flanking the stair leaves the eastern bed open.
    p = Vector((-.536,21.926,6.011))
    for z1, radius in ((.108,.019),(.276,.028)):
        h.pin('bronze',p-X*.94-Y*.227+z1*Z,p-Y*.223+z1*Z,radius,6)
    for i in range(4):
        q = p-X*(.908-.286*i)-Y*.228
        h.pin('cream',q-Z*.038,q+Z*.253,.063,6,.037)
        h.pin('honey',q+Z*.232,q+Z*.327,.074,6,.057)


def _rocks(h):
    """Jointed limestone caps on the shoulder between the spring and the bridge."""
    rng = Random(534)
    # A high eastern face catches the upper sky, undercut beds stay cool.
    # Each root extends through the stock ledge toward the existing cliff.
    for j,(x,y,z,rx,ry,height) in enumerate((
            (-.142,24.26,6.097,.249,.842,2.073),
            (.156,25.19,5.893,.367,.722,1.63),
            (.313,25.93,5.65,.213,.685,2.046),
            (.599,28.27,5.296,.33,.862,1.875),
            (.081,31.24,7.63,.644,1.19,2.68),
            (.63,31.692,7.452,.382,.956,2.366),
            (1.135,32.241,7.417,.459,1.232,3.795),
            (1.487,32.41,6.983,.303,1.094,2.643),
            (1.856,33.56,6.517,.422,1.57,2.963),
            (1.657,33.254,5.776,.283,1.044,2.772),
            (2.012,36.57,6.87,.367,1.49,2.155),
            (2.207,39.88,6.314,.299,1.631,1.906))):
        phase = rng.uniform(-.272,.481)
        corners = [(a+phase,rng.uniform(.814,1.212),rng.uniform(-.188,.138))
                   for a in (i*tau/8 for i in range(8))]
        rings = []
        shoulder = height*rng.uniform(.458,.637)
        for lift,spread,lean in ((-height,1.176,-.535),(-shoulder-.083,.955,-.127),
                                 (-shoulder,1.146,.053),(-.281*height,1.08,-.103),
                                 (-.211*height,.94,-.122),(-.162*height,1.123,.118),
                                 (-.047*height,.876,.081),(0.,.633,-.101)):
            row = []
            for a,r,off in corners:
                row.append((x+rx*(lean+r*spread*cos(a)),
                            y+ry*(r*spread*sin(a)+lift*.135),
                            z+lift+rx*(off-.14*cos(a))))
            rings.append(row)
        start = len(h.ids)
        h.stack(('bluff','chalk','bluff','chalk')[j%4],rings,soft=False)
        # A thin, eroded shale seam breaks up the chalk and deepens the
        # shadow directly below its lip. The bed cuts the slope unevenly.
        seam = h.lookup.setdefault('shale',len(h.lookup))
        for i in range(8):
            h.ids[start+8+i] = seam
            h.ids[start+32+i] = seam
            if j%3==0:
                h.ids[start+i] = seam
        if j in (0,1,4,5,6,8,10):
            h.sphere('moss',(x+.089*rx,y,z+.016),.649*rx,7,3,(1.,ry/rx,.236),False)


def _cypress(h,p,height,r,lean,rng):
    """Split leaders and uneven vertical sprays lean inland with the wind."""
    def spine(t):
        return p+height*t*Z+lean*(1.71*t-.71*t*t)*X+r*.148*sin(6.6*t)*Y

    h.wire('bark',[spine(i/4) for i in range(5)],
           [r*size for size in (.243,.195,.133,.066,.013)],5)
    for k in range(8):
        t = .178+.081*k
        a = 2.4*k+rng.uniform(-.57,.57)
        out = X*cos(a)+Y*sin(a)
        end = min(1.,t+rng.uniform(.31,.446))
        spread = r*(1.11-.462*t)*rng.uniform(.786,1.176)
        rows = []
        for u,w in ((0.,.081),(.298,.617),(.664,.466),(1.,.017)):
            q = spine(t*(1.-u)+end*u)+out*(.581*spread*(.1+sin(pi*u)))
            rows.append([q+spread*w*(cos(j*tau/5+a)*X+sin(j*tau/5+a)*Y)
                         for j in range(5)])
        h.stack('shade' if k%3==0 else 'bough',rows,soft=False)
        if k%3!=0:
            h.pin('growth',rows[1][0],rows[-1][0]+out*.156*r,.208*r,5,.008*r)


def _orchard(h):
    rng = Random(9337)
    for x,y,z,height,r,lean in (
            (-3.844,36.829,8.006,2.911,.176,.129),
            (-3.58,37.28,8.017,2.314,.137,.117),
            (1.209,32.27,7.364,1.111,.121,.112),
            (1.976,33.66,6.436,1.474,.136,.203),
            (2.289,39.99,6.224,1.231,.149,.17)):
        _cypress(h,Vector((x,y,z)),height,r,lean,rng)
    # A stone pine on the exposed lower shelf. The growth on its lee side
    # reaches farther than on the windward side.
    for x,y,z,scale in ((.048,31.277,7.536,1.056),(1.653,33.264,5.736,.891)):
        def p(a,b,c):
            return Vector((x+scale*a,y+scale*b,z+scale*c))
        trunk = [p(0,0,-.183),p(.118,-.012,.29),p(.059,.045,.434),p(.249,.082,.791)]
        h.wire('bark',trunk,[scale*v for v in (.068,.054,.043,.013)],6)
        for i in range(8):
            t = i/7
            a = -.39+t*1.381
            b = rng.uniform(-.341,.14)
            c = .676+.239*sin(3.127*t)+rng.uniform(-.118,.103)
            q = p(a,b,c)
            h.wire('bark',[trunk[1+i%2],p(a*.666,b*.52,c-.247),q],
                   [.032*scale,.019*scale,.008*scale],5)
            for k in range(3):
                size = scale*rng.uniform(.108,.203)
                at = q+size*(X*rng.uniform(-.678,1.287)+Y*rng.uniform(-.521,.716)+Z*.243*k)
                h.sphere(('shade','bough','growth')[k],at,size,6,3,(1.573,.78,.511),False)


def build(scene, state='field'):
    """Build only on the matching city. Omit or disable this collection for control."""
    if state not in ('field','control'):
        raise ValueError(f'Unknown loggia state {state!r}')
    required = ('City • Meridian clock','City • Copper domes','City • Stone pines',
                'T0 · Hill · Copperwork and window reveals','T0 · Thrift at the spring')
    if (state=='control' or 'T0 · '+_TITLE in scene.collection.children
            or any(name not in scene.objects for name in required)):
        return dict(state=state, objects=[], triangles=0, lights=0)
    keys = ('cream','ivory','honey','bronze','sand','copper','seam','bark',
            'shale','bluff','chalk','moss','sea')
    m = {key: bpy.data.materials['City • '+key] for key in keys}
    for key,name in (('shade','Blue pine'),('bough','Pine needles'),('growth','New shoots')):
        m[key] = bpy.data.materials['T0 · Hill · '+name]
    group = collection(scene,_TITLE)
    objects = []
    for name,make in (('Clock',_clock), ('Cupola',_cupola), ('Spring walk',_walk),
                      ('Eastern crag',_rocks), ('Cypress grove',_orchard)):
        h = Hull(group,m,'Loggia · '+name)
        make(h)
        objects.append(h.finish())
    return dict(state=state, collection=group.name, objects=[o.name for o in objects],
                faces=sum(len(o.data.polygons) for o in objects),
                triangles=sum(len(o.data.loop_triangles) for o in objects), lights=0)

