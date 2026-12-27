"""The west arch, an occupied bunk and a shawl on the armchair."""
from math import cos,sin,pi,tau
from random import Random
from .workshop import (UP,RIGHT,FRONT,V,many,rim,axial,box,grid,solid,post,wire,tilt)
from .room import lantern


def alcove(m):
    # Return planes fade into a second room. Cut the back wall to the arch
    # rather than projecting a luminous portal behind the instrument.
    box('Floor',(0,-752,-1884),(7700,34,7400),m['oak'])
    box('West floor',(-2100,-666,-4141),(1780,47,1900),m['oak'])
    box('Spine',(-564,595,-3280),(2112,2870,144),m['wall'])
    box('Night wall',(-2523,595,-3280),(905,2870,144),m['wall'])
    box('Port return',(-2490,520,-1700),(140,3200,4400),m['navy'])
    x0=-1881
    z0=-3161
    r=230
    y0=132
    for radius,t,mat in [(r+19,39,'navy'),(r-16,5,'olive'),(r+51,5,'navy')]:
        path=[(x0-radius,-740,z0)]+[(x0-radius*cos(i*pi/46),y0+radius*sin(i*pi/46),z0)
            for i in range(47)]+[(x0+radius,-740,z0)]
        wire('West arch',path,t,m[mat])

    grid('Fan vault',lambda u,v:(x0-(r+27)*cos(pi*u),y0+(r+27)*sin(pi*u)+1780*v,z0-36),42,4,m['wall'])
    # A rib curves up to the roof just beyond the books. From the fixed
    # camera its gilded edge crosses the direct light above the star glass.
    def rib(a,r,offset=0):
        return V((-588-r*cos(a),118+r*sin(a),z0+offset))
    for radius,offset,w,key in [(1043,0,43,'navy'),(1021,34,4,'olive'),
                                (1056,39,2.4,'brass'),(1104,3,7,'navy')]:
        curve=[rib(0,radius,offset)-UP*870]
        curve.extend(rib(i*pi/96,radius,offset) for i in range(97))
        wire('Celestial vault',curve,w,m[key])
    for i in range(28):
        p=rib(.01+i*.112,1041,41)
        post('Peg in the barrel',p-FRONT*4,p+FRONT*4,7,m['brass'],2,12)
    for j in range(5):
        d=z0+920*j
        pts=[(-2200*cos(t),167+2100*sin(t),d) for t in (i*pi/82 for i in range(61))]
        wire('West moulding',pts,51,m['navy'])
        wire('Fillet',[V(p)+FRONT*46 for p in pts],5,m['olive'])
    for x in (-1413,-1281,-811,-706,-534,452,542):
        box('Pilaster',(x,150,-3133),(68,1810,121),m['navy'],16)
        wire('Incised line',[(x,-642,-3068),(x,990,-3068)],3.6,m['olive'])
    box('Gable',(-2245,210,-4630),(1980,1960,160),m['navy'])
    for x in range(-2777,-1400,78):
        wire('Gable panels',[(x,-590,-4527),(x,519,-4527)],3,m['oak'])
    # An unmade bunk seen between two drawn curtains.
    p=V((-2457,-496,-4167))
    box('Bunk',p,(469,113,698),m['oak'],15)
    for dx in (-201,201):
        for dz in (-331,331):
            post('Leg',p+V((dx,-156,dz)),p+V((dx,-32,dz)),17,m['olive'])
    box('Bedding',p+UP*87,(457,106,661),m['cloth'],43)
    def quilt(u,v):
        hang=max(0,(v-.77)*4.347826)
        return p+V(((u-.5)*482,158+19*cos(18*u+3*v)+11*sin(35*u+16*v)-139*hang**1.5,
                   -354+min(v/.77,1)*715+hang*(19+8*cos(34*u+6*v))))
    grid('Rumpled linen',quilt,72,48,m['vellum'])
    for side in (-1,1):
        wire('Blanket seam',[quilt(i/99,.91+side*.021)+FRONT*4 for i in range(100)],2.3,m['gold'])
    box('Pillow',p+V((-18,175,-203)),(267,101,211),m['vellum'],48).rotation_euler[2]=.161
    for side in (-1,1):
        def curtain(u,v):
            x=x0+side*(98+50*sin(pi*v)+74*u-58*max(0,(v-.61)*2.56)+6*cos(9*u+13*v))
            return V((x,-648+971*v+11*cos(22*u),z0-12+23*sin(18*u+v*1.61)+14*sin(pi*v)))
        grid('Bed curtains',curtain,48,32,m['cloth'])
        for crease in (.057,.39,.755):
            wire('Thread',[curtain(crease,j/61)+FRONT*1.1 for j in range(62)],1.44,m['olive'])
        for t in (.292,.303,.314):
            wire('Curtain tie',[curtain(i/20,t)+FRONT*26 for i in range(21)],4,m['brass'])
        wire('Silk border',[curtain(.02,j/40) for j in range(41)],2.1,m['gold'])
    box('Wall shelf',(-2122,-168,-4130),(136,24,142),m['oak'],7)
    for xx in (-2169,-2075):
        post('Bracket',(xx,-258,-4225),(xx,-184,-4071),6,m['bronze'])
    lantern(m,V((-2136,-152,-4125)),.98)
    for j in range(5):
        wire('Step nosing',[(x,-636,-3686+j*132) for x in (-2221,-1378)],5,m['brass'])


def shawl(m):
    p=V((518,-735,-2041))
    angle=tilt(-17)
    def at(u,v):
        drape=max(0,(v-.52)/.48)
        fringe=sin(21*u+v)
        bend=cos(17.2*u-v*.72)
        x=-311+197*u+11*sin(8*v)
        y=694-39*((x+205)/106)**2-109*drape**1.15+11*bend+5*fringe
        z=-22+314*min(v/.57,1.0)+drape*37+13*fringe+6*cos(16*u)
        return p+angle@V((x,y,z))
    grid('Travel rug',at,61,65,m['cloth'])
    for v in (.914,.947):
        wire('Gilt braid',[at(i/90,v)+FRONT*1.7 for i in range(91)],2,m['gold'])
    many('Tassels',[[at(i/35,1),at(i/35,1)+V((4*sin(i),-51+6*sin(4*i),3))] for i in range(36)],2.46,m['vellum'])
    for u,v in ((.27,.811),(.72,.76),(.533,.891)):
        strokes=[]
        for i in range(8):
            a=pi*i/4
            r=1 if i%2==0 else .7
            strokes.append([(*(at(u+r*cos(a)*j*.012,v+r*sin(a)*j*.0094)+FRONT*2.7),1.24-j*.117) for j in range(11)])
        many('Star in silk',strokes,2.03,m['gold'])


def ivy(m,root):
    """Ivy climbing over the cornice. Each heart-shaped blade is folded down
    the midrib. Copper, olive and lime faces turn to the morning light."""
    rng=Random(72)
    axial('Planter',root,UP,[(0,67),(116,86),(122,97),(139,97),(139,87),(120,80)],m['blue'])
    rim('Rim',root+UP*134,UP,95,5,m['gold'])
    lime=solid('Leaf edge',(.267,.312,.042),0,.41)
    olive=solid('New growth',(.094,.196,.035),0,.52)
    ochre=solid('Autumn',(.277,.134,.029),0,.63)
    rim_light=[]
    ribs=[]
    for i in range(23):
        angle=tau*i/23
        dx=V((cos(angle),0,sin(angle)))
        d=rng.uniform(153,211)
        fall=rng.uniform(110,312) if dx.z<.25 else rng.uniform(259,735)
        length=max(8,int(fall/44))
        line=[]
        for j in range(length+1):
            t=j/length
            p=root+UP*(116+132*sin(t*pi/1.26)-fall*t**2)+dx*d*sin(t*1.82)+RIGHT*14*sin(t*10+i)
            line.append(p)
            if j<2:continue
            w=rng.uniform(18,31)*(1-.18*t)
            side=1 if (i+j)%2 else -1
            aim=V((side*rng.uniform(.39,1),rng.uniform(-1.1,.369),rng.uniform(-.42,1.02))).normalized()
            cross=aim.cross(FRONT).normalized()
            fold=rng.uniform(.041,.39)
            def blade(u,v):
                across=2*v-1
                width=sin(pi*u)**.556*(1.79-1.56*u)*w
                point=p+aim*w*(.12+u*2.83)-UP*w*u**2*1.09
                point+=width*across*cross-aim*(5+14*abs(across))*max(0,1-u*2.7)
                point+=FRONT*(width*(fold-.384*abs(across))+.82*w*u**2)
                return point
            mat=rng.choice([m['jade'],m['jade'],m['jade'],olive,lime if rng.random()>.13 else ochre])
            grid('Ivy',blade,16,8,mat)
            edge=float(1 if aim.x>0 else 0)
            rim_light.append([(*(blade(k/11,edge)+FRONT*.11),sin(pi*k/11)**.66+.11) for k in range(12)])
            ribs.append([(*(blade(k/8,.5)+FRONT*.39),1.37-.165*k) for k in range(9)])
        wire('Tendril',line,2.38,m['jade'])
    many('Ivy veins',ribs,.674,lime,False,1)
    many('Ivy rim',rim_light,1.31,lime,False,1)


def trunk(m):
    # A low travel case, its handle folded away under the tabletop horizon.
    p=V((-296,-328,-1427))
    angle=tilt(-14)
    def at(x,y,z):
        return p+angle@V((x,y,z))
    def part(label,x,y,z,w,h,d,r,finish):
        o=box(label,at(x,y,z),(w,h,d),m[finish],r)
        o.rotation_euler=angle.to_euler()
    part('Travel trunk',0,-147,0,374,520,239,14,'oak')
    part('Trunk lid',0,141,0,378,52,244,10,'leather')
    part('Trunk lip',0,116,0,380,4,247,1,'olive')
    for s in (-1,1):
        for t in (-1,1):
            part('Brass end cap',s*169,159,t*108,41,21,32,5,'brass')
        part('Trunk strap',s*112,167,0,32,8,239,3,'leather')
        part('Trunk strap',s*112,82,121,32,167,8,2,'leather')
        part('Hasp',s*112,109,128,26,52,8,2,'olive')
        part('Catch',s*112,101,134,16,16,6,2,'brass')
        post('Handle pin',at(s*54,163,9),at(s*54,181,9),8,m['brass'],2,16)
    post('Trunk handle',at(-55,181,9),at(55,181,9),8,m['leather'],1,24)


def porcelain(m,p):
    """Three sprigs of blue underglaze, painted against the turned body."""
    indigo=solid('Bluebell',(.015,.042,.193),.026,.321,.28)
    def pt(x,y):
        if y<55:r=26+(y-41)*6/14
        elif y<73:r=32+(y-55)*5/18
        else:r=37+(y-73)*3/7
        a=x/35-.26
        return p+V(((r+.138)*sin(a),y,(r+.138)*cos(a)))
    stems=[]
    for j,(sx,sy,ex,ey) in enumerate([(-38,53,4,71),(-8,45,24,69),(21,43,48,65)]):
        def branch(t):
            return sx+(ex-sx)*t,sy+(ey-sy)*t+2.42*sin(t*pi*1.54)
        stems.append([(*pt(*branch(k/25)),1.28-k*.036) for k in range(26)])
        for k in range(5):
            x,y=branch(.18+.144*k)
            flip=(-1)**(j+k)
            tx=x+3.1-4.1*flip
            ty=y+1.6+4.4*flip
            stems.append([(*pt(x,y),.6),(*pt((x+tx)/2,(y+ty)/2),1.69),(*pt(tx,ty),.11)])
        x,y=branch(1)
        for k in range(7):
            a=k*tau/7+j*3
            def petal(d):return pt(x+d*cos(a),y+d*sin(a))
            stems.append([(*petal(0),.44),(*petal(2.4),1.42),(*petal(4.5),.09)])
    many('Delphinium transfer',stems,.648,indigo,False,1)
    for y,r,t in [(76.4,38.67,.234),(77.5,39.06,.27),(40.8,25.96,.29)]:
        rim('Cobalt band',p+y*UP,UP,r,t,indigo)
