"""One inclined carrier through both star seats, with a hooded return under the cut."""
from math import degrees, radians, sin, cos, asin, sqrt, pi
from library.trial.window import Finish
from scenes.studies.star_glass.parts import Parts, direction, profile
from .vault import O, X, Y, Z
from .materials import phosphor, marble

BACK=18.
RADIUS=48.
SLOPE=-60.
SIZES=((3.06,1.08),(3.48,1.33))


def diffuse_core(name,tone,radius,strength):
    """Emissive inclusions diminish towards the outside of the glass body."""
    g=Finish('Glass · '+name)
    for link in list(g.out.inputs['Surface'].links):
        g.tree.links.remove(link)
    r=g.node('VectorMath',g.object,operation='LENGTH').outputs['Value']
    # Coordinates are local to the emitter itself, not the room eye.
    cloud=g.grain((1.21,.86,1.25),3.7,.28)
    density=g.linear(cloud,1.57,.14)
    radial=g.linear(r,-1/radius,1.,True)
    level=g.mul(g.add(.064,g.mul(radial,1.33)),density)
    source=g.node('Emission',(*tone,1),g.mul(level,strength))
    g.wire(g.out.inputs['Volume'],source.outputs[0])
    return g.material


def bind(p):
    p.m.update({
        'north':marble('pale crown',(.38,.77,.98),.114,.029),
        'south':marble('yellow crown',(1,.79,.43),.113,.031),
        'ice':diffuse_core('cold veil',(.10,.52,1.),SIZES[0][0],.49),
        'amber':diffuse_core('gilt veil',(1.,.61,.166),SIZES[1][0],.46),
        'hot':phosphor('frosted centre',(.78,.97,1),6.4),
        'ember':phosphor('warm centre',(1,.91,.69),7.2),
        'route':phosphor('drawn platinum',(.53,.71,.89),.235),
        'pip':phosphor('pale notch',(.69,.86,1),1.53),
        'fifth':phosphor('hour notch',(1,.74,.34),1.85),
        'lamp-a':phosphor('silver return',(.63,.80,1),4.15),
        'lamp-b':phosphor('warm return',(1.,.74,.47),6.1),
        'lamp-c':phosphor('lower return',(.36,.65,1),1.75),
    })


def hood(p):
    """A shielded arc lamp behind the crystal rim. No extra light object."""
    p.band('shade',Z,[(76.31,43.32),(76.82,43.32),(76.82,44.82),(79.83,44.82),
                      (79.83,43.21),(80.69,43.21),(80.69,46.84),(80.51,47.02),
                      (76.69,47.02),(76.31,46.64)],'deep',steps=360)
    for j,(a,b,slot) in enumerate([(-9,55,'lamp-a'),(125,190,'lamp-b'),(236,279,'lamp-c')]):
        p.arc('return'+str(j),X,Y,a,b,profile(77.,79.78,43.59,44.91,.28),slot,pitch=.65)
        # Three shallow curved ribs bridge the rear flange and front shield.
        d=direction(X,Y,a-6.)
        p.arc('rib'+str(j),d,Z,-21.95,30.1,profile(90.62,91.74,-1.47,1.47,.22),
              'bronze',pitch=.58)


def unions(pair):
    return pair[0]-Z*BACK+X*6.-Y*4., pair[1]-Z*BACK-X*4.-Y*3.


def circle(pair):
    first,last=unions(pair)
    chord=last-first
    u=chord.normalized()
    t=Z.cross(u).normalized()
    v=direction(t,u.cross(t),SLOPE)
    offset=sqrt(RADIUS**2-chord.length_squared/4)
    c=(first+last)/2+v*offset
    a=degrees(asin(offset/RADIUS))
    return c,u,v,180+a,360-a


def carrier(p,pair,post):
    c,u,v,l,r=circle(pair)
    n=u.cross(v)
    q=Parts(p.m,p.root,p.group,c)
    R=RADIUS
    # Two opposed countersunk unions carry the original sockets. Both arcs
    # terminate inside a hub. The near limb sits below the luminous route.
    for j,t in enumerate((l,r)):
        foot=c+direction(u,v,t)*R
        assert (foot-unions(pair)[j]).length < .00008
        p.turn('boss'+str(j),n,[(-2.2,3.8),(-1.88,4.63),(-1.43,4.63),(-1.32,4.84),
                     (.96,4.84),(1.21,4.53),(1.21,4.06),(1.6,3.93),(1.72,3.76)],
               'satin',foot,steps=96)
        p.ring('bosswire'+str(j),foot+n*1.14,n,4.43,.234,'gold',86)
        axis=pair[j]-Z*11.54-foot
        stations=[(.24,2.38),(2.8,2.38),(3.27,2.67),(3.6,2.67),
                  (3.81,2.24),(4.16,2.1),(5.5,2.1),(5.81,2.57),(6.37,2.64),(6.6,2.48)]
        p.turn('spindle'+str(j),axis,[(t*axis.length/6.46,h) for t,h in stations],
               'satin',foot,steps=72)
        p.ring('spindlewire'+str(j),foot+axis*(4.67/6.46),axis,2.14,.187,'steel',64)
    for j,(start,end) in enumerate(((l,r),(r,360+l))):
        lo,hi=start+4.66,end-4.66
        q.arc('bridge'+str(j),u,v,lo,hi,profile(R-1.64,R+1.64,-1.06,1.05,.265),'satin',pitch=.45)
        q.arc('stripe'+str(j),u,v,lo,hi,profile(R-.99,R+.99,1.,1.16,.06),'deep',pitch=.5)
        for k in (-1,1):
            section=[(R+k*1.344+.182*cos(i*pi/8),1.016+.182*sin(i*pi/8)) for i in range(16)]
            q.arc('roll%d.%d'%(j,k),u,v,lo,hi,section,'gold',pitch=.53)
    for j,t in enumerate((57.,122.)):
        center=c+direction(u,v,t)*R
        x,y=(center-O).dot(X),(center-O).dot(Y)
        post(p,'pivot'+str(j),(x,y),center-.64*Z,1.16)
        p.turn('rivet'+str(j),n,[(.7,1.1),(1.08,1.56),(1.23,1.64),(1.64,1.64),
                                   (1.72,1.54)],'gold',center,steps=64)
        p.pin('button'+str(j),center+n*1.64,center+n*2.08,.96,'steel',.12,steps=48)
    # The upper run takes the reference readings. The near limb stays clean.
    vertices,faces=[],[]
    for i in range(-4,41):
        t=i*5
        if min(abs(t-57),abs(t-122))<3:
            continue
        d=direction(u,v,t)
        s=n.cross(d)
        length=1.78 if i%3==0 else .86
        k=len(vertices)
        vertices.extend(c+(R+.89+x)*d+s*y+n*z for z in (1.12,1.22)
                        for x,y in [(-length,-.086),(0,-.086),(0,.086),(-length,.086)])
        faces.extend((k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j) for j in range(4))
        faces.extend([(k+3,k+2,k+1,k),(k+4,k+5,k+6,k+7)])
    p.solid('balance',vertices,faces,'pale',.024)
