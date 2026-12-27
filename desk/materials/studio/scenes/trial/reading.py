"""Objects on the work surface. Geometry and pigment are independent of the hour."""
from math import cos, sin, tau, pi
from random import Random
from library.trial.window import Finish
from .workshop import (UP, RIGHT, FRONT, V, box, ball, post, rim, wire, many,
                       axial, tilt, grid, section)

BOOK = V((240,0,14))
LAMP = V((440,230,-70))
BULB = LAMP+V((-5,3,3))
TEA = V((477,0,-172))
DESK = V((0,-31,-105))


def table(m):
    # The long axis is pulled forward on the press side.
    turn=tilt(9)
    for name,p,size,bevel,finish in [
        ('Walnut writing surface',DESK,(1530,62,685),7,'wood'),
        ('Bolection',DESK-UP*34,(1526,17,678),5,'oak'),
        ('Gold fillet',DESK-UP*43,(1520,4,670),1,'brass'),
        ('Frieze',DESK-UP*111,(1460,136,626),6,'navy')]:
        box(name,p,size,m[finish],bevel).rotation_euler=turn.to_euler()
    for z in (308,312):
        wire('Inlay',[DESK+turn@V((x,31,z)) for x in (-751,751)],.59,m['olive'])
    # Fine surface scoring is tied to the timber. Highlights can move across it.
    rng=Random(72)
    wear=[]
    for _ in range(193):
        x,z=rng.uniform(-560,559),rng.uniform(-302,304)
        length=rng.uniform(2,29)
        y=rng.uniform(31.002,31.049)
        skew=rng.uniform(-5.3,5.3)
        wear.append([(*(DESK+turn@V((x,y,z))),.05),
                     (*(DESK+turn@V((x+length*.46,y,z+skew*.42))),rng.uniform(.43,1.9)),
                     (*(DESK+turn@V((x+length,y,z+skew))),.05)])
    many('Rubbed wax',wear,.16,m['oak'],False,0)
    for k in range(-2,3):
        q=DESK+turn@V((k*282,-103,314))
        box('Drawer',q,(277,98,8),m['oak'],4).rotation_euler=turn.to_euler()
        post('Rose',q,q+FRONT*9,16,m['brass'])
        ball('Pull',q+FRONT*17,10,m['olive'])


def atlas(m):
    angle=tilt(10)
    def local(x,y,z):
        return BOOK+angle@V((x,y,z))
    for sign in (-1,1):
        for finish,y,w,d,h,edge in [('leather',4.5,182,302,9,3.8),('gold',9,174,291,1.3,.52)]:
            label=('Left board' if sign<0 else 'Right board') if finish=='leather' else 'Gilt fillet'
            obj=box(label,local(sign*93,y,0),(w,h,d),m[finish],edge)
            obj.rotation_euler=angle.to_euler()
    post('Back',local(0,12,-151),local(0,12,151),12,m['leather'])
    rim('Headband',local(0,12,151),angle@FRONT,10.7,.74,m['gold'],48)
    ball('End paper',local(0,13,151),(9,9,1.1),m['edge'],24)
    for z in range(-142,150,55):
        rim('Sewn cord',local(0,12,z),angle@FRONT,12,.89,m['gold'],32)
    def page(u,v,layer=0):
        s=abs(u)
        x=174*u
        z=(.5-v)*286
        y=23+20*sin(pi*s**.61)-3*s+3*sin(pi*v)+3.5*sin(9*v+2*u)*s
        return local(x,y+layer,z)
    for k in (-1,1):
        grid('Block',lambda a,b:page(k,a)-UP*(page(k,a).y-9)*b,24,1,m['edge'])
        for z in (0,1):
            grid('Deckle',lambda a,b:page(k*a,z)-UP*(page(k*a,z).y-9)*b,48,1,m['edge'])
        for i in range(12):
            def leaf(a,b):
                s=page(k*a,b)
                rise=(s.y-10)*i/12
                curl=sin(a*pi/2)*cos(i*4.8+a*8+b*2)
                s.y=10+rise+.4*curl
                return s+angle@V((k*a*(1.9+curl),0,(1.9+1.66*curl)*(1-2*b)))
            grid('Gathering',leaf,27,6,m['vellum'] if i%3 else m['edge'])
        grid('Sheet',lambda a,b:page(a if k==1 else a-1,b),68,34,m['vellum'])
    # Print directly along the page curvature, including the gutter and fore edge.
    def stroke(p,q,lift=.36):
        n=2+int(abs(p[0]-q[0])*72+abs(p[1]-q[1])*10)
        return [page(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n,lift) for i in range(n+1)]
    def chart(u,v,ru,rv,n=96):
        return [page(u+ru*cos(i*tau/n),v+rv*sin(i*tau/n),.3) for i in range(n)]
    for k in (-1,1):
        lines=[]
        for t in (.055,.069):
            lines.extend(stroke((k*t,z),(k*(1-t),z)) for z in (t,1-t))
            lines.extend(stroke((k*u,t),(k*u,1-t)) for u in (t,1-t))
        many('Rules',lines,.285,m['olive'])
    rng=Random(72)
    lines=[]
    dots=[]
    for group in [
        [(-.84,.77),(-.67,.66),(-.71,.48),(-.56,.38),(-.44,.61),(-.67,.66)],
        [(-.56,.38),(-.43,.30),(-.34,.16),(-.64,.21),(-.56,.38)],
        [(-.44,.61),(-.28,.75),(-.16,.54),(-.23,.32),(-.43,.30)],
        [(-.71,.48),(-.87,.36),(-.84,.77)]]:
        for p,q in zip(group,group[1:]):
            lines.append(stroke(p,q))
        for u,v in group[:-1]:
            dots.append((u,v))
    many('Sidereal grid',[chart(-.517,.493,r,r*.61) for r in (.19,.33,.365,.382)],.24,m['olive'],True)
    many('Triangulation',lines,.64,m['ink'])
    lines=[]
    for u,v in dots:
        for i in range(8):
            j=i*tau/8
            s=.047 if not i%2 else .021
            lines.append([(*page(u,v,.43),2.1),(*page(u+s*cos(j),v+s*.61*sin(j),.43),.075)])
    many('Compass stars',lines,.926,m['ink'])
    for i in range(112):
        ball('Stipple',page(-rng.uniform(.1,.91),rng.uniform(.1,.9),.33),rng.uniform(.23,.71),m['ink'],8)
    # A spiral galaxy and notes on the facing leaf.
    spirals=[]
    for i in range(44):
        phi=i*tau/3 + rng.uniform(-.6,.6)
        start=rng.uniform(.035,.49)
        end=rng.uniform(.51,.99)
        r0=rng.uniform(.23,.355)
        points=[]
        for j in range(49):
            t=start+(end-start)*j/48
            radius=r0*t
            x=.5+radius*cos(phi+t*6)
            y=.598+.43*radius*sin(phi+t*6)+.19*(x-.5)
            points.append((*page(x,y,.41),.14+sin(j*pi/48)*rng.uniform(.4,1.7)))
        spirals.append(points)
    many('Spiral survey',spirals,.64,m['ink'])
    many('Plate boundary',[chart(.5,.595,r,r*.61) for r in (.367,.377)],.31,m['olive'],True)
    notes=[]
    for v in (.146,.17,.194,.218,.242,.266,.29,.86,.873):
        u=.15
        while u<.8:
            w=rng.uniform(.025,.143)
            notes.append([page(u+w*i/9,v+rng.uniform(-.003,.003),.31) for i in range(10)])
            u+=w+.016
    many('Marginalia',notes,.45,m['ink'])
    # Satin marker follows the spine, then curls over the front arris.
    path=[local(12,40,67),local(19,38,130),local(23,36,151),local(25,34,158),
          local(28,16,171),local(31,2,188),local(34,2,201),local(36,1,209),
          local(39,-4,219),local(40,-29,231),local(30,-75,243),local(32,-137,237)]
    grid('Bookmark',lambda a,b:path[min(len(path)-1,round(b*(len(path)-1)))]+RIGHT*((a-.5)*16),1,len(path)-1,m['cloth'])


def vapor(p):
    """Sparse water droplets with a curling centreline and a soft falloff."""
    g=Finish('Tea steam')
    g.tree.nodes.remove(g.bs)
    xyz=g.node('SeparateXYZ',g.object).outputs
    y=xyz['Y']
    wave=g.math('SINE',g.linear(y,.115,.31))
    drift=g.linear(g.grain((51,45,34),2,.46),33,-16)
    x=g.add(xyz['X'],g.add(g.mul(wave,6.5),drift))
    radius=g.math('SQRT',g.add(g.mul(x,x),g.mul(xyz['Z'],xyz['Z'])))
    taper=g.linear(radius,-.105,1.31,True)
    falloff=g.linear(y,-.013,.55,True)
    noise=g.linear(g.grain((13,29,18),3,.54),3.7,-1.34,True)
    density=g.mul(g.mul(taper,falloff),g.mul(noise,.044))
    scatter=g.node('VolumeScatter',(.86,.95,1,1),density,.15)
    g.wire(g.out.inputs['Volume'],scatter.outputs[0])
    g.material.cycles.volume_step_rate=1.5
    mist=box('Steam',p+UP*121,(68,93,42),g.material)
    mist.visible_shadow=False


def cup(m):
    p=TEA
    axial('Saucer foot',p,UP,[(0,49),(4,53),(8,52),(10,32),(16,28),(22,49),(24,49)],m['brass'],84)
    axial('Coaster',p,UP,[(23,33),(28,55),(30,55),(30,33),(28,12)],m['bone'],84)
    rim('Gilded saucer',p+30*UP,UP,55,1.2,m['gold'])
    axial('Porcelain',p,UP,[(29,18),(33,20),(35,18),(41,26),(55,32),(73,37),
                  (80,40),(80,38),(74,35),(55,29),(43,23),(38,14)],m['bone'],112)
    rim('Gilded lip',p+80*UP,UP,39,1.4,m['gold'])
    rim('Pattern border',p+75*UP,UP,37.7,.67,m['blue'])
    post('Tea',p+68*UP,p+74*UP,35,m['tea'])
    wire('Loop',[p+V((32+22*sin(pi*i/36),57+14*cos(pi*i/36)+6*sin(pi*i/36),0)) for i in range(37)],3.16,m['gold'])
    twigs=[]
    for j in range(13):
        for s in (-1,1):
            twig=[]
            for i in range(13):
                t=i/12
                a=j*tau/13+t*.23*s
                q=p+V((cos(a)*(30.1+6*t),49+20*t,sin(a)*(30.1+6*t)))
                twig.append((*q,1-.6*t))
                if i in (4,8):
                    tang=V((-sin(a),0,cos(a)))
                    twigs.append([(*q,.15),(*(q+tang*s*3+UP),1.86),(*(q+tang*s*5+UP*3),.07)])
            twigs.append(twig)
    many('Blue transfer',twigs,.85,m['blue'])
    vapor(p)


def optics(m):
    turn=tilt(-17)
    p=V((9,12,58))
    def q(x,y,z):
        return p+turn@V((x,y,z))
    axial('Magnifying glass',p,UP,[(-12,33),(-11,36),(1,36),(3,35),(3,32),(1,31),(-12,31)],m['brass'],96,True)
    rim('Retainer',p+3*UP,UP,34.4,1.5,m['gold'])
    ball('Biconvex',p-UP*4,(32,6.45,32),m['glass'],48)
    post('Loupe handle',q(-87,-5,0),q(-35,-5,0),6,m['oak'])
    for x in (-86,-80,-53,-47,-38):
        post('Collar',q(x-2,-5,0),q(x+2,-5,0),7,m['brass'])


def lamp(m):
    p=V((526,0,-54))
    axial('Lamp foot',p,UP,[(0,49),(4,52),(12,51),(18,45),(20,21),(29,13),(41,8)],m['brass'])
    post('Upright',p+UP*30,p+UP*281,5.9,m['olive'])
    for h in (33,45,95,101,247,269):
        post('Turned ferrule',p+UP*h,p+UP*(h+6),8.9,m['gold'])
    elbow=p+UP*270
    post('Hinge',elbow-FRONT*11,elbow+FRONT*11,15,m['brass'])
    post('Screw',elbow+FRONT*11,elbow+FRONT*15,6,m['bronze'])
    post('Counter arm',elbow,elbow+V((107,-65,-3)),4,m['brass'])
    ball('End weight',elbow+V((107,-65,-3)),17,m['olive'])
    n=V((.28,.95,-.14)).normalized()
    a,b,c,d=elbow,elbow+V((-47,46,-7)),LAMP+n*95,LAMP+n*51
    wire('Swan neck',[a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3 for t in (i/32 for i in range(33))],4.7,m['brass'])
    axial('Socket',LAMP,n,[(31,7),(39,15),(49,14),(51,11),(66,10),(68,7)],m['brass'])
    axial('Shade',LAMP,n,[(-8,53),(-4,53),(4,48),(16,44),(23,39),(31,31),(36,20),(37,10),
                        (34,11),(33,20),(28,30),(20,37),(14,41),(2,46),(-8,51)],m['olive'],112,True)
    axial('Enamel lining',LAMP,n,[(-7.6,50.7),(1.2,45.55),(13.8,40.5),(19.7,36.45),
         (27.5,29.52),(32.4,19.5),(33.5,10),(33.9,10),(32.7,20),(27.8,29.7),
         (20,36.82),(14,40.8),(1.6,45.8),(-7.6,51.1)],m['lining'],88,True)
    for h,r,w in [(-7,53,2.1),(22,39,1.2),(40,16,2.5),(62,11,1.2)]:
        rim('Turned bead',LAMP+n*h,n,r,w,m['gold'])
    ball('Frosted bulb',BULB,14,m['bulb'])


def build(m):
    with section('03 · Writing table'):
        table(m)
        optics(m)
        cup(m)
        lamp(m)
    with section('04 · Atlas'):
        atlas(m)
