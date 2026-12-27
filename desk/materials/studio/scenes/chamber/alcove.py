"""Two nested arches and the upper sleeping berth at the west end."""
from math import sin, cos, pi, tau
from random import Random
from .craft import (V,UP,RIGHT,FRONT,box,ball,wire,post,axial,grid,section,clear,
                    solid,figured,many,rim,fillet,rose)


def vault(m,x,y,z,r,depth):
    # The underside is visible between the two mouldings. Offset the brass
    # beads away from the heavy wood torus so that they catch separate rims.
    at=lambda a,d,h=0:V((x-(r+h)*cos(a), y+(r+h)*sin(a),z-d))
    grid('West soffit',lambda u,v:at(pi*u,v*depth,-9),63,6,m['walnut'])
    for side in (-1,1):
        box('West jamb',(x+side*(r+13),(-731+y)/2,z-depth*.5),(40,731+y,depth),m['walnut'],4)
    for offset,d,rad,key in [(11,depth,27,'navy'),(-7,depth-8,5,'olive'),(23,0,36,'navy'),
                             (35,-31,5,'walnut'),(45,-25,3,'olive'),(-3,-25,4,'brass'),
                             (2,-25,7,'inkwood'),(16,-38,3,'olive')]:
        curve=[at(0,d,offset)-UP*(y+722)]
        curve.extend(at(pi*i/60,d,offset) for i in range(61))
        curve.append(at(pi,d,offset)-UP*(y+722))
        wire('West archivolt',curve,rad,m[key])
    for i in range(19):
        q=at(pi*i/18,-36,23)
        post('Arch fastener',q,q+FRONT*5,6.6,m['brass'],2,12)
    for side in (-1,1):
        for level,h in ((y,25),(y-22,9),(-602,62),(-552,13)):
            box('Impost block',(x+side*(r+24),level,z),(94,h,112),m['walnut' if h>16 else 'olive'],3)


def curtain(m):
    # The tie is at the narrowest point of each full-width panel. Change the
    # phase across a fold, with the largest flounce below the cord.
    for sign in (-1,1):
        def cloth(u,v):
            lift=.64+.36*abs(v-.266)
            part=abs(v-.29)
            slot=160-179*part**1.67
            if v<.29:
                slot-=39*(1-v/.29)**1.85
            w=63+144*part**.78
            fold=tau*(u*5+.38*v+.093*sin(15*u+4*v))
            x=-2134+sign*(slot+u*w+8*cos(v*5.1+u*3))
            return V((x,-629+932*v+9*cos(37*u), -3860+29*sin(fold)*lift+39*cos(pi*v*1.41)+9*sin(fold*1.93)))
        grid('Gathered curtains',cloth,108,58,m['woad'])
        for u,w in ((.002,3.8),(.037,2),(.079,1.1),(.98,1)):
            wire('Woven selvage',[cloth(u,j/110)+FRONT*1.3 for j in range(111)],w,m['cord'])
        for v in (.274,.284,.297):
            wire('Loop of cord',[cloth(i/80,v)+FRONT*4 for i in range(81)],3,m['cord'])
        end=cloth(.03,.284)+FRONT*22
        wire('Knotted tie',[cloth(.33,.282)+FRONT*22,end,end-UP*56+RIGHT*8*sign],4,m['cord'])
        axial('Silk tassel',end-UP*107+RIGHT*8*sign,UP,[(0,15),(35,8),(39,10),(43,7),(48,7)],m['cord'],18)
    def swag(u,v):
        fold=tau*(5*v+sin(pi*u)*.29)
        return (-2440+612*u,258+88*v-147*sin(pi*u)**.73+8*sin(fold),
                -3808+23*cos(fold)+81*sin(pi*u))
    grid('Festoon',swag,82,55,m['woad'])
    for v in (.013,.056,.116):
        wire('Valance fringe',[V(swag(i/99,v))+FRONT*2 for i in range(100)],3.5,m['cord'])


def berth(m):
    center=V((-2418,-510,-4366))
    for x in (-184,184):
        for z in (-270,270):
            p=center+V((x,-132,z))
            axial('Bed post',p,UP,[(0,18),(14,22),(22,18),(31,12),(92,14),(106,24),
                   (135,21),(142,14),(231,14),(244,23),(255,11)],m['walnut'],18)
            ball('Bed knop',p+UP*256,17,m['olive'],16)
    box('Berth',center,(405,85,609),m['chestnut'],15)
    for y in (-37,31):
        box('Bed rail',center+V((0,y,304)),(409,11,15),m['olive'],3)
    box('Mattress',center+UP*81,(399,101,611),m['linen'],36)
    for i in range(2):
        pillow=box('Linen pillows',center+V((22+19*i,154+47*i,-176+32*i)),(312-53*i,84,188),m['linen'],39)
        pillow.rotation_euler.x=-.19+i*.25
        pillow.rotation_euler.z=.12-.043*i
    def quilt(u,v):
        t=max(0,(v-.685)/.315)
        a=tau*(4.6*u+.37*v+.079*cos(17*u+13*v))
        lift=9*cos(a)+6*sin(12*u+9*v)+4*sin(44*u-27*v)
        x=(u-.5)*424
        y=137+lift+27*sin(6.7*v)-140*t**1.53-46*abs(u*2-1)**7
        z=-154+461*min(1,v/.685)+21*t**.3+t*(14*cos(a)+5*sin(37*u+v))
        return center+V((x,y,z))
    grid('Bed quilt',quilt,92,68,m['linen'])
    for v in (.856,.927,.944):
        wire('Blanket ticking',[quilt(i/99,v)+FRONT*2.7 for i in range(100)],2.3,m['cord' if v<.9 else 'cloth'])
    def runner(u,v):
        p=quilt(u,.36+.17*v)+UP*(6+4*sin(29*u-v*3))
        return p
    grid('Bunk runner',runner,72,17,m['cloth'])
    for v in (.1,.83):
        wire('Bed runner stitch',[runner(i/99,v)+UP*1 for i in range(100)],1.9,m['cord'])


def lantern(m):
    # A shielded oil light, just forward of the short bookcase.
    p=V((-2160,-179,-4040))
    axial('Oil reservoir',p,UP,[(0,9),(9,14),(18,26),(24,31),(28,29),(33,32),(39,32),
               (43,24),(49,19),(53,27)],m['olive'],32)
    axial('Lantern canopy',p,UP,[(119,32),(126,35),(130,32),(137,27),(154,10),(161,9)],m['brass'],36)
    for h in (34,48,122,134):
        rim('Lantern brass',p+UP*h,UP,32 if h!=48 else 27,2.7,m['gold'],32)
    for k in range(6):
        d=V((cos(tau*k/6),0,sin(tau*k/6)))
        post('Lantern mullion',p+UP*47+d*25,p+UP*120+d*30,2,m['gold'],.4,8)
    ball('Lantern wick',p+UP*80,(19,34,19),m['wick'],16)
    for i in range(13):
        rim('Lantern chain',p+UP*(169+13*i),FRONT if i%2 else RIGHT,9,2.3,m['brass'],12)
    wire('Lantern crook',[p+V((0,331,0)),p+V((0,351,3)),p+V((0,361,-19)),p+V((0,323,-207))],5,m['olive'])
    rng=Random(513)
    for side in (-1,1):
        box('Bedside stile',(-2160+side*94,-300,-4365),(13,682,233),m['walnut'],3)
    for j in range(5):
        h=-632+j*119
        box('Bedside shelves',(-2160,h,-4365),(185,12,233),m['chestnut'],2)
        box('Bedside edging',(-2160,h+4,-4248),(185,4,8),m['olive'],1)
        for k in range(7):
            height=rng.uniform(76,110)
            q=V((-2234+k*24,h+height*.5+7,-4317+rng.uniform(-7,7)))
            box('Bedside volumes',q,(21,height,116),m['bind'+str(rng.randrange(8))],2.7)
            for d in (.26,-.34):
                box('Book band',q+UP*d*height+FRONT*58,(20,4,2),m['cord'],.4)
    # A gilt picture frame above the pillows.
    for x in (-2500,-2343):
        q=V((x,-69,-4540))
        box('West portrait',q,(114,176,12),m['inkwood'],5)
        fillet('Miniature surround',q+FRONT*12,113,177,6,6,m['brass'])
        rose('Bedside star',q+FRONT*18,36,m['cord'],.26,thickness=3.1)


def build(m):
    clear('05','West arch','Fan vault','Bed curtains','Curtain tie','Thread','Silk border',
          'Bunk','Bedding','Rumpled linen','Pillow','Leg','Blanket seam','Step nosing',
          'Lantern rail','Wall shelf','Sconce','Wick','Bracket')
    with section('12 · Sleeping berth'):
        # Meet the facing at the underside of the western vault. Cut
        # through all the way to the soffit so that there is no slit of sky.
        grid('Over the door',lambda u,v:(-1881-251*cos(pi*u),219+251*sin(pi*u)+1839*v,-3190),62,4,m['wall'])
        box('West undercut',(-2118,476,-3256),(67,2408,185),m['walnut'],5)
        for w in (-2152,-2108):
            wire('Cut reveal',[(w,-723,-3152),(w,1270,-3152)],6,m['navy'])
        vault(m,-1881,219,-3158,223,341)
        vault(m,-2094,199,-3699,261,123)
        curtain(m)
        berth(m)
        lantern(m)
        for i in range(12):
            q=V((-2060,-635,-4392+i*108))
            box('West floorboard',q,(1471,15,106),m['chestnut' if i%3 else 'walnut'],2)
        for i in range(3):
            q=V((-1881,-649-i*35,-3103+i*112))
            box('Shallow step',q,(584,45,112),m['oak'],3)
            box('Worn brass nosing',q+V((0,20,53)),(588,6,10),m['olive'],2)
        for i in range(17):
            box('Floorboard',(-1960,-732,-2805+i*130),(2630,8,128),m['walnut' if i%4 else 'chestnut'],2)
