"""An east gallery with a splayed reveal, a rolled sill and working shutters."""
from math import sin,cos,pi,tau
from .craft import V,UP,FRONT,RIGHT,box,ball,wire,post,axial,grid,mesh,many,rim,section,clear
from ..trial.room import bay,INWARD,DIRECTION,RADIUS,SPRING


def mount(m):
    # The low rail has its own angle to leave space for the sunrise.
    for top in (0,1):
        h=lambda x:132+top*793+x*(.143 if top else .121)
        for t,offset,d,key in ((15,0,0,'inkwood'),(3,-11,11,'olive'),(2.6,10,12,'brass')):
            wire('Transom',[bay(x,h(x)+offset,d) for x in range(0,3901,25)],t,m[key])
        if top:
            continue
        for x in (347,898,1370,1802,2270,2810):
            post('Lower sash',bay(x,-153),bay(x,h(x)),8.7,m['navy'])
            for offset in (-5,5):
                wire('Glazing fillet',[bay(x+offset,-150,8),bay(x+offset,h(x),8)],1.9,m['brass'])
            for y in (-139,h(x)-18):
                axial('Sash socket',bay(x,y-7),UP,[(0,11),(4,16),(7,16),(14,12),(21,12)],m['coalbrass'],16)
                rim('Sash ferrule',bay(x,y),UP,15,2,m['gold'],24)
    for i,x in enumerate((0,622,1150,1590)):
        radius=(71,24,32,24)[i]
        def at(y,w=0,d=0):
            return bay(x+w,y,radius+d)
        def brace(a):
            ang=max(0,a-SPRING)/RADIUS
            return INWARD*cos(ang)-UP*sin(ang)
        if i==0:
            flank=lambda u,v:bay(x+71.6,v*2010-174,-69+139*u)
            grid('Rib return',flank,6,104,m['navy'])
            for offset in (-47,42):
                wire('Rib bead',[bay(74,y,offset) for y in range(-170,2010,17)],3.3,m['olive'])
                for y in range(-68,1450,109):
                    p=bay(74,y,offset)
                    post('Side bolt',p,p+DIRECTION*11,8.4,m['brass'],2,8)
                    ball('Head of bolt',p+DIRECTION*11,5,m['gold'],12)
            grid('Rolled arch web',lambda u,v:at(v*2010-174,121*u-58,2),9,104,m['inkwood'])
            for w in (-63,-54,49,61):
                wire('Valley gilding',[at(y,w,5) for y in range(-170,2010,17)],
                     3.2 if abs(w)>57 else 2.26,m['olive'])
        for y in range(-79,1674,106 if i==0 else 222):
            for w in ((-32,29) if i==0 else (0,)):
                u=at(y,w,3)
                axis=brace(y)
                r=10.4 if i==0 else 6.7
                post('Washer',u,u+axis*4,r*1.36,m['coalbrass'],1,16)
                post('Vault stud',u+axis*3,u+axis*11,r*.85,m['brass'],2,8)
                post('Bolt crown',u+axis*9,u+axis*14,r*.49,m['gold'],1.2,12)
        for y in (-119,132+x*.121,623+x*.113,1040+x*.14):
            for delta,t,key in ((0,6,'walnut'),(-6,2.4,'olive'),(9,2.2,'gold')):
                p=at(y+delta,-radius,6)
                q=at(y+delta,radius,6)
                wire('Splice plate',[p-INWARD*(radius+6),p,q,q-INWARD*(radius+6)],t,m[key])
    for h,d,t,key in ((-131,133,6,'chestnut'),(-149,169,4,'brass'),(-178,168,7,'walnut'),
                      (-194,148,5,'inkwood'),(-224,83,4,'olive')):
        wire('Sill moulding',[bay(0,h,d),bay(3450,h,d)],t,m[key])
    for x in range(197,2600,288):
        curve=[bay(x+w,h,79) for w,h in ((-105,-574),(-105,-241),(107,-241),(107,-574))]
        wire('Apron panel',curve,9,m['walnut'])
        wire('Sill runner',[pt+INWARD*9 for pt in curve],2.7,m['olive'])


# Directions from the room through the high and side openings.
EAST=V((1,.455,-.647))
HIGH=V((1,.89,1.128))
FAN=V((.45,.32,-1))


def shutters(m):
    # The window at right continues around the desk into a bank of
    # louvres. Each panel spans two station lines in the plane x = 1510.
    # Work in the wood plane first to set the width of the shadows.
    def board(name,at,u,v,s,t):
        pts=[at(u,s),at(v,s),at(v,t),at(u,t)]
        mesh(name,pts,[(0,1,2,3)],m['navy'])
    x=1510
    slope=3.12
    z0,z1=-1680,477
    def east(a,z):
        # Continuous line through every position where z + 2.067*x = a.
        return (x,EAST.y*x+(z-EAST.z*x-a)/slope,z)
    field=[i*179+19*sin(.914*i)-51 for i in range(-13,15)]
    for i,(a,b) in enumerate(zip(field,field[1:])):
        opening=(59,74,51,82,91,67,61,73)[i%8]
        board('East shutter',east,a+opening,b,z0,z1)
        if i%4 in (0,1):
            board('Louvre split',east,a+14,a+24,z0,z1)
    for z in (-1525,-918,-896,-431,117):
        post('East cross stay',(x,33,z),(x,1620,z),8.1,m['navy'],.75,8)
    # The high window faces the library, with two slender stays between
    # the main bars. The window itself is above the camera frustum.
    height=1121
    k=.99
    t=(k*HIGH.x-HIGH.y)/HIGH.z
    def roof(q,z):
        return ((height+t*(z+2750)-q)/k,height,z)
    field=[i*218+39*sin(1.33*i)-47 for i in range(-14,18)]
    for i,(a,b) in enumerate(zip(field,field[1:])):
        opening=(71,85,96,59,114,83,67,108)[i%8]
        board('Library light',roof,a+opening,b,-3380,561)
        if i%5 in (1,3):
            board('Fine transom',roof,a+24,a+34,-3380,561)
    for z in (-1970,-930,-891,-509):
        post('Roof brace',(-1774,height,z),(2770,height,z),17,m['navy'],.75,8)
    box('Top rail',(1234,height,1577),(4961,42,2062),m['navy'],3)
    # The upper rays clear the top of the window. A fixed bank of
    # fine vanes projects sharp bands on the open desk. They sit above
    # the visible horizon, outside every primary ray.
    far=4620
    def fan(q,y):
        return (q+FAN.x*far-.178*(y-FAN.y*far),y,-far)
    field=[i*87+6*sin(1.71*i)+24 for i in range(-19,22)]
    for i,(a,b) in enumerate(zip(field,field[1:])):
        opening=(26,31,43,29,39,34,32,28,37)[i%9]
        board('Solar shutter',fan,a+opening,b,1322,2826)
        if i%4==0:
            board('Divider',fan,a+10,a+15,1322,2826)
    box('West vault return',(-2195,1322,-4828),(3031,1750,145),m['wall'],11)


def build(m):
    clear('05','Glazing bead','Lower sash','Transom','Rivet','East screen','Screen rail')
    with section('14 · Pinned window'):
        mount(m)
        shutters(m)
