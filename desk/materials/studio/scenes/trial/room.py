"""Observatory shell, a fitted bookcase and the reader's chair."""
from math import sin, cos, pi, tau, sqrt, radians
from random import Random
from .workshop import (UP, RIGHT, FRONT, V, rim, box, wire, many, mesh, grid, solid, ball,
                       post, tilt, axial, section)

# A faceted barrel vault, tangent to a half-height wall. The opening faces east.
DIRECTION=V((1,0,1.4)).normalized()
INWARD=V((-1.4,0,1)).normalized()
SILL=V((523,-148,-3115))
SPRING=480
RADIUS=1710


def bay(distance, y, depth=0):
    p=SILL+DIRECTION*distance
    a=max(0,y-SPRING)/RADIUS
    return (p+UP*(min(y,SPRING)+RADIUS*sin(a)-SILL.y)
            +INWARD*((1-cos(a))*RADIUS+depth))


def window(m):
    # All braces and frame webs cast real shadows onto the atlas and floor.
    for i,x in enumerate((0,622,1150,1590,2020,2550,3140,3850)):
        radius=71 if not i else 24 if i%2 else 32
        point=lambda y,d=0,w=0:bay(x+w,y,d)
        steps=list(range(-180,3500,40))
        def loop(offset,k):
            return [point(y,offset,k) for y in steps]
        rows=[point(y,radius*d,radius*w) for y in steps for d,w in [(-1,-1),(-1,1),(1,1),(1,-1)]]
        sides=[(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j)
               for i in range(0,len(rows)-4,4) for j in range(4)]
        rib=mesh('Vault rib',rows,sides,m['navy'],True)
        rib.data.set_sharp_from_angle(angle=radians(30))
        for sign in (-1,1):
            wire('Astragal',loop(radius,radius*sign),3.7,m['olive'])
            if not i:
                wire('Inner bead',loop(radius,sign*radius*.82),2.1,m['brass'])
        for y in range(-65,1720,108 if not i else 275):
            for k in ((-38,38) if not i else (0,)):
                ball('Rivet',point(y,radius+2,k),9.2 if not i else 6.2,m['brass'],12)
    # Inner sills sit just above the curved skirting, with narrow gilded edges.
    for name,y,d,h,w,mat in [('Half wall',-445,5,585,132,'navy'),('Sill',-160,37,52,239,'oak'),
                               ('Light catcher',-149,153,9,13,'olive'),('Skirting',-254,81,35,25,'gold')]:
        box(name,bay(1850,y,d),(3900,h,w),m[mat],4).rotation_euler[1]=radians(-54.4623)
    for x in range(205,3000,350):
        wire('Skirting panel',[bay(x,-715,76),bay(x,-179,76)],9,m['bronze'])
    for top in (0,1):
        rail=[bay(i*50,160+top*754+i*8.15,0) for i in range(78)]
        wire('Transom',rail,17,m['navy'])
        wire('Glazing bead',[p+INWARD*12-UP*12 for p in rail],3,m['brass'])
    for x in (315,879,1370,1802,2270,2810):
        post('Lower sash',bay(x,-150),bay(x,160+x*.163),9,m['navy'])
        wire('Glazing bead',[bay(x,-150,8),bay(x,160+x*.163,8)],2,m['olive'])
    # Spandrel next to the window seals the vault against the back wall.
    grid('Metal lining',lambda u,v:bay(-58,-193+3190*v,-19)-RIGHT*u*1020,3,44,m['wall'])
    # A second bank of ribs beyond the right edge of the frame breaks up
    # grazing light from the gallery. Their positions stay fixed all day.
    for z in range(-924,841,92):
        post('East screen',(1100,-115,z),(1100,1850,z+171),17,m['navy'])
    for y in (330,847,1311):
        post('Screen rail',(1100,y,-940),(1100,y,901),14,m['navy'])


def alcove(m):
    box('Floor',(0,-752,-1810),(7600,34,7400),m['oak'])
    box('Spine',(-437,595,-3280),(1900,2870,144),m['wall'])
    box('Port wall',(-2584,506,-3300),(910,2700,160),m['wall'])
    box('Port corner',(-2450,400,-1700),(140,3200,4400),m['navy'])
    box('Door head',(-1780,1360,-3290),(780,1270,160),m['navy'])
    for y in (-601,-497,710,786):
        wire('Rail',[(-1400,y,-3180),(547,y,-3180)],15,m['bronze'])
    for x in (-1360,-1258,-820,-664,-475,452,542):
        box('Pilaster',(x,150,-3133),(68,1810,121),m['navy'],16)
        wire('Incised line',[(x,-642,-3068),(x,990,-3068)],3.6,m['olive'])
    for j in range(4):
        pts=[(-1860*cos(t),475+1630*sin(t),-3050+1200*j) for t in (i*pi/82 for i in range(51))]
        post('Lower rib',(-1860,-735,-3050+1200*j),pts[0],64,m['navy'])
        for h in (-356,-343,299,321,477):
            post('Arch band',(-1860,h,-3050+1200*j),(-1860,h+8,-3050+1200*j),68,m['bronze'])
        wire('Rafter',pts,64,m['navy'])
        wire('Rafter bead',[V(p)+FRONT*63 for p in pts],5,m['olive'])
    # Small sleeping nook visible past a brass-edged arch.
    for width,t,mat in [(414,49,'navy'),(381,8,'olive'),(446,5,'brass')]:
        pts=[(-1775-width,-740,-3152)]+[(-1775-width*cos(i*pi/40),295+width*sin(i*pi/40),-3152)
            for i in range(41)]+[(-1775+width,-740,-3152)]
        wire('West arch',pts,t,m[mat])
    box('Alcove',(-2245,210,-4630),(1980,1960,160),m['navy'])
    box('Bunk',(-2310,-460,-3911),(1170,440,922),m['oak'],65)
    box('Duvet',(-2330,-272,-3911),(1210,189,940),m['vellum'],83)
    box('Pillow',(-2044,-138,-3996),(555,191,416),m['bone'],91)
    for sign in (-1,1):
        grid('Curtain',lambda u,v:(-1775+sign*(204+146*sin(v*pi)+240*u),
            -701+1390*v+13*cos(31*u),-3250+53*sin(31*u+v)),50,20,m['cloth'])
    box('Bedside',(-1941,-391,-3880),(268,693,400),m['oak'],16)
    lantern(m,V((-1935,-49,-3850)),1.37)


def lantern(m,p,scale=1):
    for y,r,t in [(0,42,12),(21,33,7),(99,32,8),(110,18,3)]:
        post('Sconce',p+y*scale*UP,p+(y+t)*scale*UP,r*scale,m['olive'])
    for a in range(4):
        delta=scale*V((29*cos(a*pi/2),0,29*sin(a*pi/2)))
        post('Lantern rail',p+delta+22*scale*UP,p+delta+103*scale*UP,2.1*scale,m['brass'])
    ball('Wick',p+UP*57*scale,(14*scale,25*scale,14*scale),m['flame'])


def library(m):
    rng=Random(55)
    covers=[solid('Spine %d'%i,c,0,.49,.09) for i,c in enumerate((
        (.066,.103,.18),(.072,.037,.014),(.015,.028,.071),(.066,.113,.11),
        (.329,.089,.023),(.124,.041,.028),(.225,.151,.069),(.101,.033,.014)))]
    for x in (-312,139,446):
        box('Stile',(x,38,-2820),(32,1415,409),m['navy'],6)
        for k in (-1,1):
            box('Flute',(x+k*9,38,-2615),(3,1398,6),m['olive'],1)
        for y in (-160,656,697):
            box('Capital',(x,y,-2620),(55,23,57),m['brass'],4)
    box('Bookshelf back',(61,41,-3027),(776,1407,64),m['oak'])
    box('Cabinet',(61,-474,-2824),(776,464,414),m['navy'],10)
    for x in (-200,19,239):
        box('Fielded panel',(x,-436,-2617),(196,356,23),m['oak'],9)
        box('Inset',(x,-436,-2604),(162,322,9),m['navy'],6)
        ball('Knob',(x+63,-321,-2591),14,m['brass'],16)
    for y in (-214,-188,1,189,365,539,706,744):
        x,w=(-85,517) if y==365 else (65,818)
        box('Gallery',(x,y,-2816),(w,20,456),m['oak'],4)
        box('Gold line',(x,y+7,-2588),(w,3,5),m['olive'],1)
    for low,high in ((-178,1),(11,189),(199,365),(375,539),(549,706)):
        x=-289
        stop=93 if low>0 else -125
        while x<stop:
            w=rng.uniform(21,46)
            h=rng.uniform(.55,.91)*(high-low)
            length=rng.uniform(178,231)
            c=x+w/2
            box('Volume',(c,low+h*.5,-2876+length*.5),(w,h,length),rng.choice(covers),3.4)
            for y in (low+12,low+h-13,low+h-21,low+19):
                box('Gold band',(c,y,-2876+length),(w*.92,2.1,2),m['gold'])
            if w>27:
                box('Spine label',(c,low+h*.61,-2876+length),(w*.74,22,1.2),m['bronze'],.5)
                for d in (-4,2,6):
                    box('Stamped line',(c,low+h*.61+d,-2875+length),(w*(.47 if d==2 else .33),1,1.1),m['brass'])
            x+=w+2.6
    for j,y in enumerate((-178,11,549)):
        for i in range(3 if j!=2 else 4):
            p=V((276+12*sin(i*2),y+17+34*i,-2782))
            cover=rng.choice(covers)
            for h in (-15,15):
                q=box('Folio',p+UP*h,(193,4,263),cover,1.5)
                q.rotation_euler[1]=.08*sin(i*4)
            q=box('Page block',p,(186,26,255),m['edge'],2)
            q.rotation_euler[1]=.08*sin(i*4)
    # Inner niche with a tellurium and illuminated stones.
    box('Niche',(298,371,-2785),(258,371,355),m['navy'],22)
    for radius in (118,128):
        arch=[(296-radius,202,-2597)]+[(296-radius*cos(t*pi/40),353+radius*sin(t*pi/40),-2597)
                for t in range(41)]+[(296+radius,202,-2597)]
        wire('Gilded reveal',arch,3,m['olive'])
    box('Niche shelf',(291,194,-2551),(263,13,134),m['oak'],6)
    box('Niche lip',(291,198,-2485),(264,5,5),m['gold'],2)
    center=V((283,296,-2551))
    post('Stand',center-UP*95,center-UP*68,52,m['bronze'])
    post('Pillar',center-UP*74,center,8,m['gold'])
    ball('Terrestrial globe',center,58,m['olive'])
    rim('Great circle',center,(.2,.3,1),66,3.8,m['brass'])
    rim('Horizon',center,(.3,1,.2),66,2.5,m['gold'])
    for i in range(4):
        post('Crystal',(348+i*16,199,-2544),(357+i*16,230+39*sin(i),-2545),13,m['glass'],8,6)
    lantern(m,V((-43,-178,-2643)),1.22)
    plant(m,V((-241,756,-2669)))


def plant(m,root):
    rng=Random(855)
    axial('Planter',root,UP,[(0,67),(116,86),(122,97),(139,97),(139,87),(120,80)],m['blue'])
    rim('Rim',root+UP*134,UP,95,5,m['gold'])
    for i in range(19):
        v=V((cos(tau*i/19),0,sin(tau*i/19)))
        d=rng.uniform(88,215)
        fall=rng.uniform(75,328) if v.z<.49 else rng.uniform(270,792)
        line=[]
        for j in range(16):
            t=j/15
            p=root+UP*(114+131*sin(t*pi/1.26)-fall*t**2)+v*d*sin(t*1.67)+RIGHT*16*sin(t*10+i)
            line.append(p)
            if j<3:continue
            w=rng.uniform(12,26)
            seed=V((rng.uniform(-1,1),rng.uniform(-1,.45),rng.uniform(-1,1))).normalized()
            delta=seed.cross(FRONT).normalized()
            grid('Ivy',lambda u,k: p+seed*w*u*2.52-UP*21*u**2+
                 delta*sin(u*pi)**.65*w*(2*k-1)+FRONT*9*sin(pi*k)*sin(pi*u),6,4,m['jade'])
        wire('Tendril',line,2.21,m['jade'])


def chair(m):
    p=V((518,-735,-2041))
    angle=tilt(-17)
    def a(x,y,z):
        return p+angle@V((x,y+139*min(y/180,1),z))
    def part(label,x,y,z,w,h,d,r,finish='leather',lean=0):
        o=box(label,a(x,y,z),(w,h,d),m[finish],r)
        o.rotation_euler=(angle@tilt(lean,'X')).to_euler()
        return o
    for x in (-204,204):
        for z in (-192,192):
            post('Leg',a(x,0,z),a(x*.9,196,z*.9),32,m['oak'],6)
        part('Rolled arm',x,320,0,124,224,559,59)
        post('Welting',a(x,404,-211),a(x,404,217),67,m['leather'],19)
        for t in range(13):
            b=t*pi/12
            ball('Tack',a(x+40*cos(b),368+41*sin(b),278),4,m['brass'],10)
    part('Seat rail',0,188,0,498,118,490,30)
    part('Seat',0,273,33,386,102,478,48)
    part('Back',0,514,-194,519,582,146,69,'leather',-10)
    for k in (-1,1):
        for i in range(13):
            ball('Back tack',a(k*215,364+i*31,-94-i*31*.176),3.7,m['olive'],12)
    # Diamond quilting, with proper relief between recessed buttons.
    def pad(u,v):
        x,y=(u-.5)*422,361+408*v
        tu,tv=pi*(x/93+y/108),pi*(x/93-y/108)
        d=abs(sin(tu)*sin(tv))**.39
        return a(x,y,-61-(y-373)*.178+23*d)
    grid('Quilt',pad,144,121,m['leather'])
    for j in range(7,15):
        for k in range(-4,5):
            if (j-k)%2: continue
            ball('Tuft',pad(.5+k*46.5/422,(j*54-361)/408),5.5,m['bronze'],12)
    def throw(u,v):
        x=-246+166*u
        z=-67+459*v-135*max(0,(v-.68)/.32)**1.39
        y=478-22*((x+205)/105)**2-231*max(0,(v-.68)/.32)**1.41
        c=cos(25*u+v*1.8)
        return a(x+8*sin(v*4),y+9*c,z+c*11)
    grid('Throw',throw,66,74,m['cloth'])
    many('Braid',[[throw(u/80,v) for u in range(81)] for v in (.948,.971)],1.8,m['brass'])
    many('Fringe',[[throw(u/30,1),throw(u/30,1)-UP*(37+8*cos(u))] for u in range(31)],1.72,m['edge'])
    for u,v in ((.33,.81),(.78,.89),(.54,.65)):
        many('Embroidery',[[(*throw(u,v),1),
            (*throw(u+.105*cos(tau*j/8),v+.026*sin(tau*j/8)),.13)] for j in range(8)],2.3,m['foil'])
    # Tea table and a small stack of books.
    q=V((194,-735,-2051))
    axial('Table',q,UP,[(0,131),(25,133),(55,35),(71,22),(537,24),(560,64),
          (576,111),(583,132),(598,132)],m['oak'])
    post('Tray',q+598*UP,q+622*UP,141,m['oak'])
    rim('Gilded edge',q+618*UP,UP,141,4,m['brass'])
    for i in range(3):
        box('Reading pile',q+V((sin(i*4)*13,637+30*i,0)),(176,30,116),m['leather' if i%2 else 'vellum'],4).rotation_euler[1]=.19*i


def build(m):
    with section('05 · Observatory'):
        window(m)
        alcove(m)
    with section('06 · Books and plants'):
        library(m)
    with section('07 · Armchair'):
        chair(m)
