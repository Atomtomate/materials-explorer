"""Cage bearings, jeweled side cover, winding screw and matching balance weight."""
from math import cos, sin, tau

from mathutils import Vector as V
from library.components.machining import contour
from library.trial.window import Finish, basis
from scenes.trial.workshop import FRONT, RIGHT, UP
from studio import solid
from scenes.studies.star_glass.parts import Parts, direction, profile


def _gilt(rubbed):
    """Keep the casting warm in cool daylight. The polish follows the raised lands."""
    brass = (.72, .322, .064)
    if not rubbed:
        return solid('SG · fresh gilt', brass, 1, .274)
    g = Finish('SG · handled gilt')
    grain = g.noise(.32, 2.4)
    brush = g.grain((3.7, .14, .8), 2.1, .18)
    cloud = g.noise(4.1, 3.2)
    crest = g.linear(g.geo['Pointiness'], 13.5, -6.68, True)
    cavities = g.linear(g.geo['Pointiness'], -9.0, 4.5, True)
    film = g.linear(g.add(cloud, g.mul(grain, .24)), 1.9, -.98, True)
    oxide = g.linear(g.add(film, cavities), .59, 0, True)
    base = g.mix(oxide, (*brass,1), (.17,.059,.013,1))
    gold = g.mix(g.mul(crest, .81), base, (.96,.63,.24,1))
    polish = g.add(g.linear(crest, -.12, .234), g.mul(oxide, .21))
    g.relief(g.add(grain, g.mul(brush, .46)), .026, .39)
    g.finish(gold, g.add(polish, g.mul(brush, .077)), g.linear(oxide, -.33, 1))
    return g.material


def _hubs(p, a):
    """Each pin presents its own shoulder on both ends of a 25 mm long bore."""
    for sign in (-1, 1):
        d = sign*a
        p.turn('arbor'+str(sign),d,[(111,4),(113,7),(116,7),(116,3.8),(141,3.8),
                                    (141,8),(142,9),(147,9)],'steel')
        p.band('bush'+str(sign),d,[(5.9,116),(6.5,116.6),(6.5,120.4),(5.6,121.3),(5.6,122.4),
                              (6.5,123.2),(6.5,126.4),(5.6,127.3),(5.6,128.4),
                              (6.5,129.2),(6.5,132.4),(5.6,133.3),(5.6,134.1),
                              (8.5,134.9),(8.5,138.6),(9.5,139.5),(9.5,140.6),(9.1,141),
                              (4.2,141),(4.2,116)],'satin',steps=96)
    p.turn('blind',-a,[(143,8),(145,11),(151,11),(153,9),(155,6),(156,5)],'bronze')
    p.screw('retainer',p.c-a*156,-a,4.5)
    p.turn('front',a,[(141,10),(141.6,15),(143,17.5),(155,17.5),(156,19),
                      (157,21),(163,21),(164,19)],'bronze')
    p.band('thrust',a,profile(16.8,18.55,143,146,.37),'gilt',steps=112)
    p.band('flange',a,profile(20.3,21.7,157.4,162.6,.42),'jet',steps=112)
    for i,z in enumerate([157.4,162.6]):
        p.ring('band%d'%i,p.c+a*z,a,21.4,.74,'gold')


def _retainers(p, o, x, y, n):
    """Three separate curved fingers reach from the screwed feet to the stone seat."""
    bow = contour((6.3,-2.18), (8.6,-2.43,11.5,-2.37,12.26,.98),
                  (13.7,2.22,16.8,2.24,17.87,-.33),
                  (18.12,-4.89,13.6,-7.5,10.6,-7.5),
                  (8.6,-7.5,6.83,-6.28,5.12,-4.27), samples=20 if p.fine else 10)
    for i in range(3):
        u = direction(x,y,90+i*120)
        v = n.cross(u)
        bolt = o+u*15.05
        k = 'jaw%d.'%i
        p.pin(k+'foot',bolt+n*24.1,bolt+n*25.55,3.17,'gilt',.24)
        p.prism(k+'bow',o,u,v,bow,25.14,26.57,'gilt',.24)
        p.pin(k+'head',bolt+n*25.36,bolt+n*26.73,3.09,'satin',.19)
        p.screw(k+'screw',bolt+n*26.73,n,1.88,i*59+22)
        knots = [(7,-4.4),(8.3,-4.93),(9.6,-5.04),(11,-4.89),(12.2,-4.42),(13.17,-3.69)]
        if 'cabochon' in p.m:
            knots = contour((7,-4.4),(8.6,-5.4,11.38,-5.31,13.17,-3.69),samples=42)
        line = [o+n*26.55+u*b+v*c for b,c in knots]
        p.line(k+'chase',line,.145,'bronze')


def _cover(p, a, n):
    """A low black recess and bright opposed steps keep the silhouette at room size."""
    o = p.c + 153*a
    x,y = -a,n.cross(-a)
    # Leave the crown shoulder clear behind the overhanging face.
    p.turn('cheek',n,[(14,9.2),(17.68,9.8),(18.66,10.2),(19.4,11.3),(19.4,17.6),
                       (19.8,20.65),(20.48,21.6),(22.91,21.6),(24,20.7)],'bronze',o,steps=128)
    p.band('bead',n,profile(21.3,22.17,20.25,21.77,.27),'gilt',o,steps=128)
    p.band('gallery',n,[(20.5,22.8),(21.64,23.6),(21.64,24.51),(21.25,24.92),
                         (20.3,25.3),(18.83,25.3),(18.35,24.79),(18.35,22.8)],'gilt',o,128)
    p.pin('enamel',o+n*23.75,o+n*24.4,18.55,'jet',.14,128)
    p.ring('fillet',o+25.28*n,n,19.1,.37,'gold',128)
    p.ring('rule',o+24.38*n,n,10.35,.20,'gilt')
    cuts = []
    for i in range(36):
        u = direction(x,y,i*10)
        cuts.append([o+24.38*n+u*r for r in (14 if i%3==0 else 15.62,17.55)])
    p.strokes('flutes',cuts,.24,'gold')
    p.turn('setting',n,[(24.18,7.9),(24.9,8.35),(26.42,8.35),(27.2,7.68),
                         (27.2,6.94),(27.65,6.94),(28,6.6)],'gilt',o,steps=96)
    p.ring('reveal',o+27.19*n,n,7.38,.29,'jet')
    p.ring('bezel',o+28.07*n,n,5.83,.57,'gold')
    p.turn('stone',n,[(27.6,5.44),(28.51,5.44),(29.28,5.28),(30.36,4.5),
                       (31.08,3.24),(31.48,1.75),(31.59,.48)],'garnet',o,steps=48)
    _retainers(p,o,x,y,n)


def _thread(p, a):
    """A continuous trapezoidal thread. Let the first and last turn into the collars."""
    _,u,v = basis(a)
    verts,faces = [],[]
    divisions = 128 if p.fine else 64
    steps = 6*divisions
    for i in range(steps+1):
        d = direction(u,v,360*i/divisions)
        z = 177.25+2.55*i/divisions
        for r,dz in [(5.22,-.92),(6.86,-.25),(6.86,.25),(5.22,.92)]:
            verts.append(p.c+a*(z+dz)+r*d)
        if i:
            k = 4*(i-1)
            faces.extend((k+j,k+j+4,k+4+(j+1)%4,k+(j+1)%4) for j in range(4))
    faces += [(0,1,2,3),tuple(reversed(range(steps*4,steps*4+4)))]
    p.turned(p.solid('thread',verts,faces,'steel',smooth=True),p.c,a)


def _bowed_profile(rows):
    """Bisect a curved grip profile with monotone Hermite spans.

    All original stations remain. A flat tangent at a crest or a change
    of direction keeps each land within the specified radius and height.
    """
    def tangent(a, b):
        return 2*a*b/(a+b) if a*b > 0 else 0

    columns = []
    for values in list(zip(*rows))[1:]:
        spans = [b[0]-a[0] for a,b in zip(rows,rows[1:])]
        slopes = [(b-a)/h for a,b,h in zip(values,values[1:],spans)]
        derivatives = [slopes[0],*(tangent(a,b) for a,b in zip(slopes,slopes[1:])),slopes[-1]]
        columns.append([.5*(a+b)+h*(d-e)/8 for a,b,h,d,e in
                        zip(values,values[1:],spans,derivatives,derivatives[1:])])
    refined = []
    for a,b,values in zip(rows,rows[1:],zip(*columns)):
        refined.extend((a,((a[0]+b[0])*.5,*values)))
    return refined + [rows[-1]]


def _melon(p, a):
    """Mill twenty bowed grip lands above a dark bronze core, easing both ends."""
    _,u,v = basis(a)
    stations = [(195.38,12.75,.46),(196.12,14.61,.91),(197.86,16.65,1.46),
                (200.3,18.02,1.94),(203.2,18.77,2.14),(205.1,18.77,2.14),
                (208,18.02,1.94),(210.44,16.65,1.46),(212.18,14.61,.91),(212.92,12.75,.46)]
    section = [(-.42,-.42),(-.42,.14),(-.354,.64),(-.227,.94),(0,1),
               (.227,.94),(.354,.64),(.42,.14),(.42,-.42)]
    if p.fine:
        stations = _bowed_profile(stations)
        section = section[:1] + _bowed_profile(section[1:-1]) + section[-1:]
    p.turn('core',a,[(z,r) for z,r,h in stations],'bronze',steps=120)
    verts,faces = [],[]
    size = len(section)
    for flute in range(20):
        start = len(verts)
        for z,r,h in stations:
            for f,depth in section:
                d = direction(u,v,18*(flute+f))
                verts.append(p.c+z*a+d*(r+(depth*h if depth>0 else depth)))
        last = len(verts)-size
        for k in range(start,last,size):
            for i in range(size):
                j = (i+1)%size
                faces.append((k+i,k+j,k+j+size,k+i+size))
        faces.extend([tuple(reversed(range(start,start+size))), tuple(range(last,last+size))])
    p.turned(p.solid('grip',verts,faces,'gilt',smooth=True),p.c,a)


def _wind(p, a, face):
    p.turn('drum',a,[(164,18.75),(165.9,18.75),(167.05,17.5),(168,15.56),(170,13),
                     (172,11.75),(173.28,11.4),(174,10.33),(176.8,10.33),(177.8,9)],'gilt')
    p.band('throat',a,profile(10.2,11.42,173.62,176.8,.34),'jet',steps=96)
    for i,z in enumerate([173.8,176.7]):
        p.ring('wire%d'%i,p.c+z*a,a,11.35,.46,'gold')
    p.turn('spindle',a,[(177.4,5.6),(192.9,5.6),(194,7)],'black')
    _thread(p,a)
    p.turn('cuff',a,[(191.98,7.48),(192.62,10.66),(193.4,11.57),(194.86,11.57),
                     (195.8,12.87)],'gilt')
    p.ring('edge',p.c+a*194.71,a,11.56,.64,'gold')
    _melon(p,a)
    p.turn('cap',a,[(212.5,12.36),(213.33,13.04),(214.45,12.95),(215.3,12.07),
                    (215.57,10.75)],'gilt')
    p.pin('boss',p.c+215.2*a,p.c+216.23*a,10.87,'jet',.32,96)
    p.ring('cap-bead',p.c+a*216.21,a,10.02,.37,'gold')
    p.turn('stone-seat',a,[(216,6),(217.25,6),(218,5.28)],'gilt')
    p.bead('jewel',p.c+a*217.1,4.65,'garnet')
    for i in range(8):
        d = direction(face,a.cross(face),45*i)
        p.bead('pin%d'%i,p.c+a*216.32+d*7.9,.76,'gold',16)


def _balance(p, w, a):
    """Curved stay on the blind trunnion. Two collars lock the poise to its stem."""
    end = V((143,-78,2))
    t = (-a).angle(end.normalized())
    b = (end+a*end.dot(-a)).normalized()
    def point(f):
        return p.c+(-a*cos(f*t)+b*sin(f*t))*(148+(end.length-148)*f)
    steps = 144 if w.fine else 72
    w.line('stay',[point(i/steps) for i in range(steps+1)],3.12,'satin')
    o = p.c+end
    p.turn('pivot',FRONT,[(-8,7.5),(-6,9),(-4.4,10.4),(5.6,10.4),(7,9)],'bronze',o)
    p.band('pivot-bezel',FRONT,profile(8.7,10.92,5.1,8.2,.43),'gilt',o,96)
    p.pin('pivot-enamel',o+FRONT*6.79,o+FRONT*7.84,8.95,'jet')
    p.turn('pivot-seat',FRONT,[(7.6,4.55),(8.7,4.55),(9.46,3.62)],'gilt',o)
    p.bead('pivot-stone',o+FRONT*9.04,3.11,'garnet')
    for i in range(3):
        u = direction(RIGHT,UP,90+i*120)
        p.screw('pivot-head%d'%i,o+FRONT*7.84+u*6.65,FRONT,1.16,42*i+10)
    d = V((-15,-60,2)).normalized()
    w.turn('shaft',d,[(8,4.8),(12,4.8),(13,3),(50,3),(52,5),(54,5)],'steel',o)
    w.turn('weight',d,[(48,5.2),(49,7),(51,7),(52.5,10),(54,13),(56,16),(59,16),
                       (60,15),(76,15),(77,16),(80,16),(82,14),(83,8),
                       (85,6),(86,4)],'gilt',o)
    for i,z in enumerate((12,43)):
        w.wheel('collet%d'%i,o+d*z,d,5.54,5.35,20,'gilt')
        w.ring('end%d'%i,o+d*(z+5.33 if i==0 else z),d,4.14,.55,'bronze',56)
    w.turn('grip',d,[(60,15),(61,15.23),(75,15.23),(76,15)],'blue',o)
    w.band('neck',d,profile(6.7,8.1,49.34,51.25,.32),'jet',o,80)
    for i,z in enumerate([60.2,62,74,75.8]):
        w.ring('moulding%d'%i,o+d*z,d,15.25,.42,'gold')
    for i,z in enumerate([57,78.91]):
        w.band('rule%d'%i,d,profile(15.78,16.11,z,z+.65,.12),'bronze',o,96)


def bearings(p, crown, poise, *, rubbed=True):
    """Swap only the contact finish with rubbed=False. No change to the stock library."""
    from scenes.studies.star_glass.study import ARBOR, FACE
    if type(rubbed) is not bool:
        raise ValueError('rubbed must be boolean')
    local = dict(p.m, gilt=p.m['gilt'] if 'gilt' in p.m else _gilt(rubbed),
                 jet=p.m['oxide'] if 'cabochon' in p.m else solid('SG · black enamel',(.004,.008,.015),.15,.29,.26),
                 garnet=p.m['cabochon'] if 'cabochon' in p.m else solid('SG · rose cut',(.56,.007,.003),.17,.142,.69))
    p, crown, poise = [Parts(local,s.root,s.group,s.c,fine=s.fine) for s in (p,crown,poise)]
    _hubs(p,ARBOR)
    _cover(p,ARBOR,FACE)
    _wind(crown,ARBOR,FACE)
    _balance(p,poise,ARBOR)
