"""The celestial water gate, its lights and the scale of the reach."""
from math import sin, cos, pi, tau, radians
from random import Random
import bpy
from mathutils import Vector
from .paint import finish, material
from .joinery import Hull, X,Y,Z,FRONT, arc3, torus, collection, cubic

TOWERS = {
    'Near': ((34.5,123.,10.5), (56.,112.,6.2), (1.,.51,.128), 1170000., 12.5),
    'Far': ((68.4,194.,11.5), (39.,169.,7.75), (.238,.62,1.), 365000., 13.1),
}
GATE = ((14.86,62.76,7.77),(20.3,49.,1.02),(.342,.694,1.),64000.,12.8)
BUOYS = ((7.4,12.4),(14.5,32.4),(22.3,56.6))
ROD = (2.12,3.98)
T = tau


def live(s,key):
    return s.get('tideMood') in ('dawn','night') and bool(s['tide'+key])


def optic(col,m,key,s,settings):
    """Spherical bull's eye and a spot on the exit side of its Fresnel housing."""
    pupil,target,colour,watts,spread = settings
    pupil = Vector(pupil)
    aim = (Vector(target)-pupil).normalized()
    m[key] = finish(key+' · lantern core',(.771,.639,.392),.214,
                    power=42 if live(s,key) else 0.,colour=colour)
    h = Hull(col,m,key+' · Lantern',origin=pupil,circuit=key)
    r = .271 if key=='Beam' else .439
    h.sphere(key,(0,0,0),r,24,12)
    # The look-out windows around the lens are open on the beam side.
    for sign in (-1,1):
        for h0,w,design in ((1.12,1.51,'brass'),(1.34,1.52,'gold'),(1.5,1.18,'blue')):
            h.drum(design,(0,0),r*(sign*h0-.095),r*(sign*h0+.095),r*w,28)
    for i in range(8):
        v = Vector((cos(T*i/8),sin(T*i/8),0))
        if v.dot(aim)<.72:
            h.pin('gold',r*(1.32*v-1.11*Z),r*(1.32*v+1.11*Z),r*.066,6)
    for z in (-.68,0,.68):
        h.band('brass',(0,0,r*z),r*1.275,.038*r,steps=24,sides=5)
    h.finish()
    data = bpy.data.lights.new('T0 · '+key+' · Directional throw','SPOT')
    data.color,data.energy,data.spot_size = colour,watts if live(s,key) else 0.,radians(spread)
    data.spot_blend,data.shadow_soft_size = .432,r*.25
    obj = bpy.data.objects.new(data.name,data)
    col.objects.link(obj)
    obj.location = pupil+aim*(1.56*r)
    obj.rotation_euler = aim.to_track_quat('-Z','Y').to_euler()
    obj['tideCircuit'] = key
    return dict(pupil=list(pupil),axis=list(aim),degrees=spread,watts=data.energy,
                colour=colour,exit=list(obj.location),emission=42 if live(s,key) else 0.)


def pier(h,x,carved=False):
    xy = (x,65)
    h.lathe('ivory',(*xy,0),[(-.41,2.18),(.43,2.18),(3.44,1.878),(9.46,1.72),
                             (10.02,1.694),(12.47,1.48),(13.1,1.32)],16,soft=False)
    for z,e,r,t,m in ((-.4,1.09,2.38,2.2,'shale'),(.83,1.19,2.37,2.26,'stone'),
                      (1.19,1.34,2.25,2.21,'brass'),(2.84,3.18,2.05,2.05,'ivory'),
                      (3.17,3.46,2.09,1.95,'gold'),(8.76,9.21,1.98,2.05,'shale'),
                      (9.21,9.38,2.17,2.17,'gold'),(9.38,9.76,1.97,1.85,'ivory'),
                      (11.02,11.38,1.735,1.796,'ivory'),(11.38,11.5,1.84,1.79,'gold'),
                      (12.52,12.86,1.559,1.756,'shale'),(12.86,13.07,1.76,1.76,'gold'),
                      (13.07,13.37,1.51,1.37,'ivory'),(13.37,13.69,1.31,1.21,'turquoise'),
                      (13.69,14.61,1.03,1.03,'ivory'),(14.55,14.69,1.26,1.26,'gold'),
                      (14.69,14.94,1.18,.92,'turquoise'),(14.93,15.17,.92,.6,'turquoise'),
                      (15.17,15.37,.596,.29,'gold')):
        h.drum(m,xy,z,e,r,16,t)
    for i in range(10):
        a = T*i/10
        u,v = Vector((cos(a),sin(a),0)),Vector((-sin(a),cos(a),0))
        p = Vector((x,65,0))
        h.box('seal',p+1.6*u+10.41*Z,(.105,.368,1.17),u,v)
        h.sphere('seal',p+1.598*u+10.99*Z,.188,8,4,scale=(.91,.91,1.5))
        h.box('blue',p+1.017*u+14.076*Z,(.149,.331,.651),u,v)
        h.pin('ivory',p+1.767*u+9.65*Z,p+1.767*u+12.61*Z,.109,8,.074)
        h.pin('gold',p+1.767*u+12.6*Z,p+1.767*u+13.22*Z,.151,8,.021)
        h.pin('ivory',p+2.01*u+.22*Z,p+1.775*u+8.87*Z,.27,8,.173)
        h.pin('gold',p+2.02*u+3.46*Z,p+1.79*u+8.86*Z,.061,6)
    for dx in (-1.507,1.507):
        xx,yy = x+dx,64.167
        h.pin('ivory',(xx,yy,7.37),(xx,yy,11.96),.411,12,.323)
        h.pin('gold',(xx,yy,11.57),(xx,yy,11.81),.423,12)
        h.pin('turquoise',(xx,yy,11.81),(xx,yy,12.41),.41,12,.116)
        h.pin('gold',(xx,yy,12.39),(xx,yy,13.04),.101,8,.01)
    h.pin('gold',(x,65,15.19),(x,65,18.99),.106,10,.038)
    h.sphere('brass',(x,65,16.584),.426,16)
    h.sphere('gold',(x,65,17.955),.167,12)
    h.band('gold',(x,65,16.584),.94,.087,Y,32)
    h.band('brass',(x,65,16.584),.713,.044,(.411,1.,.65),32)
    h.pin('gold',(x-1.13,65,16.584),(x+1.13,65,16.584),.063)
    # An enamelled banner on two spar caps, low enough to read through the spray.
    y = 62.76
    h.plate('azure' if carved else 'flag',[(x-1.177,3.697),(x,4.52),(x+1.177,3.697),(x+1.177,11.48),(x-1.177,11.48)],y,y+.08)
    for side in (-1,1):
        h.pin('gold',(x+side*1.137,y-.015,3.69),(x+side*1.137,y-.015,11.5),.041)
        h.pin('inlay',(x+side*1.064,y-.02,3.82),(x+side*1.064,y-.02,11.5),.023)
        h.pin('gold',(x,y-.02,4.52),(x+1.163*side,y-.02,3.72),.06)
        h.sphere('brass',(x+1.43*side,y-.022,11.456),.158)
    h.pin('gold',(x-1.39,y,11.456),(x+1.39,y,11.456),.09)
    h.rose('inlay',(x,y-.088,8.231),1.01,.167)
    for r in (.64,.776):
        h.band('inlay',(x,y-.041,8.231),r,.022,Y,36,6)
    for side in (-1,1):
        h.pin('inlay',(x,y-.085,8.23),(x,y-.085,8.23+2.164*side),.093,6,.007)
        for z in (.86,1.18):
            h.sphere('gold',(x,y-.09,8.23+2.16*z*side),.09,8,4)
    h.wire('ivory',arc3((x,62.713,4.045),1.42,.02,pi-.02),.114)
    h.wire('gold',arc3((x,62.643,4.045),1.242,.01,pi-.01),.089)
    h.rose('gold',(x,62.58,4.04),.346,.121)
    if carved:
        from .transit import face
        face(h,x)


def clapper(h):
    p = Vector((21.5,63.993,10.05))
    h.sphere('brass',p,.846,32,14)
    h.band('gold',p,.852,.046,(0,.24,1))
    h.band('brass',p,1.134,.063,Y)
    h.band('gold',p,2.015,.083,(.156,.267,1.),64)
    h.pin('gold',p-Z*1.771,p+Z*1.936,.071)
    for sign in (-1,1):
        h.sphere('gold',p+sign*Z*1.26,.171)
        h.pin('gold',p+sign*Z*1.31,p+sign*Z*1.91,.209,12,.019)
    h.rose('inlay',p-.855*Y,.469,.074)
    return p


def rings(h):
    centre = Vector((21.5,64.41,4.37))
    globe = clapper(h)
    for hand in (-1.,1.):
        def p(a,d=0.,y=0.,radius=8.24):
            t = radians(a)
            return centre+Vector(((radius+d)*hand*cos(t),y,(11.97+(1.13 if hand<0 else -.78)+d)*sin(t)))
        sweep = 79 if hand<0 else 81
        for base,stop,wide,thick,r in ((-20,sweep,.928,.948,8.27),(-14,62,.412,.58,7.0)):
            def bar(t,u,v):
                return p(t,u,v,r)
            for i in range(base,stop,4):
                j = min(i+4,stop)
                def ring(t):
                    w,depth = wide*.5,thick*.5
                    return [bar(t,d,z) for d,z in ((-w,-depth),(w,-depth),(w,depth),(-w,depth))]
                h.stack('ivory' if ((i-base)//4)%6 else 'gold',
                        [ring(i),ring(j-.087)][::int(hand)],soft=False)
            for edge in (-1,1):
                for face in (-1,1):
                    h.wire('brass',[bar(j,edge*wide/2,face*thick/2)
                                    for j in range(base,stop+1)],wide*.116,8)
            for t in range(1,stop,3):
                h.pin('gold',bar(t,-wide*.52,0),bar(t,-wide*(1.28 if t%12==1 else .882),0),wide*.048,7)
                h.sphere('blue',bar(t,0,-.496*thick),wide*.094,8,5)
            for t in range(2,stop,12):
                h.pin('gold',bar(t,0,-.715*thick),bar(t,0,.71*thick),wide*.134,10)
        h.wire('gold',[p(i,-2.36) for i in range(-19,66)],.123,9)
        for a,b in ((4,10),(19,13),(27,33),(40,34),(49,55),(61,56)):
            q = p(a,-.42)
            t = p(b,-2.36)
            h.pin('brass',q,t,.086,8)
            h.sphere('gold',t,.2,10,5)
        for t in (31,60):
            q = p(t,-.42)
            target = globe+hand*1.711*X
            cable = cubic(q,q.lerp(target,.36)-.217*Z,q.lerp(target,.7)-.223*Z,target,16)
            h.wire('brass',cable,.073,8)
            h.sphere('gold',cable[4],.284)
        h.pin('gold',globe+1.52*hand*X,globe+2.32*hand*X,.181,10,.039)


def lighthouse(h,k,carved=False):
    x,y,z = TOWERS[k][0]
    xy = x,y
    rng = Random(839 if k=='Near' else 631)
    for i in range(34):
        a,b = rng.uniform(0,tau),rng.random()**.59
        h.sphere('shale' if i%4==0 else 'stone',(x+cos(a)*b*4.77,y+sin(a)*b*3.1,-.38),
                 rng.uniform(1.05,1.97),7,4,(1.,.884,1.35-b*.7),False)
    h.drum('shale',xy,-.32,1.729,2.25,18,1.76)
    h.drum('ivory',xy,1.729,z-.959,1.42,28,.771)
    if carved:
        from .transit import daymark,rocks
        daymark(h,xy,z)
        rocks(h,xy,z,84 if k=='Near' else 569)
    for i in range(0 if carved else 4):
        t = i*.25
        z1 = 1.729+t*(z-.959-1.729)
        z2 = z1+(z-.959-1.729)*.25
        h.drum('blue' if i%2 else 'ivory',xy,z1,z2,1.45-.647*t,28,1.45-.647*(t+.25))
    for height,radius,t,m in ((1.711,1.849,.128,'gold'),(2.121,1.546,.167,'stone'),
                               (z-1.34,.961,.227,'shale'),(z-1.115,1.148,.163,'gold'),
                               (z-.98,1.18,.21,'ivory'),(z-.79,1.23,.102,'gold'),
                               (z+.68,.822,.14,'brass')):
        h.drum(m,xy,height,height+t,radius,24)
    h.drum('turquoise',xy,z+.82,z+1.566,.929,24,.135)
    h.pin('gold',(x,y,z+1.49),(x,y,z+2.158),.109,10,.015)
    h.sphere('gold',(x,y,z+1.61),.155,12,6)
    for j in range(12):
        d = Vector((cos(T*j/12),sin(T*j/12),0))
        c = Vector((x,y,z))
        h.pin('gold',c-.74*Z+1.146*d,c-.296*Z+1.146*d,.03,6)
        h.pin('brass',c-.99*Z+1.098*d,c-1.771*Z+.731*d,.077,6)
    h.band('brass',(x,y,z-.296),1.146,.053,steps=24,sides=6)
    h.box('seal',(x,y-1.355,2.627),(.723,.183,1.66))
    for j in range(0 if carved else 3):
        h.box('blue',(x,y-1.25+.177*j,4.244+1.618*j),(.322,.207,.623))


def float_lantern(h,x,y):
    # The clear chimney remains in daylight. The physical core loses its emission.
    xy = (x,y)
    h.lathe('iron',(x,y,0),[(-.41,.148),(-.21,.467),(.047,.496),(.114,.466),(.22,.417)],32)
    for a,b,r,u,m in (
            (.143,.224,.516,.516,'gold'),(.224,.368,.461,.383,'blue'),
            (.368,.483,.383,.339,'white'),(.483,.706,.339,.237,'blue'),
            (.706,.761,.238,.198,'white'),(.751,.81,.207,.204,'brass'),
            (.81,.845,.282,.299,'gold'),(.845,.885,.277,.222,'iron'),
            (.885,.936,.228,.226,'brass'),(1.416,1.474,.261,.289,'gold'),
            (1.474,1.622,.277,.08,'brass'),(1.622,1.65,.093,.092,'gold')):
        h.drum(m,xy,a,b,r,32,u)
    h.sphere('Lit floats',(x,y,1.177),.113,16,8,(1,1,1.855))
    h.lathe('glass',(x,y,0),[(.926,.196),(.987,.21),(1.36,.21),(1.436,.191),
                             (1.437,.184),(1.36,.203),(.987,.203),(.926,.189)],32,seam=True)
    for j in range(6):
        d = Vector((cos(T*j/6),sin(T*j/6),0))
        u = Vector((x,y,0))
        h.pin('gold',u+.221*d+.892*Z,u+.221*d+1.45*Z,.013,6)
        h.pin('brass',u+.467*d+.218*Z,u+.232*d+.782*Z,.021,7)
        h.sphere('gold',u+.397*d+.399*Z,.029,7,5)
    h.band('gold',(x,y,1.721),.085,.024,Y,14,6)
    h.band('gold',(x,y,1.184),.212,.009,Z,30,6)
    h.band('iron',(x,y,.073),.493,.03,Z,30,6)
    h.sphere('brass',(x,y,1.825),.032,8,5)


def rule(h):
    x,y = ROD
    for z,b,r,w,key in (
            (-.394,-.323,.166,.169,'stone'),(-.323,-.269,.139,.129,'gold'),
            (-.269,-.241,.111,.111,'iron'),(-.241,1.461,.047,.044,'brass'),
            (1.451,1.467,.076,.076,'gold'),(1.467,1.507,.062,.047,'blue'),
            (1.506,1.536,.047,.031,'gold')):
        h.drum(key,ROD,z,b,r,24,w)
    h.sphere('gold',(x,y,1.569),.048,20,10)
    h.pin('gold',(x,y,1.592),(x,y,1.646),.018,10,.004)
    for i in range(12):
        z = -.204+.15*i
        h.drum('white' if i%2 else 'blue',ROD,z,z+.146,.048,20)
        h.drum('gold',ROD,z-.008,z+.008,.075,24)
        h.drum('iron',ROD,z-.018,z-.008,.061,24)
        for j in range(1,5):
            h.box('gold',(x-.011,y-.048,z+.03*j),(.043 if j%2 else .025,.014,.006))
    for side in (-1,1):
        h.pin('gold',(x+.052*side,y,-.211),(x+.052*side,y,1.46),.006,6)


def outer_air(col,m):
    """Thin marine aerosol behind the sea-smoke banks. No localised fog bank."""
    mat,g = material('Outer air')
    scatter = g.add('VolumeScatter')
    pos = g.add('NewGeometry','Sea level',0).outputs['Position']
    z = g.vec('DOT_PRODUCT',pos,(0.,0.,1.))
    density = g.op('MULTIPLY',g.smooth(z,42.,13.),.0022)
    g.link(density,scatter.inputs['Density'])
    scatter.inputs['Anisotropy'].default_value = .37
    scatter.inputs['Color'].default_value = (.78,.903,1.,1.)
    g.finish(g.place(scatter),'Volume')
    m['marine'] = mat
    h = Hull(col,m,'Air beyond the gate')
    h.box('marine',(0,184.,30.06),(380.,159.,60.))
    obj = h.finish()
    obj.display_type = 'WIRE'


def build(s,m,state='field',*,carved=False,heralds=False,sight=False):
    group = collection(s,'Gate and shipping channel')
    h = Hull(group,m,'Water towers',circuit='Beam' if heralds else None)
    if carved:
        from . import transit
        transit.paints(m)
    if heralds:
        assert carved
        from . import roses
        panels=roses.plates(s,m)
    pier(h,12.2,carved)
    pier(h,30.8,carved)
    owner=h.finish()
    design=roses.audit(owner,panels) if heralds else None
    h = Hull(group,m,'Celestial gate')
    bore=None
    if carved:
        bore=transit.rings(h,sight=sight)
    else:
        rings(h)
    h.pin('gold',(13.6,64.,7.21),(14.86,62.76,7.21),.139)
    h.pin('brass',(14.86,62.76,7.06),(14.86,62.76,7.339),.367)
    h.pin('copper',(13.623,64.,5.857),(14.86,62.76,7.218),.09)
    h.finish()
    lights = {'Beam':optic(group,m,'Beam',s,GATE)}
    for k in TOWERS:
        h = Hull(group,m,k+' · Tower on the rocks')
        lighthouse(h,k,carved)
        h.finish()
        lights[k] = optic(group,m,k,s,TOWERS[k])
    m['Lit floats'] = finish('Buoy mantle',(.964,.683,.304),.19,
                             power=17 if live(s,'Buoys') else 0., colour=(1.,.416,.059))
    h = Hull(group,m,'Mooring lights',circuit='Buoys')
    for xy in BUOYS:
        float_lantern(h,*xy)
    h.finish()
    h = Hull(group,m,'Tide staff')
    rule(h)
    h.finish()
    if state=='field':
        outer_air(group,m)
    return dict(state=state,lights=lights,buoys=BUOYS,rod=ROD,carved=carved,
                **({'compass':design} if design else {}),
                **({'sight':bore} if bore else {}),
                outerAirPerM=.0022 if state=='field' else 0.,aperture=[21.5,65.,7.4])
