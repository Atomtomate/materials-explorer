"""Fitted walnut library. Each projecting moulding has a shadow reveal."""
from math import sin, cos, pi, tau
from random import Random
import bpy
from .craft import (V,UP,RIGHT,FRONT,group,section,transform,tilt,box,ball,wire,post,axial,grid,
                    many,rim,fillet,rose,mesh,figured,solid)
from ..trial.workshop import circle
from . import leaves


def cartonnage(m,rng,origin,w,h,d,angle,finish):
    """Recumbent book, slightly inset leaves with a rounded fore-edge."""
    def part(label,x,y,z,width,height,depth,r,material):
        ob=box(label,origin+angle@V((x,y,z)),(width,height,depth),material,r)
        ob.rotation_euler=angle.to_euler()
    part('Page edges',0,h*.5,0,w-6,h-6,d-9,3,m['edge'])
    for y in (1.7,h-1.7):
        part('Cover board',0,y,0,w,3.4,d,1,finish)
    part('Flat spine',0,h*.5,d*.5-5,w,h,12,5,finish)
    for x in (-.43,-.385,.24,.31,.405):
        part('Cross band',x*w,h*.5,d*.5+1,2,h-2,2,.77,m['cord'])
    for k in range(2):
        part('Bookplate',-w*.04,h*(.45+.185*k),d*.5+1,w*(.27+.11*k),1.3,1,.25,m['olive'])
    for i in range(3):
        part('Gathered leaves',w*.5-3,h*(.24+.24*i),0,.8,.82,d-18,.2,m['cord'])


def volumes(m):
    # Work in the joiner's local coordinates so volumes stand on their own
    # shelf even after the whole cupboard is rotated toward the reader.
    rng=Random(7984)
    rows=[(62,201,-284,122),(224,362,-284,122),(384,520,-284,122),
          (544,671,-284,122),(62,201,158,424)]
    foil=[]
    for i,(base,top,left,right) in enumerate(rows):
        x=left
        while right-x>17:
            w=min(right-x,rng.uniform(21,46))
            h=(top-base)*rng.uniform(.623,.976)
            d=rng.uniform(118,201)
            z=rng.uniform(-2661,-2614)
            mid=x+w/2
            c=V((mid,base+h/2,z-d/2))
            mat=m['bind'+str(rng.choice((0,0,1,2,2,3,4,5,6,7)))]
            box('Boards',c,(w,h,d),mat,min(5,w/5))
            # The shallow convex spine and raised cords catch narrow glints.
            def face(u,v):
                return V((x+u*w,base+v*h,z+4.8*sin(u*pi)))
            grid('Spine',face,8,2,mat)
            for t in (.055,.102,.74,.886,.92):
                foil.append([face(k/10,t)+FRONT*.47 for k in range(11)])
            for t in (.159,.811):
                wire('Raised cord',[face(k/10,t) for k in range(11)],1.9,mat)
            if w>24:
                block=V((mid,base+h*.627,z+4.6))
                box('Morocco label',block,(.814*w,h*.144,1.8),m['blackwood' if rng.random()<.54 else 'bind5'],.69)
                for k in range(3):
                    a=block+UP*h*(.036-.036*k)+FRONT*1.41
                    n=w*rng.uniform(.15,.295)
                    foil.append([a-RIGHT*n,a+RIGHT*n])
                if rng.random()<.51:
                    a=face(.5,.334)+FRONT*.31
                    for k in range(4):
                        t=pi*k*.25
                        axis=RIGHT*cos(t)+UP*sin(t)
                        d0=6.9 if k%2==0 else 4
                        foil.append([(*(a-axis*d0),.09),(*a,1.68),(*(a+axis*d0),.09)])
            x+=w+rng.uniform(1,3)
    many('Foil stamping',foil,.77,m['cord'],False,1)
    for j in range(2):
        q=V((68+14*j,62+24*j,-2543))
        cartonnage(m,rng,q,105-j*14,24,81,tilt(-5+7*j),m['bind'+str(3+j)])


def cupboard(m):
    # Stepped plinth and fielded doors below a projecting writing ledge.
    box('Carcase',(65,-290,-2838),(775,638,363),m['blackwood'],6)
    for x in (-317,-98,142,443):
        box('Lower stile',(x,-305,-2641),(22,613,47),m['inkwood'],5)
        for k in (-1,1):
            box('Lower fluting',(x+k*6,-243,-2617),(2.6,471,4),m['navy'],1)
        box('Base cap',(x,-240,-2616),(26,16,6),m['walnut'],1.3)
    for i,(x,w) in enumerate(((-208,192),(22,212),(292,271))):
        c=V((x,-137,-2637))
        box('Cupboard door',c,(w,326,31),m['inkwood'],5)
        box('Door field',c+FRONT*15,(w-41,272,17),m['navy'],7)
        for inset,rad,key in [(21,6,'inkwood'),(33,2.1,'olive'),(45,5,'inkwood'),(58,1.6,'blackwood')]:
            fillet('Panel bead',c+FRONT*22,w-inset,326-inset,8,rad,m[key])
        xside=1 if i!=1 else -1
        for y in (-110,116):
            p=c+V((xside*(-w/2+6),y,22))
            box('Hinge',p,(9,47,9),m['coalbrass'],2)
            for dy in (-14,14):
                post('Hinge pin',p+UP*dy,p+UP*dy+FRONT*7,2.8,m['gold'],.94,10)
        pin=c+V((xside*(w*.5-20),81,32))
        post('Bail rosette',pin-FRONT*18,pin+FRONT*2,9,m['brass'],2,20)
        ball('Bail pin',pin+FRONT*6,5.4,m['gold'],12)
        rim('Bail pull',pin+V((0,-10,5)),FRONT,11,2.6,m['brass'],32)
        box('Kick panel',c-UP*317,(w,285,32),m['inkwood'],5)
        fillet('Kick moulding',c-UP*317+FRONT*19,w-29,247,7,5,m['navy'])
    for y,w,h,d,key in [(-317,782,21,448,'navy'),(-304,784,5,454,'blackwood'),
                         (40,821,22,487,'walnut'),(52,829,8,495,'chestnut'),
                         (57,818,10,480,'walnut'),(29,792,11,446,'inkwood'),
                         (21,789,5,447,'olive'),(47,829,3,496,'brass')]:
        box('Cabinet rail',(65,y,-2821),(w,h,d),m[key],min(h*.38,5))


def structure(m):
    box('Library back',(60,340,-2956),(781,690,59),m['walnut'],8)
    for x in (-311,139,446):
        box('Pier',(x,380,-2790),(31,636,361),m['inkwood'],3.8)
        box('Reed',(x,366,-2597),(29,615,46),m['walnut'],4)
        for off in (-11,11):
            post('Gold reveal',(x+off,83,-2573),(x+off,666,-2573),2.2,m['olive'],.5,12)
        for u in (-6,0,6):
            post('Quarter flute',(x+u,87,-2574),(x+u,654,-2574),3.7,m['inkwood'],1,12)
        for y,w,h,mat in ((73,41,20,'chestnut'),(83,46,5,'cord'),(91,37,8,'walnut'),
                          (648,37,7,'chestnut'),(658,44,11,'olive'),(670,52,10,'walnut')):
            box('Capital',(x,y,-2588),(w,h,w),m[mat],min(h*.23,2.36))
    for height in (224,384,544,683):
        x,w=(65,781) if height in (224,683) else (-88,454)
        box('Book shelf',(x,height-11,-2751),(w,22,333),m['walnut'],3)
        box('Ogee',(x,height-7,-2582),(w,12,12),m['chestnut'],3)
        box('Gold line',(x,height-11,-2575),(w,2.4,2.7),m['olive'],.74)
    for y,w,h,d,key in [(687,794,13,418,'walnut'),(698,813,8,442,'olive'),
                        (716,823,28,452,'inkwood'),(734,832,9,465,'chestnut'),
                        (741,843,4,473,'brass'),(750,851,14,482,'walnut')]:
        box('Dentil cornice',(65,y,-2785),(w,h,d),m[key],min(h*.36,4))
    for i in range(39):
        box('Dentil',(-329+i*20.8,704,-2551),(12,17,14),m['inkwood'],2)


def tellurium(m):
    # A true cavity with a barrel top. The small globe is held by two rings
    # above a turned stem. Agate specimens are faceted, with uneven ends.
    x=292
    a=lambda u:pi*u
    def roof(u,v):
        return V((x-134*cos(a(u)),414+134*sin(a(u)),-2580-336*v))
    grid('Niche soffit',roof,54,4,m['inkwood'])
    grid('Spandrel',lambda u,v:(x-134*cos(a(u)),414+134*sin(a(u))+(256-134*sin(a(u)))*v,-2594),
         44,2,m['inkwood'])
    box('Back of the niche',(x,390,-2821),(264,337,32),m['chestnut'],3.1)
    for k in range(7):
        xx=-90+k*30
        post('Niche reed',(x+xx,218,-2802),(x+xx,406+(126**2-xx**2)**.5,-2802),3,m['walnut'],1,12)
    for h,t,key in ((0,6,'walnut'),(8,3,'olive'),(18,3,'navy')):
        path=[V((x-134+h,227,-2579))]+[V((x-(134-h)*cos(a(j/47)),414+(134-h)*sin(a(j/47)),-2579))
                for j in range(48)]+[V((x+134-h,227,-2579))]
        wire('Arched heading',path,t,m[key])
    box('Specimen ledge',(296,219,-2590),(269,14,161),m['chestnut'],4.5)
    box('Specimen ledge bead',(296,218,-2509),(267,4,5),m['brass'],1.4)
    p=V((232,226,-2570))
    axial('Ebonised spindle',p,UP,[(0,47),(8,46),(11,32),(13,30),(19,16),(32,7),(46,9),(49,11)],m['blackwood'])
    for y,r,t in ((4,48,3),(13,31,2),(22,13,2),(41,10,2)):
        rim('Turned fillet',p+UP*y,UP,r,t,m['gold'],40)
    c=p+UP*109
    glass=figured('Oceans in amber',(.131,.048,.009),(.56,.198,.047),(16,28,19),.25,.4,.136,.07)
    ball('Amber tellurium',c,47,glass,32)
    spindle=V((.32,.93,-.15)).normalized()
    post('Globe axle',c-spindle*63,c+spindle*69,2.4,m['brass'])
    for sign in (-1,1):
        ball('Axle knob',c+spindle*sign*61,5,m['gold'],12)
    rim('Meridian',c,spindle.cross(RIGHT),61,3.2,m['brass'])
    rim('Tellurium horizon',c,UP,66,4,m['brass'])
    rim('Tellurium equator',c,spindle,48,1.25,m['gold'])
    many('Graticule',[circle(c,tilt(i)@FRONT,47.41,40) for i in range(0,180,22)],.54,m['olive'],True,0)
    crystal=solid('Cloud quartz',(.78,.515,.333),.031,.126,.42)
    inp=crystal.node_tree.nodes['Principled BSDF'].inputs
    inp['Transmission Weight'].default_value=.415
    inp['IOR'].default_value=1.548
    inp['Emission Color'].default_value=(1,.422,.151,1)
    inp['Emission Strength'].default_value=.093
    for i,(x,h,r,d) in enumerate(((321,47,19,-2544),(343,31,14,-2529),(359,76,15,-2595),
                                  (374,94,23,-2562),(397,52,16,-2541),(385,42,13,-2526))):
        q=V((x,226,d))
        pts=[q+V((r*cos(t)+k*(i-2)*5,k*h*.68,r*sin(t))) for k in (0,1) for t in (tau*j/6+i for j in range(6))]
        pts.append(q+V((3*(i-2)+5,h,2)))
        sides=[(j,(j+1)%6,(j+1)%6+6,j+6) for j in range(6)]
        faces=[(j+6,(j+1)%6+6,12) for j in range(6)]
        mesh('Cluster',pts,[tuple(reversed(f)) for f in sides+faces]+[tuple(range(6))],crystal,False)


def reading_light(m):
    # Small shielded deck light. Its reflector opens towards the observer.
    # A cantilevered shelf supports both this light and the two flat books.
    box('Pull-out tray',(0,55,-2544),(267,14,166),m['walnut'],4)
    for x in (-117,111):
        box('Bracket',(x,45,-2582),(14,9,117),m['brass'],2)
    box('Desk light rim',(0,55,-2460),(267,4,3),m['gold'],.94)
    p=V((-61,62,-2547))
    axial('Reservoir',p,UP,[(0,42),(6,45),(12,41),(14,32),(17,32),(28,22),(31,28)],m['olive'],48)
    for h,r,t in [(9,42,1.7),(27,27,1.83),(92,37,2.7),(98,35,1.67)]:
        rim('Deck light bead',p+UP*h,UP,r,t,m['gold'],36)
    ball('Amber wick',p+UP*59,(17,27,17),m['wick'],24)
    for j in range(4):
        d=V((cos(tau*j/4+.73),0,sin(tau*j/4+.73)))
        post('Safety cage',p+UP*16+d*31,p+UP*91+d*28,2.45,m['brass'],.7,12)
    axial('Cowl',p,UP,[(87,21),(91,39),(95,39),(102,28),(119,14),(124,13)],m['coalbrass'],32)
    rim('Lamp handle',p+UP*124,FRONT,11,2.4,m['brass'],24)
    for i in range(9):
        n=V((cos(i*pi/8),0,-sin(i*pi/8)))
        post('Reflector',p+UP*19+n*34,p+UP*89+n*32,7.83,m['gold'],.68,16)


def build(m):
    library=group('06')
    bpy.data.batch_remove(ids=list(library.objects))
    with section('13 · Library'):
        cupboard(m)
        structure(m)
        volumes(m)
        tellurium(m)
        reading_light(m)
        leaves.build(m)
    transform(group('13'),(-96,-117,-2825),29,(61,0,-2810))
