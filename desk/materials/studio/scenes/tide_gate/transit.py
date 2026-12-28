"""An alternative set of brass arcs and beacons at the same tide gate.

The hinge line and central pendulum are fixed. A separate nested arm on
the eastern pier opens a sight of the dawn sun between tower and limb.
"""
from math import sin,cos,tau,pi,radians
from random import Random
from mathutils import Vector
from .joinery import X,Y,Z,arc3,cubic
from .paint import finish

EAST_RISE = 10.1
EAST_END = 62
EAST_RADIUS = 8.19


def paints(m):
    m.update({
        'gold leaf':finish('Gilded flag thread',(.99,.647,.114),.265,.226,coat=.36),
        'pearl':finish('Mother-of-pearl rules',(.97,.833,.519),.237,.12,coat=.469),
        'azure':finish('Ultramarine silk',(.008,.025,.237),.456,.09,
                       low=(.002,.008,.071),grain=(1.8,1,.29),pattern=1.84,relief=.021),
        'beacon white':finish('Chalk on the daymark',(.912,.858,.69),.59,low=(.49,.451,.381),
                              pattern=1.62,relief=.011),
        'beacon blue':finish('Navy on the daymark',(.017,.087,.327),.588,low=(.007,.019,.082),
                             pattern=1.83,relief=.009)
    })


def face(h,x):
    """Star chart stitched into the two fabric panels. It catches daylight."""
    y=62.619
    for side in (-1,1):
        for t in (0.,.157):
            h.pin('gold leaf',(x+side*(1.106-t),y,3.874+t),(x+side*(1.106-t),y,11.38),.047-t*.133,7)
        start=Vector((x+.48*side,y,10.655))
        for u,w in ((.66,9.872),(.497,9.366),(.892,8.94)):
            end=Vector((x+side*u,y,w))
            h.pin('gold leaf',start,end,.017,5)
            h.sphere('pearl',end,.069,7,5)
            start=end
        h.pin('gold leaf',(x+side*.866,y,5.044),(x+side*.321,y,6.835),.013,5)
        for t in range(3):
            h.rose('pearl',(x+side*(.33+.27*t),y-.005,6.74-.747*t),.105,.039,4,.21)
    # A two-colour, eight-point wind rose above the arch of the sluice.
    p=Vector((x,y-.068,8.231))
    def enamel(key):
        return ('rose '+key) if 'rose '+key in h.mats else key
    for j in range(8):
        a=j*pi/4
        d=Vector((cos(a),0.,sin(a)))
        b=Vector((-sin(a),0.,cos(a)))
        reach=.705 if j%2 else 1.445 if j%4 else .946
        q=p+d*reach
        tip=p-.141*Y
        for sign,key in ((1,'pearl'),(-1,'gold leaf')):
            r=p+.211*d+sign*.095*b
            h.mesh(enamel(key),[tip,q,r],[(0,1,2) if sign>0 else (0,2,1)])
    h.sphere(enamel('gold'),p-.125*Y,.179,14,7)
    h.band('pearl',p-.166*Y,.093,.027,Y,20,5)
    h.wire('gold leaf',arc3((x,62.552,4.045),1.277,.38,pi-.38),.053,6)


def knob(h,p,size=.18):
    p=Vector(p)
    h.pin('brass',p-.079*Y,p+.31*Y,size,11,size*.923)
    h.pin('blue',p-.092*Y,p-.064*Y,size*.839,11)
    h.sphere('gold',p-.111*Y,size*.526,10,5)


def arm(h,hand,p,start,stop,w,d,ivory=True):
    # The exposed joint faces have a narrow dark reveal between adjacent blocks.
    count=max(1,round((stop-start)/4))
    t=[start+(stop-start)*i/count for i in range(count+1)]
    for j,(a,b) in enumerate(zip(t,t[1:])):
        def section(q):
            return [p(q,u,v) for u,v in ((-w,-d),(w,-d),(w,d),(-w,d))]
        key='ivory' if ivory else 'brass'
        if j==0 or j==count-1:
            key='gold'
        h.stack(key,[section(a),section(b-.096)][::hand],soft=False)
        if j%2==1 or w>.4:
            mid=(a+b)*.5
            h.pin('gold',p(mid,0,-1.23*d),p(mid,0,1.18*d),w*.197,9)
            h.pin('blue',p(mid,0,-1.267*d),p(mid,0,-1.226*d),w*.149,8)
    path=[start+(stop-start)*i/(2*count) for i in range(2*count+1)]
    for side in (-1,1):
        for front in (-1,1):
            h.wire('gold' if front<0 else 'brass',[p(a,w*side,d*front) for a in path],.109*w,7)
        if w>.37:
            h.wire('inlay',[p(a,.81*w*side,-1.027*d) for a in path],.046*w,6)
    for j,a in enumerate(t):
        if j%3==0:
            h.pin('gold',p(a,-w,0.),p(a,-w-.64,0.),.037,7,.023)
            h.sphere('gold leaf',p(a,-w-.627,0.),.073,7,5)
        elif w>.37:
            h.pin('gold',p(a,-w,0.),p(a,-w-.27,0.),.031,6,.026)
    for a in (start,stop):
        h.pin('brass',p(a,-w-.079,0.),p(a,w+.079,0.),.105,9)
        h.pin('gold leaf',p(a,-w-.061,-d),p(a,w+.061,-d),.076,9)


def rings(h,rise=EAST_RISE,end=EAST_END,radius=EAST_RADIUS,*,sight=False):
    info=None
    from .port import clapper
    globe=clapper(h)
    centre=Vector((21.5,64.41,4.37))
    for side in (-1,1):
        def link(rx,rz,depth=0.):
            def point(a,x=0.,y=0.):
                t=radians(a)
                return centre+Vector((side*(rx+x)*cos(t),depth+y,(rz+x)*sin(t)))
            return point
        west=side<0
        outer=link(8.27 if west else radius,13.43 if west else rise)
        inner=link(6.39,7.19 if west else 6.68,-.08)
        crest=link(7.31,10.25 if west else 10.43,-.024)
        if sight and not west:
            from . import sighting
            info=sighting.build(h,outer,crest)
        else:
            arm(h,side,outer,-20,79 if west else end,.427,.424)
        arm(h,side,inner,-15,63 if west else 61,.238,.287)
        if west or not sight:
            arm(h,side,crest,2 if west else 41,37 if west else 79,.221,.309,ivory=not west)
        # Paired load rods. Small pivots face the approach from the harbour.
        for a,b in ((1,6),(15,12),(21,28),(39,34),(42,49)):
            u,q=outer(a,-.42),inner(b,.199)
            h.pin('brass',u,q,.068,8)
            h.sphere('gold',u,.138,8,4)
            h.sphere('gold',q,.149,8,4)
        if not west and not sight:
            for a,b in ((47,39),(58,54)):
                c,q=crest(a),outer(b)
                h.pin('brass',c,q,.078,8)
                for k in (c-.29*Y,q-.405*Y):
                    knob(h,k,.144)
        tip=globe+.85*Z
        for a,b in ((27,19),(62 if west else 67,63)):
            lead=outer if west or a<60 else crest
            p=lead(a,-.371)
            target=globe+side*1.67*X+.202*Z if a<60 else tip+.51*side*X
            cable=cubic(p,p.lerp(target,.42)-.115*Z,p.lerp(target,.64)-.12*Z,target,16)
            h.wire('brass',cable,.063,8)
            h.sphere('gold',cable[4],.24 if a>=60 else .168,12,7)
            h.pin('gold',target-.04*Z,target+.061*Z,.135,9)
        h.pin('gold',globe+1.52*side*X,globe+2.32*side*X,.181,10,.039)
        h.wire('gold',[inner(a,-.408) for a in range(-18,60)],.051,7)
        for a in range(5,60,8):
            h.pin('brass',inner(a,-.403),inner(a,-.158),.039,6)
        for a in (15,35,55):
            if a==55 and sight and not west:
                knob(h,crest(58,0,-.368),.162)
            else:
                knob(h,outer(a,0,-.483),.175)
    h.band('gold leaf',globe-.43*Y,.734,.039,Y,40,6)
    h.band('blue',globe-.68*Y,.527,.042,Y,36,6)
    return info


def daymark(h,xy,z):
    """A continuous blue and chalk spiral on a tapered masonry tower."""
    for half in range(2):
        vs,fs=[],[]
        steps=18
        for j in range(65):
            t=j/64
            radius=1.58-.714*t
            angle=tau*(1.464*t+half*.5)
            for i in range(steps+1):
                a=angle+pi*i/steps
                vs.append((xy[0]+radius*cos(a),xy[1]+radius*sin(a),1.729+t*(z-.959-1.729)))
                k=len(vs)-1
                if i and j:
                    fs.append((k-steps-2,k-steps-1,k,k-1))
        h.mesh('beacon blue' if half else 'beacon white',vs,fs,True)
    h.drum('gold',xy,z-1.61,z-1.52,1.022,24)
    h.drum('ivory',xy,z-1.51,z-1.35,.96,24,1.067)
    for i in range(22):
        a=tau*i/22
        v=Vector((cos(a),sin(a),0.))
        p=Vector((*xy,z-1.19))
        h.pin('brass',p+.94*v-.72*Z,p+1.267*v+.196*Z,.038,6,.062)
    for j in range(3):
        q=Vector((xy[0],xy[1]-1.46+.146*j,4.04+1.58*j))
        h.box('seal',q,(.344,.171,.545))
        h.sphere('seal',q+.264*Z,.173,8,4,(1.,.51,1.))
        h.pin('brass',q-.127*Y-.266*Z,q-.127*Y+.362*Z,.023,6)
        h.pin('ivory',q-.224*X-.31*Z,q+.224*X-.31*Z,.072,7)


def rocks(h,xy,z,seed=89):
    """Broken approach walls carry the lighthouse onto its rock."""
    rng=Random(seed)
    x,y=xy
    for i in range(8):
        t=i/7
        r=1.846-.104*t
        h.box('stone' if i%2 else 'shale',(x+2.79+t*4,y+.75-1.291*t,.25-t*.39),
              (1.13,2.4,r*(1.-t*.52)),(.986,-.168,0.),(.168,.986,0.))
    for i in range(38):
        a,b=rng.uniform(-pi,0.),rng.uniform(.54,1.02)
        p=Vector((x+6.65*b*cos(a),y+3.998*b*sin(a),-.111))
        h.sphere('stone' if i%5 else 'shale',p,.876*rng.uniform(.51,1.26),6,4,(1.27,.85,1.46-b*.71),False)
    for i in range(14):
        h.box('ivory' if i%4==0 else 'shale',(x+.138*i,y-1.992-.144*i,1.85-.108*i),
              (.809,.54,.162),(.81,.59,0),(-.59,.81,0))
    h.pin('brass',(x-.5,y-2.06,2.6),(x+1.25,y-4.,1.24),.036,6)
    for i in (0,4,8,12):
        h.pin('iron',(x-.5+.13*i,y-2.06-.147*i,1.72-.11*i),(x-.5+.13*i,y-2.06-.147*i,2.6-.102*i),.042,6)
    h.pin('gold',(x,y,z+1.41),(x-1.28,y,z+1.827),.034,6)
    h.plate('azure',[(x-1.29,z+1.811),(x-.054,z+1.43),(x-.023,z+1.87)],y-.024,y+.028)
