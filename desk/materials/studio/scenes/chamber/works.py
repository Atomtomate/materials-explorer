"""Interlocking works below the glass. All dimensions in the spindle frame."""
from math import sin,cos,pi,tau
from random import Random
import bpy
from mathutils import Matrix
from .craft import (V,UP,RIGHT,FRONT,group,section,transform,tilt,box,ball,wire,post,axial,grid,
                    many,rim,fillet,rose,mesh,figured,solid)
from ..trial.instrument import BASE

SIZE=(1.092,1,1.017)
FIT=Matrix.Translation(BASE) @ Matrix.Diagonal((*SIZE,1)) @ Matrix.Translation(-BASE)


def screw(m,p,n,r,side,t):
    # Recessed washer, domed rim and an individual slot.
    post('Punched seat',p-1.6*n,p+.51*n,r*1.22,m['coalbrass'],.42,16)
    post('Slotted screw',p+n*.34,p+n*1.9,r,m['gold'],.46,18)
    line=side*cos(t)+n.cross(side)*sin(t)
    wire('Driver slot',[p+1.93*n+line*r*k for k in (-.77,.77)],.226,m['bronze'])


def collets(m):
    # The slightly wider second lip hides the gasket, apart from a thin
    # compressed line, and gives the brass a crisp change of curvature.
    for y,r,t,key in [(3.3,188,.89,'bronze'),(9.3,186.4,1.09,'olive'),
                      (19.8,178.5,1.25,'gold'),(24.3,179.1,.84,'bronze'),
                      (29.6,178.5,.57,'gold'),(84.4,156.1,.89,'olive'),
                      (115.3,121.8,.82,'bronze'),(118,121,1.42,'gold'),
                      (123.7,120,.58,'olive'),(132,118.4,.74,'brass'),
                      (135.6,103.3,1.27,'olive'),(139.7,81.7,1.08,'bronze')]:
        rim('Turned edge',BASE+UP*y,UP,r,t,m[key],192)
    rng=Random(4814)
    for i in range(-10,10):
        a=tau*(i+.22)/31
        n=V((sin(a),0,cos(a)))
        for y,r,w in ((14,181.16,2.4),(128,119.45,1.71)):
            screw(m,BASE+n*r+UP*y,n,w,UP,rng.random()*pi)
        if -.51<a<-.31 or .252<a<.893:
            continue
        p=BASE+177.8*n+UP*29
        axial('Dog seat',p,UP,[(-5,5.3),(-1,5.5),(1,5.3),(2,3.8),(5,3.8),(6,2.95)],m['olive'],16)
        ball('Rivet head',p+UP*6,2.97,m['gold'],12)
    # Threads of unworn fired colour show through the clear chips on the shoulder.
    flecks=[]
    for y0,a0 in [(29,-.16),(83,-.18),(108,.18),(76,-.584),(38,-.72),(82,.073)]:
        for i in range(63):
            h=y0+rng.gauss(0,2.5)
            a=a0+rng.gauss(0,.115)
            def point(u):
                y=h+u*.44+.26*sin(2*u+i)
                if y<36:r=179-(y-25)*2/11
                elif y<=74:r=177-(y-36)*12/38
                elif y<=87:r=165-(y-74)*12/13
                elif y<=93:r=153-(y-87)*21/6
                else:r=132-(y-93)*12/20
                delta=a+u*(.001+.005*(i%4))
                return BASE+UP*y+V((sin(delta),0,cos(delta)))*(r+.137)
            flecks.append([(*point(u),v) for u,v in [(0,.14),(.377,rng.uniform(.27,1.195)),(1,.08)]])
    many('Flaked gilt edges',flecks,.399,m['cord'],False,1)


def pumps(m):
    for i,angle in enumerate((-.47,-.37)):
        n=V((sin(angle),0,cos(angle)))
        def loc(distance,height):
            return BASE+n*distance+UP*height
        for y,radius,h in ((26,11,14),(51,7.77,7.54),(109,9.3,9),(173,10.7,10)):
            p=loc(181 if y<70 else 153,y)
            post('Pipe seat',p-UP*(h*.57),p+UP*(h*.514),radius+.77,m['brass'],.93,8)
            for sign in (-1,1):
                rim('Gland thread',p+UP*sign*(h*.56),UP,radius,.92,m['olive'],32)
                rim('Compression ring',p+UP*sign*(h*.67),UP,radius-.46,.69,m['gold'],32)
        post('Piston rod',loc(153,116),loc(153,173),6.23,m['gold'],.6)
        for y in (119,122,158,168):
            rim('Piston seat',loc(153,y),UP,6.65,1.06,m['bronze' if y==119 else 'brass'],32)
        for y in (62,67):
            rim('Bind',loc(181,y),UP,5.25,.44,m['olive'],20)
    p=BASE+V((-68,179,141))
    for height,radius in ((5,5.8),(10,4.7),(27,3.7),(31,4.1),(35,5.21)):
        post('Pressure union',p+UP*height,p+UP*(height+2),radius,m['gold'],.421,20)
    # A bent return line behind the twin plungers, with a square clevis.
    u=BASE+V((-113,132,88))
    wire('Reservoir line',[u+V((i*3.4,34*sin(i*pi/27),21*sin(i*pi/25))) for i in range(26)],3.49,m['copper'])
    for k in (-1,1):
        p=u+V((6*k,37,8))
        box('Valve fork',p,(4,18,23),m['olive'],2)
    post('Valve pin',u+V((-13,39,9)),u+V((13,39,9)),3.66,m['gold'],.72,16)


def index(m):
    # Move the pinion to a projecting outrigger to reveal the blackened
    # plate behind the teeth. The axle rotates with its hub and retainer.
    p=BASE+V((51,167,35))
    q=BASE+V((79,167,36))
    j=tilt(24)
    xf=Matrix.Translation(q) @ j.to_4x4() @ Matrix.Translation(-p)
    delta=FIT @ xf @ FIT.inverted()
    for part in group('01').objects:
        if part.name.split('.')[0] in ('Escapement housing','Bushing','Tooth','Spoke','Drive screw'):
            part.matrix_world=delta @ part.matrix_world
    n=j@FRONT
    side=j@RIGHT
    def at(x,y,z):
        return q+j@V((x,y,z))
    post('Winding spindle',BASE+UP*167,q,15,m['bronze'],1.2)
    post('Pinion bed',at(-12,-34,15),at(12,-34,15),12,m['olive'],1.83)
    for x in (-17,17):
        p0=at(x,-35,15)
        post('Foot of the bracket',p0-UP*8,p0+UP*12,6.8,m['brass'],1)
        rim('Gusset fillet',p0-UP*4,UP,7.4,1.7,m['gold'],32)
    post('Dark pinion plate',at(0,0,40),at(0,0,41),31.45,m['blackwood'],.265)
    for z,r,t,key in ((1,31,1,'bronze'),(11,32.4,1,'gold'),(15,32.4,.57,'gold'),
                     (35,32,1.26,'olive'),(42,30,.97,'gold'),(43,23,.78,'brass'),
                     (53,11.6,1.43,'brass'),(55,10,.89,'olive'),(59,9,.65,'gold')):
        rim('Beaded gear edge',at(0,0,z),n,r,t,m[key],72)
    strokes=[]
    for i in range(96):
        a=tau*i/96
        d=side*cos(a)+UP*sin(a)
        u=at(0,0,44)
        strokes.append([u+d*(19.8 if i%4==0 else 21.3),u+d*22.4])
    many('Pitch markings',strokes,.265,m['gold'],False,0)
    # Hexagonal retainer and a small dark cabochon at the spindle end.
    post('Lock nut',at(0,0,59),at(0,0,66),8.36,m['brass'],1.07,6)
    post('Axle button',at(0,0,65),at(0,0,69),5.41,m['gold'],.96,32)
    post('Garnet',at(0,0,68),at(0,0,71),3.84,m['bind5'],.53,12)
    wire('Spring keeper',[at(28,-31,30),at(34,-10,30),at(34,18,30),at(22,31,30),
          at(-22,31,30),at(-34,18,30),at(-34,-31,30)],2.71,m['brass'])
    a=-.76
    c=at(0,0,49)
    d=side*sin(a)+UP*cos(a)
    orth=n.cross(d)
    pts=[c+offset*d+width*orth+n*e for e in (0,1.27) for offset,width in ((8,-2.16),(26,0),(8,2.16))]
    mesh('Winding index',pts,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],m['gold'])


def spout(m):
    a=tilt(48)
    center=BASE+a@FRONT*165
    pos=lambda x,y,z:center+a@V((x,y,z))
    n=a@FRONT
    for side in (-1,1):
        for y in (31,86):
            screw(m,pos(side*58,y,35),n,2.87,UP,.45*y)
        for y in (28,78):
            s=pos(side*62,y,29)
            post('Guide shoe',s-UP*3,s+UP*4,4.7,m['brass'],.66,16)
        q=pos(side*67.3,58,-1)
        axis=a@RIGHT*side
        post('Drive plate',q-axis,q+axis*1.27,20.36,m['coalbrass'],.55,48)
        rim('Drive plate lip',q+axis*2,axis,19,1.17,m['brass'],48)
        for i in range(3):
            u=q+axis*2.7+UP*14*sin(tau*i/3)+n*14*cos(tau*i/3)
            screw(m,u,axis,1.55,UP,.56)
        post('Rewind axle',q+axis,q+axis*7,8,m['gold'],1.27,8)
        post('Recessed crank',q+axis*7,q+axis*9,4,m['bronze'],.46,8)
        # Repeated roller guide with curved corners just inside the die.
        pts=[pos(side*57,28,40),pos(side*57,70,40)]
        pts.extend(pos(side*(38+19*cos(t*pi/30)),70+22*sin(t*pi/30),40) for t in range(16))
        pts.append(pos(0,92,40))
        wire('Return lip',pts,1.6,m['gold'])
    for y,h,z,w,t,key in [(28,29,44,124,3.16,'olive'),(38,39,44,93,2.74,'brass'),
                          (59,60,48,103,1.17,'bronze'),(88,89,47,101,1.48,'brass')]:
        post('Press rail',pos(-w/2,y,z),pos(w/2,h,z),t,m[key],.25)
    for x in (-44,-27,28,44):
        screw(m,pos(x,85,49),n,1.72,UP,.8+x)
    for x in (-56,-24,24,56):
        screw(m,pos(x,100,14),UP,2.34,n,x*.174)
    for i in range(9):
        x=-38+5*i
        post('Steam vent',pos(x,44,42),pos(x,52,42),1.2,m['bronze'],.41,12)


def hood(m):
    # An open, rolled mouth around the feed. Keep the spool and both
    # rollers in view through the arched opening above the steam.
    r=tilt(48)
    datum=BASE+r@FRONT*165
    at=lambda x,y,z:datum+r@V((x,y,z))
    def path(d):
        return [(-82-d,24),(-82-d,68)]+[
            ((-42 if k<9 else 42)-(40+d)*cos(a),68+(43+d)*sin(a))
            for k,a in enumerate(j*pi/16 for j in range(17))]+[(82+d,68),(82+d,24)]
    def bridge(d,z):
        return [at(x,y,z) for x,y in path(d)]
    for j,d in enumerate((0,5)):
        rows=[bridge(d,z) for z in (-22,12,17,19)]
        n=len(rows[0])
        verts=[p for row in rows for p in row]
        faces=[(q,q+1,q+1+n,q+n) for a in range(3) for q in range(a*n,(a+1)*n-1)]
        mesh('Enamel return',verts,faces,m['blue' if j else 'bronze'],True)
    grid0=bridge(0,19)
    grid1=bridge(5,19)
    mesh('Face of the arch',grid0+grid1,[(i,i+1,i+1+len(grid0),i+len(grid0))
         for i in range(len(grid0)-1)],m['brass'],True)
    for d,z,t,key in ((0,19,1.77,'gold'),(5,19,2.13,'gold'),(2.56,19.5,.689,'olive'),
                      (5.7,7,.79,'brass')):
        wire('Steam hood',bridge(d,z),t,m[key])
    for s in (-1,1):
        for y in (28,43,65):
            screw(m,at(s*84.57,y,21.4),r@FRONT,1.86,UP,.47*y)
        for h,v in ((23,2.05),(27,1.05)):
            post('Hood shoe',at(s*88,h,13),at(s*66,h,32),v,m['brass'],.61)
    wire('Lower lip',[at(x,24,17+11*sin(pi*(x+83)/166)) for x in range(-83,84,2)],2.3,m['gold'])
    # Spun, double-stepped landing under the enamel. Both radii are
    # dressed down at the lower shoulder and carried round the return.
    section0=[(1,182),(1,193),(3,196),(7,196),(9,193),(11,192),(24,185),
              (26,184),(28,184),(30,181),(30,178),(25,177),(15,178)]
    axial('Outer skirt',BASE,UP,section0,m['brass'],256,True)
    for h,v,radius,key in [(2.8,196,.95,'gold'),(7.5,195.6,1.29,'gold'),(10,193,.8,'bronze'),
                           (23,185,1.31,'gold'),(28,183,1.93,'gold'),(31,179.1,.81,'olive')]:
        rim('Turned shoe',BASE+UP*h,UP,v,radius,m[key],240)
    for i in range(-18,19):
        az=i*pi*2/57+.016
        n=FRONT*cos(az)+RIGHT*sin(az)
        at0=BASE+UP*16.6+n*189.62
        screw(m,at0,(n+UP*.47).normalized(),2.14,RIGHT*cos(az)-FRONT*sin(az),i*1.74)


def worn_enamel(m):
    # The press was spun in eight passes. Work in the flat development of
    # each conical sheet, then lay the chipped edges back onto its profile.
    # The densest losses are where a hand rests while drawing out a chart.
    rng=Random(17041)
    profile=[(18,177),(25,179),(36,177),(74,165),(87,153),(93,132),(113,120),(125,118)]

    def at(a,h,lift):
        for (u,r),(v,s) in zip(profile,profile[1:]):
            if u<=h<=v:
                d=r+(s-r)*(h-u)/(v-u)+lift
                return BASE+UP*h+V((sin(a),0,cos(a)))*d
        raise ValueError(h)

    colours=('brass','cord','bronze','gold')
    groups={k:([],[]) for k in colours}
    for center,base,span,slope,count in ((.122,104,.071,.32,37),(-.39,78,.109,.19,32),
                         (-.51,33,.093,-.061,23),(-.343,107,.078,-.24,17),(.265,75,.108,-.199,37),
                         (-.93,52,.076,-.26,27),(.144,56,.061,.41,18),(.164,32,.16,-.024,18)):
        for _ in range(count):
            angle=center+rng.gauss(0,span)
            h=base+(angle-center)*149*slope+rng.gauss(0,3.8)
            h=max(25,min(118,h))
            r=.248+2.041*rng.random()**3
            length=r*rng.uniform(1,2.4)
            key=rng.choices(colours,weights=(4,4,2,3))[0]
            pts,tris=groups[key]
            p=len(pts)
            pts.append(at(angle,h,.273))
            n=rng.randrange(6,11)
            for i in range(n):
                theta=tau*i/n
                dx=length*cos(theta)*rng.uniform(.441,1.31)
                dy=r*sin(theta)*rng.uniform(.537,1.46)
                pts.append(at(angle+dx/151,h+dy+dx*slope,.173))
                tris.append((p,p+i+1,p+(i+1)%n+1))
    for k,(pts,faces) in groups.items():
        mesh('Gilt under the cobalt',pts,faces,m[k],False)

    # Dry hairline cracks split off the larger warm islands. They taper
    # into the glaze and stop at the two rolled brass mouldings.
    lines=[]
    for i in range(84):
        a=rng.uniform(-1.26,.355)
        h=rng.uniform(34,75)
        step=rng.uniform(-.45,.32)
        path=[]
        for j in range(9):
            path.append((*at(a,h,.053),.07+.88*sin(pi*j/8)))
            h=max(27,h+step+rng.uniform(-.71,.66))
            a+=rng.uniform(.002,.015)
        lines.append(path)
    many('Craquelure',lines,.118,m['blackwood'],False,1)


def build(m):
    with section('16 · Winding and print works'):
        collets(m)
        worn_enamel(m)
        pumps(m)
        index(m)
        spout(m)
        hood(m)
    transform(group('16'),BASE,0,BASE,SIZE)
