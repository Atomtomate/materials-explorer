"""The fixed part of the study. A twin-star transit recorder, with tape feed."""
from math import cos, sin, tau, pi, sqrt, radians
from random import Random

from .workshop import (UP, RIGHT, FRONT, V, mesh, box, ball, post, rim, wire, many,
                       axial, tilt, grid, section)
from library.trial.window import basis

BASE = V((-315,0,-12))
CENTER = BASE + V((16,339,0))


def dial(p, axis, radius, width, depth, material, edge, divisions=0):
    """Calligraphic scale on the outward cylindrical edge of a brass armilla."""
    n, u, v = basis(axis)
    h, r = width*.5, radius
    axial('Armilla',p,n,[(-h,r-depth+.38),(-h+.38,r-depth),(h-.38,r-depth),
                         (h,r-depth+.38),(h,r-.38),(h-.38,r),(-h+.38,r),(-h,r-.38)],
          material, 192, True)
    if divisions:
        ticks = []
        for i in range(divisions):
            a = i*tau/divisions
            q = p+(r+.06)*(cos(a)*u+sin(a)*v)
            length = (.85 if i%10==0 else .54 if i%5==0 else .26)*width
            ticks.append([q+n*(h-.72), q+n*(h-.72-length)])
        many('Degree cuts',ticks,.31,edge)
        for k in (-1,1):
            rim('Rolled lip',p+n*(h-1)*k,n,r,.43,material,192)


def glass(c, m):
    # A triangulated cut with staggered rows produces prism-like reflections.
    n, levels, radius = 16, 10, 112
    pts, faces = [], []
    for j in range(1,levels):
        angle = pi*j/levels
        for i in range(n):
            a = (i+.5*(j%2))*tau/n
            pts.append(c+V((sin(angle)*cos(a),cos(angle),sin(angle)*sin(a)))*radius)
    pts.extend([c+UP*radius,c-UP*radius])
    for i in range(n):
        k = (i+1)%n
        faces.extend([(len(pts)-2,k,i),(len(pts)-1,i+(levels-2)*n,k+(levels-2)*n)])
        for j in range(levels-2):
            a,b = i+j*n,k+j*n
            if j%2:
                faces.extend([(a,b,a+n),(b,b+n,a+n)])
            else:
                faces.extend([(a,b,b+n),(a,b+n,a+n)])
    mesh('Star glass · cut flint',pts,faces,m['flint'])
    # Two distinct stars, no changes to emissive power between moods.
    def route(t):
        return c+V((-27+86*t,-2+31*t+7*sin(pi*t),30+12*sin(pi*t)))
    wire('Transit', [route(i/54) for i in range(55)], .115, m['dust'])
    for t in (0,1):
        star = route(t)
        ball('Binary',star,5.95,m['star'])
        for n,r in [(UP,14),(RIGHT,23)]:
            wire('Diffraction',[(*(star-n*r),.02),(*star,1),(*(star+n*r),.02)],.27,m['star'])
    for i in range(1,26):
        ball('Minute',route(i/26),.81 if i%5 else 1.23,m['dust'],10)
    rng=Random(344)
    for i in range(173):
        q = V(tuple(rng.uniform(-1,1) for _ in range(3)))
        if q.length < 1:
            ball('Inclusion',c+q*102,rng.uniform(.25,.68),m['dust'],8)


def mount(m):
    c = CENTER
    glass(c,m)
    n = V((-.26,.903,.365)).normalized()
    dial(c,n,163,14,4,m['brass'],m['black'],240)
    dial(c,(.62,.26,.83),153,12,8,m['gold'],m['black'])
    dial(c,(.07,.42,.71),139,3.8,4,m['gold'],m['black'])
    dial(c,(.55,.62,.18),135,2.9,3.8,m['gold'],m['black'])
    dial(c,(.11,.48,-.96),145,2.4,2.6,m['brass'],m['black'])
    # Raised semicircular bearing yoke, split at the top for access to the sphere.
    a = V((-.723,.083,.681)).normalized()
    b = (UP-UP.dot(a)*a).normalized()
    normal = a.cross(b)
    def span(t,r):
        return c+(cos(t)*a+sin(t)*b)*r
    arc=[-.59*pi+i*1.14*pi/104 for i in range(105)]
    for k in (-1,1):
        for r in (142,157):
            wire('Gilt yoke rail',[span(t,r)+k*10*normal for t in arc],1.61,m['gold'])
    rows=[span(t,r)+k*10*normal for t in arc for r,k in [(142,-1),(157,-1),(157,1),(142,1)]]
    sides=[(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j) for i in range(0,len(rows)-4,4) for j in range(4)]
    yoke=mesh('Blue meridian',rows,sides+[(0,1,2,3),tuple(range(len(rows)-4,len(rows)))],m['blue'],True)
    yoke.data.set_sharp_from_angle(angle=radians(40))
    for t in arc[2::8]:
        ball('Flush pin',span(t,149)+normal*10,2.3,m['brass'],14)
    # Horizontal index with turned bearings and locknut.
    d = V((-.873,.214,.567)).normalized()
    wire('Transit axis',[c+V((-103,2,97)),c+V((43,-44,113)),hinge_marker(c)],2.3,m['gold'])
    for sign in (-1,1):
        axis=d*sign
        post('Bearing axle',c+axis*110,c+axis*180,2.6,m['brass'])
        axial('Retaining button',c,axis,[(132,7),(135,10),(139,10),(142,5),(147,5),(150,6)],m['gold'])
    axial('Vernier',c,a,[(116,13),(125,18),(128,25),(151,25),(154,29),(160,29),(163,25),
                         (166,21),(168,13),(171,10),(196,10),(198,8),(214,8)],m['bronze'])
    for z,r,w in [(129,26,4),(150,29,6),(160,25,4),(193,14,4),(201,16,10),(215,9,3)]:
        post('Knurled nut',c+a*z,c+a*(z+w),r,m['brass'],.7)
    for z in range(202,212,2):
        rim('Knurl',c+a*z,a,16,.47,m['gold'],48)
    finial=span(arc[-1],150)
    stem=(finial-c).normalized()
    axial('North cap',finial,stem,[(-12,11),(0,14),(6,13),(9,6),(14,6),(16,11),
          (23,11),(26,4),(30,2)],m['brass'])
    ball('Pole',finial+stem*30,3.6,m['gold'])
    # Outer tracking wire and counterweight.
    hinge=hinge_marker(c)
    wire('Counterpoise arm',[c+V((117,-62,0)),hinge,hinge+V((-15,-60,2))],2.65,m['brass'])
    post('Lock',hinge-8*FRONT,hinge+9*FRONT,9,m['gold'])
    ball('Cap',hinge+10*FRONT,5,m['bronze'])
    axial('Counterweight',hinge,(-15,-60,2),[(50,6),(54,14),(55,18),(77,18),(80,16),(82,5)],m['brass'])


def hinge_marker(c):
    return c+V((143,-78,2))


def casing(m):
    p=BASE
    axial('Spun foot',p,UP,[(0,184),(3,189),(8,189),(11,182),(20,178),(22,176)],m['brass'],160)
    axial('Fired enamel',p,UP,[(18,177),(25,179),(36,177),(74,165),(87,153),
          (93,132),(113,120),(125,118)],m['blue'],160)
    for y,r,t in [(5,189,2.1),(22,179,2),(27,179,1.3),(80,162,1.3),(114,120,2.4),(128,117,1.8)]:
        rim('Trim',p+y*UP,UP,r,t,m['gold'],144)
    # Fine flecks of gold in the glaze and three embossed eight-point stars.
    rng=Random(91)
    flecks=[]
    def surface(a,y):
        radius=177-(y-36)*12/38+.26
        return p+V((sin(a)*radius,y,cos(a)*radius))
    for i in range(187):
        a,y=rng.uniform(-1.45,1.39),rng.uniform(37,73)
        if .195 < a < .81: continue
        flecks.append([(*surface(a,y),rng.uniform(.37,1.8)),
                       (*surface(a+rng.uniform(.004,.012),y+.23),.28)])
    many('Flakes in the glaze',flecks,.36,m['gold'],False,0)
    rays=[]
    for az,h,r in [(-.115,57,14),(-.841,52,9),(.924,48,8)]:
        for i in range(8):
            a=tau*i/8
            length=r if i%2==0 else .58*r
            rays.append([(*surface(az,h),2.15),(*surface(az+cos(a)*length/170,h+length*sin(a)),.03)])
    many('Stars in gold leaf',rays,1.36,m['gold'])
    for i in range(48):
        a=tau*i/48
        axis=V((cos(a),.24,sin(a))).normalized()
        ball('Foot pin',p+axis*186-UP*29,2.6,m['brass'],12)
        if i%2==0:
            post('Seat peg',p+axis*115+UP*100,p+axis*115+UP*105,3,m['gold'])
    axial('Collector',p,UP,[(115,116),(122,120),(133,118),(135,103),(138,103),(139,79),
                            (144,79),(149,68),(161,68),(164,55)],m['brass'],144)
    axial('Throat',p,UP,[(144,62),(157,55),(161,44),(165,42),(169,29),(189,29),(198,21)],m['blue'])
    for h,r,t in [(147,70,2),(158,56,2),(166,43,3),(182,32,1),(189,36,3),(195,34,2),(202,28,2)]:
        post('Seal',p+UP*h,p+UP*(h+t),r,m['gold'],.35)
    post('Spindle',p+UP*175,p+UP*229,18,m['bronze'])
    for a0 in (-.47,-.37):
        forward=V((sin(a0),0,cos(a0)))
        at=lambda u,v:p+forward*u+UP*v
        for y1,y2,r in [(17,34,10),(48,57,8),(105,117,8),(115,179,6),(175,183,12)]:
            size=181 if y1<90 else 153
            post('Sleeve',at(size,y1),at(size,y2),r,m['brass'],1)
        path=[at(181,29),at(181,72)]
        path.extend(at(169+12*cos(i*pi/20),72+12*sin(i*pi/20)) for i in range(1,11))
        path.extend(at(165-12*sin(i*pi/20),96-12*cos(i*pi/20)) for i in range(11))
        path.append(at(153,144))
        wire('Steam line',path,5.2,m['copper'])
    # A bridge from both steam lines to the escapement.
    left = p+V((-76,179,128))
    right= p+V((-39,179,147))
    post('Valve bridge',left,right,8.5,m['olive'])
    for pos in (left,right):
        ball('Cap nut',pos,9.1,m['gold'])
    wire('Feed',[p+V((-62,179,140)),p+V((-59,179,106)),p+V((-32,183,82)),
        p+V((-19,184,30))],6.9,m['bronze'])
    post('Needle',p+V((-68,179,141)),p+V((-67,217,141)),3,m['brass'])
    ball('Setting pin',p+V((-67,218,141)),4.9,m['gold'])
    # Drive wheel on the brass stepped drum.
    axle=p+V((51,167,35))
    post('Escapement housing',axle,axle+FRONT*40,32,m['bronze'],1.2)
    for h,r,t in [(0,33,1.5),(25,34,3),(33,33,2),(40,32,3),(46,23,1),(50,11,1)]:
        rim('Bushing',axle+h*FRONT,FRONT,r,t,m['brass'])
    for i in range(32):
        a=tau*i/32
        d=V((cos(a),sin(a),0))
        post('Tooth',axle+FRONT*45+d*23,axle+FRONT*45+d*29,1.76,m['gold'],.21,12)
        if i%4==0:
            post('Spoke',axle+FRONT*45+d*9,axle+FRONT*45+d*23,1.98,m['brass'])
    axial('Drive screw',axle,FRONT,[(10,11),(44,12),(50,13),(56,10),(62,8),(66,4)],m['gold'])


def tape(m):
    yaw=tilt(28)
    p=BASE+yaw@V((0,0,165))
    def point(x,y,z):
        return p+yaw@V((x,y,z))
    for name,y,z,w,h,d,r,mat in [
        ('Printing head',60,0,102,81,62,12,'bronze'),('Bezel',61,26,99,66,21,8,'brass'),
        ('Throat',60,34,85,47,10,5,'black'),('Die',70,39,73,25,7,3,'gold'),
        ('Ink',70,42,64,16,5,3,'coal')]:
        box(name,point(0,y,z),(w,h,d),m[mat],r).rotation_euler[1]=radians(28)
    for x in (-43,43):
        for y in (36,84):
            ball('Screw',point(x,y,36),2.6,m['gold'],14)
    for x in (-23,0,23):
        post('Clamp',point(x,87,27),point(x,87,38),1.6,m['gold'])
    # Cubic path over the lip and off the front of the desk. A single continuous strip.
    path=[(0,69,44),(0,70,82),(10,1.3,82),(26,1.3,122),
          (43,1.3,154),(84,13,181),(100,-9,204),
          (118,-45,227),(101,-86,234),(92,-133,219)]
    def at(u,t,raise_by=0):
        i=min(2,int(t*3))
        v=3*t-i
        a,b,c,d=[V(s) for s in path[3*i:3*i+4]]
        pos=a*(1-v)**3+b*3*(1-v)**2*v+c*3*(1-v)*v*v+d*v**3
        pos.x+=(u-.5)*61
        pos.y+=raise_by*max(0,1-v if i==2 else 1)
        pos.z+=raise_by*(1 if i==2 else .25)
        return point(*pos)
    grid('Indigo almanac',at,4,125,m['cloth'])
    many('Tape edge',[[at(u,j/125,.36) for j in range(126)] for u in (.042,.958)],.33,m['foil'])
    rng=Random(414)
    for i in range(5):
        nodes=[(rng.uniform(.15,.83),i*.194+.018+j*.022) for j in range(7)]
        strokes=[]
        for a,b in zip(nodes,nodes[1:]):
            strokes.append([at(a[0]+(b[0]-a[0])*k/6,a[1]+(b[1]-a[1])*k/6,.39) for k in range(7)])
        many('Star chart',strokes,.24,m['foil'])
        for u,t in nodes:
            ball('Glyph',at(u,t,.37),rng.uniform(.63,1.32),m['foil'],10)
    many('Typeset',[[at(u,j/100,.36),at(u+w,j/100,.36)] for j in range(1,100)
         for u,w in ((.048,.033),(.952,-.033))],.25,m['foil'])
    for j in range(120):
        ball('Star print',at(rng.uniform(.088,.932),rng.uniform(.015,.864),.42),
             rng.uniform(.12,.48),m['foil'],6)


def build(m):
    with section('01 · Cobalt press'):
        casing(m)
        tape(m)
    with section('02 · Star glass'):
        mount(m)
