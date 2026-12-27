"""An upholstered reading chair, its travel shawl and the pedestal table."""
from math import sin,cos,pi,tau
from random import Random
from .craft import (V,UP,RIGHT,FRONT,group,section,transform,tilt,box,ball,wire,post,axial,grid,
                    many,rim,fillet,rose,mesh,figured,solid,clear)
from .library import cartonnage


def upholstery(m):
    # The arm roll and the padded wing share the same centre line. Each
    # diamond is pulled into the backing at four brass-covered buttons.
    skin=m['leather']
    trim=m['gut']
    for i in (-1,1):
        for j in (-1,1):
            q=V((i*148,0,j*136))
            axial('Turned foot',q,UP,[(0,28),(14,31),(27,29),(43,18),(55,23),(59,23),
                  (85,18),(240,29),(283,26),(321,43),(387,43)],m['walnut'],24)
            for y in (17,51,275):
                rim('Gilt ferrule',q+UP*y,UP,25,3,m['brass'],32)
    box('Carved apron',(0,383,0),(409,90,418),m['walnut'],24)
    box('Seat rail',(0,418,0),(403,79,406),skin,25)
    for y in (358,372,409,428):
        wire('Skirt cord',[(-203,y,-193),(-203,y,168),(-191,y,194),(-160,y,207),
             (157,y,207),(189,y,195),(202,y,163),(202,y,-193)],3.2,m['cord' if y==372 else 'gut'])
    box('Seat cushion',(0,495,61),(305,100,339),skin,44)
    for y in (468,517):
        wire('Box cushion piping',[(-151,y,-82),(-151,y,194)]+[
            (-117-34*cos(j*pi/30),y,194+34*sin(j*pi/30)) for j in range(16)]+[
            (117+34*sin(j*pi/30),y,194+34*cos(j*pi/30)) for j in range(16)]+[(151,y,-82)],2.3,trim)
    box('Cushioned back',(0,612,-173),(362,386,114),skin,51).rotation_euler[0]=-.167
    def quilt(x,y):
        a,b=pi*(x/77+(y-534)/92),pi*(x/77-(y-534)/92)
        tuft=abs(sin(a)*sin(b))**.476
        z=-91-(y-541)*.183+23*tuft+11*(x/166)**2
        return V((x,y,z))
    grid('Diamond tuck',lambda u,v:quilt(323*(u-.5),496+286*v),187,158,skin)
    for j in range(6):
        for i in range(-4,5):
            if (i+j)%2:
                continue
            p=quilt(i*38.5,534+j*46)
            ball('Button welt',p+FRONT*1.6,6.6,m['gut'],12)
            ball('Covered tack',p+FRONT*4.3,5.1,m['cord'],12)
    # Piping folds around a shallow arch at the top of the back.
    def crest(u):
        return V((-168+336*u,774+11*sin(pi*u),-151-8*sin(pi*u)))
    line=[crest(i/75) for i in range(76)]
    wire('Back roll',line,23,skin)
    wire('Piped top',[p+UP*17+FRONT*16 for p in line],3.2,trim)
    wire('Carved crest',[p+UP*22-FRONT*6 for p in line],10,m['chestnut'])
    for k in (-1,1):
        q=V((k*169,0,0))
        def wing(t):
            return q+V((k*(8+20*t**4),503+263*t,-16-47*t+46*t**6))
        def edge(t,r):
            return wing(t)+FRONT*r-RIGHT*k*11
        path=[wing(i/36) for i in range(37)]
        wire('Rolled wing',path,41,skin)
        ball('Ear',path[-1],(42,41,46),skin,24)
        wire('Wing piping',[edge(i/60,39.7) for i in range(61)],2.8,trim)
        wire('Wing edging',[wing(i/60)+RIGHT*k*39+FRONT*14 for i in range(61)],5.2,m['chestnut'])
        for i in range(14):
            p=edge(.063+i*.068,41)
            ball('Nailhead',p,3.8,m['brass'],10)
        # Side gussets transition from the wing to the rolled arm.
        def flank(u,v):
            p=wing(v)
            return p+V((k*(21+9*sin(u*pi)),8*sin(u*pi),-145*u-24*v*u))
        grid('Wing panel',flank,24,44,skin)
        wire('Wing crest',[flank(i/32,.97)+UP*20 for i in range(33)],17,skin)
        box('Armrest',q+V((0,523,20)),(94,206,415),skin,42)
        box('Reeded arm front',q+V((0,508,214)),(66,169,36),m['walnut'],17)
        box('Tooled leather front',q+V((0,522,225)),(54,151,31),skin,15)
        def spool(u):
            return q+V((k*(8+9*sin(pi*u)),614+8*cos(u*tau)-14*sin(pi*u),-138+357*u))
        wire('Arm roll',[spool(j/60) for j in range(61)],49,skin)
        p=spool(1)
        ball('Scroll',p,(49,49,31),skin,32)
        axial('Carved scroll',p,FRONT,[(18,46),(24,49),(26,47),(29,44),(31,39),
              (33,32),(33.5,10)],m['chestnut'],64)
        rim('Turned beading',p+FRONT*27,FRONT,46,2.4,m['cord'],60)
        rim('Inner roll',p+FRONT*34,FRONT,32,3.3,trim,60)
        post('Leather roundel',p+FRONT*32,p+FRONT*37,30,skin,2.1,36)
        ball('Stud',p+FRONT*37,5.5,m['brass'],12)
        for t in range(19):
            v=V((cos(t*tau/19),sin(t*tau/19),0))
            ball('Scroll stud',p+FRONT*34+38*v,3,m['brass'],10)
        for sign in (-1,1):
            wire('Arm welting',[spool(j/40)+RIGHT*sign*44+UP*21 for j in range(41)],2.7,trim)
            wire('Carved arm rail',[q+V((sign*32,y,233+6*sin(y*.02))) for y in range(414,616,8)],4,m['chestnut'])
            for y in range(433,598,28):
                ball('Nail',q+V((sign*23,y,241)),3.48,m['brass'],10)


def wrap(m):
    # Warp direction follows the throw down over the roll and into the air.
    # The raised embroidery and fringe share the exact same deformed cloth.
    def at(u,v,lift=0):
        a=(u-.5)*2
        t=max(0,(v-.51)/.49)
        r=min(1.,t/.39)*pi*.5
        fall=max(0,(t-.39)/.61)
        phi=tau*(u*4.1-.119*sin(4*v)+.14*v)
        fold=8*cos(phi)+3*cos(phi*1.77)+2.4*sin(u*39+v*5)
        x=-180+u*192-94-12*t+6*cos(6*v+u)
        y=691-66*abs(a)**2+15*cos(6*v)-63*(1-cos(r))-92*fall+7*sin(6*u)*fall
        z=19+211*min(v,.51)/.51+61*sin(r)+6*fall
        return V((x,y+(lift+fold)*cos(r),z+(lift+fold)*sin(r)+3.5*sin(7*u+v)))
    rug=grid('Woven indigo',at,137,111,m['cloth'])
    hem=rug.modifiers.new('Folded edge','SOLIDIFY')
    hem.thickness=2.1
    hem.offset=-1
    for v in (.054,.087,.897,.933,.969):
        wire('Gold braid',[at(i/123,v,1.66) for i in range(124)],1.83 if v==.933 else 1.18,m['cord'])
    for u in (.012,.037,.963,.988):
        wire('Border',[at(u,i/95,1.43) for i in range(96)],1.39,m['cord'])
    stitches=[]
    for u,v in ((.222,.781),(.623,.792),(.841,.648),(.412,.514),(.111,.56),(.651,.295)):
        for i in range(8):
            a=pi*i/4
            radius=1 if i%2==0 else .6
            w=.173 if v>.71 else .116
            h=.102 if v>.71 else .064
            stitches.append([(*at(u+w*radius*cos(a)*j/13,v+h*radius*sin(a)*j/13,3.41),2.02*(1-j/13)+.1)
                             for j in range(14)])
    many('North stars',stitches,2.137,m['cord'],False,1)
    rng=Random(22)
    fringes=[]
    for i in range(47):
        p=at(i/46,1)
        drift=rng.uniform(-7,1)
        h=rng.uniform(37,54)
        for j in range(3):
            fringes.append([(*(p+V((drift*t+2.6*cos(j*2.08+t*9),-t*h,3*t+2.71*sin(j*2.08+t*7)))),
                       1-t*.27) for t in [k/6 for k in range(7)]])
    many('Knotted tassels',fringes,1.39,m['linen'],False,0)


def table(m):
    rng=Random(29)
    p=V((211,-735,-2226))
    axial('Small table',p,UP,[(0,108),(22,119),(33,99),(44,48),(63,33),
       (118,15),(442,14),(481,12),(536,22),(558,27),(569,61),(578,81),
       (582,98),(592,93),(598,103),(616,103),(618,102)],m['walnut'])
    axial('Pedestal sleeve',p,UP,[(170,16),(183,21),(193,16),(455,16),(483,25),(492,16),
                              (554,21),(566,36),(572,36)],m['brass'])
    for h,r,t,k in ((448,17,3,'bronze'),(462,19,3,'gold'),(496,19,2,'bronze'),
                    (559,28,2.6,'gold'),(583,97,3.7,'brass'),(600,103,2.3,'brass'),(617,102,2.7,'olive')):
        rim('Patera trim',p+UP*h,UP,r,t,m[k],56)
    y=618
    for i,(w,h,d,k,a) in enumerate(((138,19,107,0,7),(129,23,103,4,0),(118,18,98,2,-12),(83,27,73,3,-7))):
        q=p+V((sin(i*7)*4,y,cos(i*3)*6))
        cartonnage(m,rng,q,w,h,d,tilt(a),m['bind'+str(k)])
        y+=h


def build(m):
    clear('07')
    with section('17 · Reader’s chair'):
        upholstery(m)
        wrap(m)
    transform(group('17'),(491,-735,-2098),16)
    with section('18 · Books in use'):
        table(m)
