"""An open table-cut crystal. The plane of the table faces the reader.

Each facet sends a different sliver of the room back to the eye. A thin
crown-glass shell keeps the binary visible without making it self-luminous.
"""
from math import sin,cos,pi,tau,radians,sqrt
from random import Random
from library.trial.window import Finish, basis
from .workshop import (UP, FRONT, RIGHT, V, EYE, many, ball, wire, axial, post,
                       tilt, rim, mesh)
from .instrument import CENTER, dial


def polished(label,tone,reflection,through,glitter):
    g=Finish(label)
    glass=g.node('BsdfGlass',(*tone,1),.027,1.43).outputs[0]
    trans=g.node('BsdfTransparent',(*through,1)).outputs[0]
    spec=g.node('BsdfAnisotropic',(*reflection,1),.043).outputs[0]
    glancing=g.node('Fresnel',1.45).outputs[0]
    edge=g.linear(glancing,.73,glitter,True)
    result=g.node('MixShader',g.linear(glancing,.68,.069,True),trans,glass).outputs[0]
    g.wire(g.out.inputs['Surface'],g.node('MixShader',edge,result,spec).outputs[0])
    return g.material


def chamber(m):
    c=CENTER
    normal=(EYE-c).normalized()
    right=UP.cross(normal).normalized()
    top=normal.cross(right).normalized()
    materials=[
        polished('Pale sapphire',(.52,.635,1.),(.571,.681,1.29),(.789,.857,1.),.064),
        polished('Azurite',(.39,.605,.976),(.313,.424,.842),(.693,.758,1.),.159),
        polished('Ice',(.73,.861,1.),(.931,.868,1.18),(.857,.913,1.),.296),
        polished('Sunstone',(.922,.741,.393),(1.75,.847,.311),(.97,.881,.83),.364),
        polished('Table',(.69,.78,.991),(.416,.487,1.0),(.754,.815,.976),.013)]
    # The table spans the binary. Alternating crowns and kites pick up
    # sky and brass, then a short bevel between the two hemispheres.
    rng=Random(81)
    n=21
    rings=[(76.4,88,0),(99,64,.38),(114,33,.95),(119.5,3,.54),
           (119.5,-2,.54),(111,-39,.86),(94,-68,.23),(75,-87,.78)]
    vertices=[]
    for r,z,s in rings:
        for i in range(n):
            angle=tau*(i+s)/n+.026*sin(14*i)
            vertices.append(c+normal*z+r*(right*cos(angle)+top*sin(angle)))
    faces=[tuple(range(n)),tuple(reversed(range((len(rings)-1)*n,len(rings)*n)))]
    for j in range(len(rings)-1):
        for i in range(n):
            a=n*j+i
            b=n*j+(i+1)%n
            if j==3:faces.append((a,a+n,b+n,b))
            elif j in (0,1,4,6):faces.extend([(a,a+n,b),(a+n,b+n,b)])
            else:faces.extend([(a,a+n,b+n),(a,b+n,b)])
    shell=mesh('Telescope crystal',vertices,faces,materials[0])
    for mat in materials[1:]:shell.data.materials.append(mat)
    for i,polygon in enumerate(shell.data.polygons):
        polygon.material_index=4 if i<2 else rng.choice([0,0,1,1,2,2,3,3])
    # Thin, incomplete wheel marks on a handful of polished facets.
    lines=[]
    for j in (0,1,2):
        for i in range(n):
            if rng.random()>.43:continue
            a,b=vertices[j*n+i],vertices[j*n+(i+1)%n]
            lines.append([(*a,.02),(*a.lerp(b,.35),1),(*b,.08)])
    many('Lapping edge',lines,.134,m['dust'],False,1)
    def route(t):
        return c+V((-23+88*t,-4+31*t+8.94*sin(pi*t),14+11*sin(pi*t)))
    for t in (0,1):
        center=route(t)
        ball('Binary',center,6.1 if t else 6.34,m['star'],48)
        for k,r in [(UP,12),(RIGHT,21)]:
            wire('Diffraction',[(*(center-k*r),.02),(*center,1),(*(center+k*r),.02)],.18,m['star'])
    for i in range(1,26):
        ball('Transit point',route(i/26),.59 if i%5 else .947,m['dust'],10)
    specks=[]
    for _ in range(982):
        x,y,z=(rng.uniform(-1,1) for _ in range(3))
        q=V((x,y,z))
        if q.length < 1:
            p=c+q*102
            specks.append([(*p,rng.uniform(.25,1.42)),(*(p+RIGHT*rng.uniform(.22,.47)),.25)])
    many('Pin lights',specks,.264,m['dust'],False,1)

def mount(m):
    c=CENTER
    chamber(m)
    axis=V((-.656,-.042,.753)).normalized()
    top=(UP-UP.dot(axis)*axis).normalized()
    normal=axis.cross(top).normalized()
    def span(t,r):
        return c+(cos(t)*axis+sin(t)*top)*r
    arc=[-1.534+i*2.731/122 for i in range(123)]
    for k in (-1,1):
        for r in (136,157):
            wire('Gilt yoke rail',[span(t,r)+k*10*normal for t in arc],1.36,m['gold'])
    rows=[span(t,r)+k*10*normal for t in arc for r,k in [(136,-1),(157,-1),(157,1),(136,1)]]
    sides=[(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j) for i in range(0,len(rows)-4,4) for j in range(4)]
    finish=m['navy'].copy()
    finish.name='Meridian enamel'
    finish.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.47
    yoke=mesh('Blue meridian',rows,sides+[(0,1,2,3),tuple(range(len(rows)-4,len(rows)))],finish,True)
    yoke.data.set_sharp_from_angle(angle=radians(40))
    for t in arc[2::8]:
        ball('Flush pin',span(t,147)-normal*10,2.1,m['brass'],14)
    # Hairline division marks cut through the work-polished lip. They are
    # a little wider than those on the dial so they read across the desk.
    n,u,v=basis((-.241,.884,.367))
    ticks=[]
    for i in range(120):
        angle=i*tau/120
        pt=c+166.074*(u*cos(angle)+v*sin(angle))
        d=(11.27 if i%5==0 else 6.37 if i%2==0 else 3.36)
        ticks.append([(*(pt+n*5.79),1.21),(*(pt+n*(5.79-d)),.621)])
    many('Engraved scale',ticks,.496,m['black'],False,1)
    # A thin orbit keeps the stars clear. Graduations sit on just one wide ring.
    dial(c,(-.241,.884,.367),166,14.2,4.2,m['brass'],m['black'],120)
    dial(c,(.251,.361,.749),138,1.86,2.54,m['gold'],m['black'])
    dial(c,(.394,.91,.223),142,1.08,1.41,m['gold'],m['black'])
    dial(c,(.21,-.37,.91),129,1.8,2.1,m['brass'],m['black'])
    for k in (-1,1):
        n=axis*k
        post('Bearing axle',c+n*111,c+n*170,2.66,m['brass'])
        axial('Retaining button',c,n,[(115,7),(119,12),(124,12),(127,6),(131,6),(132,9)],m['gold'])
    axial('Vernier',c,axis,[(117,13),(125,18),(128,25),(151,25),(154,29),(160,29),(163,25),
                    (166,21),(168,13),(171,10),(196,10),(198,8),(214,8)],m['bronze'])
    for z,r,w in [(129,26,4),(150,29,6),(160,25,4),(193,14,4),(201,16,10),(215,9,3)]:
        post('Knurled nut',c+axis*z,c+axis*(z+w),r,m['brass'],.7)
    for z in range(202,212,2):
        rim('Knurl',c+axis*z,axis,16,.47,m['gold'],48)
    finial=span(arc[-1],150)
    stem=(finial-c).normalized()
    axial('North cap',finial,stem,[(-12,11),(0,14),(6,13),(9,6),(14,6),(16,11),
          (23,11),(26,4),(30,2)],m['brass'])
    rim('Crown ferrule',finial+stem*18,stem,11.27,1.17,m['gold'],64)
    rim('Crown ferrule',finial+stem*22,stem,11.48,1.36,m['gold'],64)
    ball('Pole',finial+stem*29,3.92,m['gold'])
    # Hairline scoring on the turned knob. A midnight glint reads the facets.
    _,u,v=basis(axis)
    marks=[]
    for i in range(52):
        a=tau*i/52
        q=c+15.93*(u*cos(a)+v*sin(a))
        marks.append([q+axis*201.25,q+axis*210.25])
    many('Turned bearing',marks,.211,m['bronze'],False,1)
    # An offset escapement riding the transect between the two bearings.
    hinge=c+V((157,-84,-21))
    a=c+V((-93,-6,103))
    b=c+V((17,-57,114))
    wire('Transit axis',[a,b,hinge],2.14,m['gold'])
    wire('Counterpoise arm',[c+V((119,-63,0)),hinge,hinge+V((-21,-64,2))],2.2,m['brass'])
    post('Lock',hinge-8*FRONT,hinge+9*FRONT,9,m['gold'])
    ball('Cap',hinge+10*FRONT,5,m['bronze'])
    axial('Counterweight',hinge,(-21,-64,2),[(50,6),(54,14),(55,18),(84,18),(86,16),(87,5)],m['brass'])
    arm=V((-21,-64,2)).normalized()
    for height in (55,56.9,82,84):
        rim('Turned lip',hinge+arm*height,arm,18.1,1.074,m['gold'])
    post('Counterweight face',hinge+arm*85,hinge+arm*86,13.2,m['olive'])
    post('Weight stem',hinge+arm*22,hinge+arm*54,3.8,m['bronze'])
    for h in (23,26,47):
        rim('Collar',hinge+arm*h,arm,4.24,1.3,m['brass'])
