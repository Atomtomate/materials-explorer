"""The tidal signal. Exterior armillary, valve and pressure feed in local U,V."""
from math import atan2, cos, sin, tau, pi, sqrt
from mathutils import Vector
from .joinery import Hull, X,Y,Z, FRONT, torus, roundline, arc3, cubic, collection
from .paint import material,finish

PHI = atan2(.98,3.15)
ORIGIN = Vector((-.98,-.25,0.))
U,V = Vector((cos(PHI),sin(PHI),0)),Vector((-sin(PHI),cos(PHI),0))
C = Vector((0,0,2.025))


def cast(col,m,name):
    return Hull(col,m,name,ORIGIN,U,V)


def pedestal(h):
    # The flattened front accepts a gauge at v = -.216. A cast lug carries
    # the overhanging right edge while leaving the louvre below unobstructed.
    def skirt(mat,profile):
        h.stack(mat,[[(r*cos(a),max(-.2138,r*sin(a)),z)
                      for i in range(128) for a in (i*tau/128,)] for z,r in profile])
    skirt('iron',[(1.197,.371),(1.2,.392),(1.212,.394),(1.221,.386)])
    skirt('brass',[(1.219,.383),(1.223,.397),(1.235,.397),(1.24,.386),(1.245,.37)])
    skirt('blue',[(1.244,.368),(1.255,.373),(1.263,.369),(1.275,.348),(1.283,.331),
                  (1.304,.312),(1.343,.281),(1.386,.241),(1.411,.221),(1.438,.202),
                  (1.464,.189),(1.495,.177),(1.524,.176),(1.533,.189)])
    for z,r,t in ((1.205,.395,.0025),(1.232,.399,.0023),(1.249,.372,.0032),
                  (1.268,.363,.0033),(1.477,.185,.0024),(1.508,.178,.0031)):
        skirt('gold',[(z-t,r-.002),(z-.71*t,r+.001),(z+.71*t,r+.001),(z+t,r-.002)])
    h.box('blue',(.18,-.171,1.381),(.249,.086,.324))
    h.box('brass',(.1775,-.206,1.381),(.249,.02,.323))
    h.box('brass',(.204,-.102,1.476),(.168,.147,.059))
    h.box('copper',(.221,-.077,1.337),(.14,.213,.063))
    for k in range(32):
        a = tau*k/32
        if sin(a)<-.54:
            continue
        d = X*cos(a)+Y*sin(a)
        h.pin('brass',.332*d+1.228*Z,.332*d+1.304*Z,.012,8)
        h.pin('gold',.332*d+1.296*Z,.332*d+1.308*Z,.017,6)
        h.pin('iron',.332*d+1.307*Z,.332*d+1.31*Z,.0068,6)
    for k in range(12):
        a = tau*k/12
        if sin(a)<-.42:
            continue
        d = X*cos(a)+Y*sin(a)
        pts = cubic(.333*d+1.28*Z,.257*d+1.354*Z,.185*d+1.411*Z,.174*d+1.52*Z)
        h.wire('brass',pts,.0075)
    # A hand-set sky chart beside the gauges. Each vertex is a tiny cut stud.
    chart = [(-.242,1.30),(-.172,1.328),(-.159,1.35),(-.088,1.37),(-.067,1.405),
             (-.11,1.413),(-.143,1.396),(-.108,1.414),(-.082,1.439),(-.037,1.463)]
    def front(x,z):
        knots = [(1.26,.372),(1.286,.331),(1.34,.283),(1.411,.221),(1.438,.202),(1.464,.189)]
        for (z0,r0),(z1,r1) in zip(knots,knots[1:]):
            if z<=z1:
                r = r0+(z-z0)*(r1-r0)/(z1-z0)
                return -min(.214,sqrt(max(0,r*r-x*x)))-.004
        return -.18
    strand = [Vector((x,front(x,z),z)) for x,z in chart]
    for i,p in enumerate(strand):
        if i:
            h.pin('inlay',strand[i-1],p,.00123,6)
        h.sphere('gold',p,.00475 if i%3==0 else .0027,9,5)
    for i in (0,3,5,8):
        h.rose('inlay',strand[i]-.002*Y,.015,.0038)
    for x,z in ((-.143,1.364),(-.105,1.329),(-.039,1.387),(.018,1.425),(-.056,1.341)):
        h.sphere('gold',(x,front(x,z),z),.0025,8,4)
    for z,t,r,u,mat in (
            (1.527,1.544,.193,.208,'brass'),(1.544,1.554,.215,.215,'gold'),
            (1.554,1.564,.198,.192,'seal'),(1.564,1.581,.182,.171,'brass'),
            (1.581,1.589,.184,.184,'gold'),(1.589,1.602,.166,.133,'blue'),
            (1.602,1.61,.14,.133,'gold'),(1.61,1.624,.104,.089,'brass')):
        h.drum(mat,(0,0),z,t,r,72,u,.002)
    for i in range(36):
        a = tau*i/36
        d = X*cos(a)+Y*sin(a)
        h.pin('gold',.2*d+1.534*Z,.21*d+1.558*Z,.0033,7)


def fittings(h):
    # Flared metal lips follow the outside of the shell. Preserve a clear
    # opening through the collar instead of intersecting it with a solid.
    for sign in (-1,1):
        up = sign*Z
        shape = [(.364,.178),(.367,.178),(.378,.167),(.392,.15),(.408,.142),
                 (.412,.141),(.412,.103),(.401,.103),(.393,.113),(.381,.143),(.364,.17)]
        h.lathe('brass',C,shape,96,up,cap=False,seam=True)
        for z,r,t in ((.364,.177,.0043),(.372,.173,.003),(.401,.149,.0038)):
            h.band('gold',C+up*z,r,t,Z,80,8)
        for i in range(20):
            a = tau*i/20
            d = X*cos(a)+Y*sin(a)
            h.sphere('gold',C+d*.157+up*.386,.0058,9,5)
        h.pin('gold',C+up*.4,C+up*.43,.093,48,.091)
    # The bonnet and the spherical finial are separate turned pieces.
    for a,b,r,u,k in ((2.435,2.459,.137,.135,'brass'),(2.459,2.471,.148,.148,'gold'),
                      (2.471,2.481,.133,.119,'blue'),(2.481,2.493,.126,.118,'brass'),
                      (2.493,2.518,.117,.086,'brass'),(2.518,2.524,.087,.085,'gold'),
                      (2.524,2.542,.061,.041,'blue'),(2.542,2.551,.048,.045,'gold'),
                      (2.551,2.566,.026,.023,'copper')):
        h.drum(k,(0,0),a,b,r,72,u,.0023)
    for i in range(24):
        d = X*cos(i*tau/24)+Y*sin(i*tau/24)
        h.pin('gold',.117*d+2.493*Z,.083*d+2.518*Z,.0028,6)
    h.sphere('brass',(0,0,2.591),.036,24,12)
    h.band('gold',(0,0,2.591),.0366,.0023,Z,36,6)
    h.pin('gold',(0,0,2.62),(0,0,2.647),.008,10,.0015)
    for side in (-1,1):
        d = side*X
        for a,b,r,t,m in ((.412,.427,.054,.062,'brass'),(.427,.436,.066,.066,'gold'),
                          (.436,.443,.057,.057,'seal'),(.443,.463,.059,.059,'blue'),
                          (.463,.476,.066,.062,'gold'),(.476,.496,.057,.052,'brass'),
                          (.496,.509,.047,.047,'gold'),(.509,.515,.027,.02,'iron')):
            h.pin(m,C+a*d,C+b*d,r,44,t,.0019)
        for i in range(20):
            radial = Y*cos(tau*i/20)+Z*sin(tau*i/20)
            h.pin('gold',C+.442*d+.059*radial,C+.464*d+.059*radial,.0022,6)
        h.sphere('brass',C+.515*d,.014,14,7)
        h.band('gold',C+.492*d,.053,.0031,d,36,6)


def cage(h):
    def meridian(a,r,width,depth,marks):
        x,y = cos(a)*X+sin(a)*Y,-sin(a)*X+cos(a)*Y
        # The inset channel takes an engraved stripe and two bright arrises.
        h.lathe('brass',C,[(-width,r-depth),(-width,r+depth),(-width*.73,r+depth+.0015),
                           (width*.73,r+depth+.0015),(width,r+depth),(width,r-depth)],
                144,-y,cap=False,seam=True)
        for side in (-1,1):
            h.band('gold',C+y*width*side,r+depth,.0025,y,144,6)
        h.band('copper',C,r+depth+.0018,.00186,y,144,6)
        if not marks:
            return
        for i in range(96):
            t = i*tau/96
            d = x*cos(t)+Z*sin(t)
            p = C+d*(r+depth+.0018)
            h.pin('blue',p-.82*width*y,p+(.76 if i%4==0 else -.066)*width*y,.0017,6)
            if i%12==6:
                h.sphere('gold',p,.007,10,5)
    meridian(0.,.43,.013,.008,True)
    meridian(.803,.448,.008,.006,True)
    # Only the back half of the small gear passes behind the gem.
    h.wire('gold',torus(C,.418,.06,pi-.06,68,X,Y),.0053,9)
    h.wire('brass',torus(C,.424,.06,pi-.06,68,X,Y),.0028,7)
    for i in range(1,36):
        d = X*cos(i*pi/36)+Y*sin(i*pi/36)
        h.pin('brass',C+.416*d,C+.43*d,.0019,6)
    # A gimbal with a tilted equatorial rim, rising above the star's central facet.
    y = (Y-.227*Z).normalized()
    for r,e,m in ((.42,.0049,'brass'),(.428,.0027,'gold')):
        h.wire(m,torus(C,r,0,tau,144,X,y),e,9,loop=True)
    for i in range(16):
        d = X*cos(i*tau/16)+y*sin(i*tau/16)
        h.sphere('gold',C+.423*d,.0073,9,5)
    for i in (3,5,11,13):
        d = X*cos(i*tau/16)+Z*sin(i*tau/16)
        h.pin('brass',C+d*.411,C+d*.451,.011,10,.008)
        h.sphere('gold',C+d*.453,.0102,12,6)


def valve(h):
    x,y = -.398,-.127
    # Return line from the shoulder to a wheel valve with a visible gland.
    path = [(0.,.019,1.482),(-.222,.019,1.482),(-.282,.019,1.52),
            (-.327,-.035,1.52),(-.376,-.119,1.52),(x,y,1.52)]
    h.wire('copper',roundline(path,.048),.018,16)
    h.pin('gold',(-.184,.019,1.482),(-.208,.019,1.482),.028,14)
    for a,b,r,t,key in (
            (1.197,1.216,.056,.055,'brass'),(1.216,1.232,.057,.05,'gold'),
            (1.232,1.25,.04,.034,'brass'),(1.25,1.474,.018,.018,'copper'),
            (1.262,1.275,.024,.024,'gold'),(1.441,1.454,.025,.025,'brass'),
            (1.459,1.476,.046,.048,'gold'),(1.476,1.549,.038,.039,'brass'),
            (1.549,1.56,.046,.046,'gold'),(1.56,1.586,.03,.021,'brass'),
            (1.586,1.611,.013,.013,'copper'),(1.611,1.634,.021,.017,'gold')):
        h.drum(key,(x,y),a,b,r,28,t,.0022)
    h.sphere('brass',(x,y,1.512),.047,24,10)
    p = Vector((x,y,1.621))
    h.band('brass',p,.057,.0079,Z,48)
    h.band('gold',p+.005*Z,.058,.0021,Z,48,6)
    for i in range(6):
        d = X*cos(tau*i/6)+Y*sin(tau*i/6)
        h.pin('brass',p,p+.056*d,.0041,8)
        h.sphere('copper',p+.056*d,.008,10,5)
    h.drum('brass',(x,y),1.63,1.639,.011,6)
    for i in range(3):
        h.band('gold',(x,y,1.332+i*.021),.019,.00175,Z,24,6)
    # A bent exhaust horn and dark throat.
    elbow = [(x,y,1.512),(-.501,y,1.512),(-.535,y,1.529),(-.546,y,1.556)]
    h.wire('copper',roundline(elbow,.024),.014,14)
    h.pin('brass',(-.426,y,1.512),(-.46,y,1.512),.021,12)
    h.pin('gold',(-.457,y,1.512),(-.467,y,1.512),.024,14)
    d = Vector((-.476,0,.879))
    p = Vector(elbow[-1])
    h.pin('brass',p-.022*d,p,.017,16,.024)
    h.band('gold',p,.024,.0043,d,26)
    h.pin('seal',p,p+.001*d,.018,16)
    h.pin('brass',(x,y-.052,1.509),(x,y-.067,1.509),.024,6)
    h.pin('gold',(x,y-.041,1.509),(x,y-.054,1.509),.032,22)
    h.box('seal',(x,y-.0678,1.509),(.027,.002,.0034))

    # Feed the left union of the gauge at a continuous nine millimetre radius.
    feed = [(.053,-.26,1.264),(-.086,-.26,1.264),(-.086,-.26,1.303),(-.226,-.26,1.303),
            (-.281,-.26,1.298),(-.316,-.259,1.272),(-.316,-.259,1.233)]
    h.wire('copper',roundline(feed,.021),.009,14)
    for u,z in ((.034,1.264),(-.051,1.264),(-.139,1.303),(-.218,1.303)):
        h.pin('gold',(u-.0058,-.26,z),(u+.0058,-.26,z),.013,10)
    h.drum('gold',(-.316,-.259),1.197,1.249,.017,14)
    h.wire('brass',roundline([(.042,-.249,1.293),(.042,-.249,1.471),
                               (-.006,-.249,1.516),(-.043,-.196,1.516),(-.044,-.15,1.516)],.023),.0062,12)
    h.pin('brass',(.042,-.249,1.293),(.042,-.249,1.269),.011,12)
    for z in (1.39,1.431,1.473):
        h.pin('gold',(.042,-.249,z),(.042,-.249,z+.009),.009,10)
    h.pin('brass',(.041,-.252,1.353),(.041,-.18,1.353),.012,8)
    for u in (-.359,.361):
        h.drum('blue',(u,.05),1.196,1.266,.038,18)
        h.drum('gold',(u,.05),1.25,1.266,.042,18)
        h.drum('brass',(u,.05),1.266,1.288,.028,6)
        h.drum('gold',(u,.05),1.288,1.304,.019,16)


def reading_lamp(scene,col,m):
    """Opal work lamp on the pilot feed, with its own rail and brass cage."""
    on = scene.get('tideMood') in ('dawn','night') and bool(scene.get('tidePilot',False))
    m['mantle'] = finish('Warm reading light',(.947,.824,.664),.261,coat=.4,
                         colour=(1.,.559,.165),power=13.7 if on else 0.)
    h = cast(col,m,'Oil reader')
    h.circuit = 'Pilot'
    x,y = -.263,-.333
    p = Vector((x,y,1.383))
    # Stand the brass foot on the exposed oak rim. Join the return at the back.
    for a,b,r,t,key in (
            (1.197,1.214,.041,.046,'brass'),(1.214,1.223,.049,.048,'gold'),
            (1.223,1.269,.032,.031,'blue'),(1.269,1.279,.043,.039,'gold'),
            (1.279,1.305,.026,.03,'brass'),(1.305,1.314,.037,.039,'copper'),
            (1.314,1.331,.037,.057,'brass'),(1.331,1.341,.065,.065,'gold'),
            (1.341,1.348,.056,.049,'brass')):
        h.drum(key,(x,y),a,b,r,36,t,.0011)
    h.pin('copper',(x,y,1.299),(x,-.245,1.299),.0093,12)
    h.pin('gold',(x,-.31,1.299),(x,-.294,1.299),.0137,10)
    h.sphere('mantle',p,.054,48,24)
    h.band('brass',p,.061,.0027,Y,48,8)
    h.band('gold',p,.065,.0024,-X,48,8)
    h.band('gold',p,.06,.0017,(.872,.5,0),48,8)
    h.band('brass',p-.021*Z,.058,.0019,Z,40,7)
    h.pin('brass',p+.054*Z,p+.065*Z,.008,12)
    h.sphere('gold',p+.066*Z,.0051,8,5)
    h.finish()
    return on


def vapour(col,m):
    """Cold droplets condense just beyond the valve. This is a fixed pose."""
    mat,g = material('Valve condensate')
    mat.use_nodes = True
    coord = g.add('TexCoord','Local plume bounds',0).outputs['Generated']
    split = g.add('SeparateXYZ')
    g.link(coord,split.inputs[0])
    x,y,z = g.place(split).outputs
    op = g.op
    flow = g.noise(g.vec('MULTIPLY',coord,(1.24,.944,1.86)),3.05,4.,.604,.541,'Vortices')
    shear = op('MULTIPLY_ADD',z,-.308,.731)
    bend = op('SINE',op('MULTIPLY',z,12.4))
    centre = op('MULTIPLY_ADD',op('SUBTRACT',flow,.5),.624,
                op('MULTIPLY_ADD',bend,-.092,shear))
    radius = op('MULTIPLY_ADD',z,.338,.064)
    dx = op('DIVIDE',op('SUBTRACT',x,centre),radius)
    dy = op('DIVIDE',op('SUBTRACT',y,.5),op('MULTIPLY_ADD',z,.236,.13))
    r2 = op('MULTIPLY_ADD',dx,dx,op('MULTIPLY',dy,dy))
    envelope = op('SUBTRACT',1.,r2,clamp=True)
    split = op('MULTIPLY',op('MULTIPLY',envelope,g.smooth(z,.018,.069)),
               g.smooth(z,.949,.099))
    density = op('MULTIPLY',op('MULTIPLY',split,g.smooth(flow,.368,.64)),29.5)
    scatter = g.add('VolumeScatter')
    scatter.inputs['Color'].default_value = (.994,.996,1.,1.)
    scatter.inputs['Anisotropy'].default_value = .37
    g.link(density,scatter.inputs['Density'])
    g.finish(g.place(scatter),'Volume')
    m['steam'] = mat
    h = cast(col,m,'Rising steam')
    h.box('steam',(-.628,-.127,1.783),(.352,.251,.464))
    h.finish().display_type = 'WIRE'


def build(scene,m,state='field'):
    group = collection(scene,'The tidal instrument')
    for name,draw in (('Enamel stand',pedestal),('Polar mounts',fittings),('Meridians',cage),
                      ('Hydraulic lines',valve)):
        h = cast(group,m,name)
        draw(h)
        h.finish()
    light = reading_lamp(scene,group,m)
    if state=='field':
        vapour(group,m)
    return dict(state=state,readingLamp=light,centre=[-.98,-.25,2.025],axis=list(U),lowerZ=1.197,
                valve=[-.546,-.127,1.556],receiverV=-.216,condensate=state=='field')
