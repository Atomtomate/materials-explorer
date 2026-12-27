"""An almanac rolled through a worn brass die and laid across the writing desk."""
from math import sin, cos, pi, tau, radians
from random import Random
from .workshop import RIGHT, UP, FRONT, V, tilt, many, ball, box, post, grid, wire, axial, rim
from .instrument import BASE
from library.trial.window import Finish


def vapour(p):
    # Small low-pressure jet spilling out at the side of the press.
    g=Finish('Spent steam')
    g.tree.nodes.remove(g.bs)
    x,y,z=g.node('SeparateXYZ',g.object).outputs
    strand=g.grain((22,21,17),3.7,.76)
    curl=g.grain((31,39,39),2.3,.52)
    dz=g.add(z,g.linear(curl,14,-7))
    dy=g.add(y,g.add(g.mul(x,.35),g.linear(strand,21,-10)))
    d=g.add(g.mul(dy,dy),g.mul(dz,dz))
    d=g.add(d,g.mul(g.mul(x,x),.14))
    weight=g.linear(d,-.0046,1,True)
    body=g.linear(strand,5.6,-2.61,True)
    depth=g.mul(g.mul(body,weight),.095)
    scatter=g.node('VolumeScatter',(.86,.87,1,1),depth,.19)
    # The filament in the mouth of the press backlights a suspended droplet.
    hot=g.node('Emission',(1,.646,.396,1),g.mul(depth,.189))
    g.wire(g.out.inputs['Volume'],g.node('AddShader',scatter.outputs[0],hot.outputs[0]).outputs[0])
    g.material.cycles.volume_step_rate=1.36
    obj=box('Boiler draught',p,(93,54,49),g.material)
    obj.visible_shadow=False


def tape(m):
    yaw=tilt(48)
    center=BASE+yaw@V((0,0,165))
    def point(x,y,z):
        return center+yaw@V((x,y,z))
    for name,y,z,w,h,d,r,mat in [
        ('Printing head',59,-2,134,85,69,13,'bronze'),('Bezel',60,25,131,75,19,9,'brass'),
        ('Throat',57,32,115,60,15,7,'black'),('Die',73,41,108,31,16,6,'gold'),
        ('Ink',73,46,99,20,10,5,'coal')]:
        box(name,point(0,y,z),(w,h,d),m[mat],r).rotation_euler[1]=radians(48)
    for x in (-58,58):
        for y in (32,86):
            ball('Die lock',point(x,y,36),2.31,m['gold'],16)
        axis=yaw@RIGHT
        p=point(x,73,4)
        post('Locking bolt',p-axis*10,p+axis*10,7,m['olive'])
    for x in (-37,0,37):
        post('Clamp',point(x,92,25),point(x,92,37),1.71,m['gold'])
    # Squared recess with a top flourish and two protective rollers.
    for sign in (-1,1):
        wire('Curved guide',[point(sign*67,23,12),point(sign*67,73,15)]+
            [point(sign*(67-21+21*cos(t*pi/24)),73+29*sin(t*pi/24),15) for t in range(13)]+
            [point(0,102,15)],1.89,m['gold'])
        post('Guide',point(sign*61,29,25),point(sign*61,76,25),2.6,m['brass'])
    a=point(0,73,47)
    # Continuous hand-torn silk paper. The transverse skew relaxes as the
    # letterpress releases the tape, then reverses where it bends over the edge.
    path=[a,a+yaw@FRONT*32,V((-128,1.3,155)),V((-95,1.3,177)),
          V((-63,1.3,198)),V((-16,25,215)),V((-4,7,244)),
          V((9,-13,272)),V((10,-79,274)),V((0,-134,257))]
    def warp(u,t):
        i=min(2,int(t*3))
        v=3*t-i
        a,b,c,d=path[3*i:3*i+4]
        p=a*(1-v)**3+b*3*(1-v)**2*v+c*3*(1-v)*v*v+d*v**3
        dx=(u-.5)*(81+4.4*sin(t*4.83))
        phi=.8378-1.11*min(1.0,1.48*t)**1.48+.134*sin(t*10)
        if i==2:phi=-.1985+.35*v
        p+=V((cos(phi)*dx,0,-sin(phi)*dx))
        # A soft ripple along the selvedge, a twisting fold and one high corner.
        p.y+=(.27+1.36*sin(t*pi)**2)*sin(9*u+15*t)+4.73*(.54-u)*sin(14*t)
        p.y+=10.5*sin(t*pi*1.52)**6*(u-.56)**2
        if t<.568:p.y=max(.64+.17*sin(15*u+14*t),p.y)
        return p
    def at(u,t,raise_by=0):
        p=warp(u,t)
        if not raise_by:return p
        d=warp(u,min(1,t+.002))-warp(u,max(0,t-.002))
        tang=warp(u+.001,t)-warp(u-.001,t)
        return p+d.cross(tang).normalized()*raise_by
    fabric=m['cloth'].copy()
    fabric.name='Indigo paper'
    thread=fabric.node_tree.nodes['Principled BSDF'].inputs
    thread['Specular IOR Level'].default_value=.073
    thread['Coat Weight'].default_value=.016
    paper=grid('Indigo almanac',at,29,226,fabric)
    thick=paper.modifiers.new('Silk paper','SOLIDIFY')
    thick.thickness=.18
    thick.offset=0
    many('Tape edge',[[at(u,j/161,.36) for j in range(162)] for u in (.008,.991)],.23,m['olive'])
    rng=Random(1707)
    groups=(
      ((.19,.027),(.54,.083),(.739,.071),(.644,.15),(.423,.158),(.07,.221)),
      ((.58,.226),(.71,.316),(.39,.375),(.17,.359),(.32,.288)),
      ((.22,.493),(.681,.428),(.483,.513),(.62,.61),(.74,.568),(.84,.683),(.36,.756)))
    dots=[]
    rays=[]
    for group in groups:
        for j,(u,v) in enumerate(group):
            radius=rng.uniform(.81,1.43)
            ball('Guiding print',at(u,v,.44),radius,m['foil'],9)
            if j%2==0:
                for i in range(4):
                    rad=.045*radius
                    rays.append([(*at(u,v,.43),1.43),(*at(u+cos(i*pi/2)*rad,v+sin(i*pi/2)*rad*.239,.46),.08)])
            if not j:continue
            u0,v0=group[j-1]
            n=round((((u-u0)*81)**2+((v-v0)*368)**2)**.5/3.36)
            for i in range(1,n):
                k=i/n
                p=at(u0+k*(u-u0),v0+k*(v-v0),.41)
                dots.append([(*(p-.136*RIGHT),1.02),(*(p+.155*RIGHT),.922)])
    for i in range(480):
        p=at(rng.uniform(.022,.98),rng.uniform(.016,.86),.41)
        dots.append([(*p,rng.uniform(.24,.824)),(*(p+RIGHT*rng.uniform(.13,.41)),.27)])
    many('Fine gold dust',dots,.531,m['foil'],False,1)
    many('Suns',rays,.51,m['foil'],False,1)
    vapour(point(-65,42,61))
