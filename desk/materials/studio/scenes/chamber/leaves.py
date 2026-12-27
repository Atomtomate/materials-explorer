"""Potted heartleaf vine and an oxalis by the clerestory."""
from math import sin,cos,pi,tau
from random import Random
import bpy
from mathutils import Matrix
from .craft import V,UP,RIGHT,FRONT,axial,ball,grid,many,wire,post,rim,figured,solid,tilt
from ..trial.pigment import Binder


def foliage():
    paints=[]
    for name,dark,light,back in [
        ('Shadow leaf',(.002,.011,.014),(.027,.084,.043),(.074,.141,.029)),
        ('Midrib green',(.012,.036,.014),(.089,.161,.037),(.262,.292,.039)),
        ('Apical bud',(.087,.113,.008),(.297,.357,.043),(.539,.515,.037)),
        ('Bronze tip',(.101,.032,.006),(.281,.105,.017),(.391,.123,.009))]:
        sheet=figured(name,dark,light,(9,14,9),.357,.126,0,.187)
        g=Binder(sheet)
        g.put('Sheen Weight',.13)
        g.put('Sheen Tint',(*light,1.))
        returned=g.out.inputs['Surface'].links[0].from_socket
        green=g.node('BsdfTranslucent',(*back,1)).outputs[0]
        g.wire(g.out.inputs['Surface'],g.node('MixShader',.39,returned,green).outputs[0])
        paints.append(sheet)
    vein=solid('Leaf stalk',(.263,.277,.051),0,.41)
    edge=solid('New margin',(.513,.447,.072),0,.34)
    return paints,vein,edge


def cachepot(m,p,r,y):
    # The saucer is flush with the top board. A foot keeps the pot off the water.
    axial('Tray',p,UP,[(0,.8*r),(5,r),(8,r),(12,.93*r),(12,.87*r),(6,.8*r)],m['olive'])
    axial('Jardinière',p,UP,[(5,.66*r),(14,.66*r),(18,.62*r),(y-17,r),(y-16,r*1.07),
                             (y+3,r*1.07),(y+5,r),(y+4,.91*r),(y-6,.91*r)],m['blue'])
    for h,v in [(15,.66),(y-17,1.032),(y-4,1.076),(y+3,1.05)]:
        rim('Cachepot gilding',p+UP*h,UP,v*r,1.91,m['gold'],48)
    post('Moss',p+UP*(y-8),p+UP*(y-5),.91*r,m['bind3'],1,48)


def ivy(m,materials):
    paints,vein,edge=materials
    rng=Random(5137)
    p=V((-218,757,-2662))
    cachepot(m,p,93,136)
    veins=[]
    eyes=[]
    margins=[]
    leaders=[]
    # Work in the tilted case coordinates. A run of long stems falls
    # forward over the crown. Each leaf is offset from its own node.
    camera=tilt(-29)@FRONT
    across=tilt(-29)@RIGHT
    for i in range(24):
        angle=i*tau/24+.11
        trailing=i in (3,4,5,6,7,8,9,10,11)
        reach=rng.uniform(185,245) if trailing else rng.uniform(118,193)
        h=rng.uniform(76,144)
        d=V((cos(angle),0,sin(angle)))
        drop={3:461,4:734,5:303,6:301,7:511,8:688,9:892,10:541,11:402}.get(i,rng.uniform(105,209))
        root=p+UP*128+d*rng.uniform(6,49)
        def stem(t):
            turn=min(1.,t*1.79)
            pt=root+d*reach*sin(turn*1.61)+UP*(h*sin(pi*turn)-drop*t**2)
            if trailing:
                # The cornice projects 118 mm beyond the pot centre.
                pt.z=max(pt.z,p.z+219*sin(turn*1.61))
            return pt+across*(9*sin(t*11+i+1)+7*sin(t*16+i))
        leaders.append([(*stem(k/31),1.3-k*.029) for k in range(32)])
        steps=5+int((reach+drop)/69)
        for j in range(1,steps+1):
            t=(j+rng.uniform(-.17,.17))/steps
            o=stem(t)
            side=1 if (i+j)%2 else -1
            aim=(across*(side*rng.uniform(.31,1.18))+camera*rng.uniform(-.33,.723)
                 +UP*(rng.uniform(-1.07,.567)-t*(.307 if trailing else .17))).normalized()
            direction=aim.cross(camera).normalized()
            normal=direction.cross(aim).normalized()
            q=o+aim*14+UP*4
            w=rng.uniform(16.2,29.3)*(1.-max(0,t-.724)*.961)
            roll=(rng.random()-.5)*.81
            angle=rng.uniform(2.21,3.01)
            fold=rng.uniform(.07,.49)
            def blade(u,v):
                # Scallop the two lobes, groove the vein and roll back the dry tip.
                r=2*v-1
                width=sin(pi*u)**.613*(1.657-1.312*u)
                length=u*angle-(.14+.787*abs(r))*max(0,1-2.69*u)**1.37
                shift=roll*.37*sin(u*pi)
                light=fold*(1-abs(r))+.134*abs(r)**6+.11*sin(4*pi*u+roll)*abs(r)
                return (q+aim*w*length+direction*w*(width*r+shift)+
                    normal*w*(width*light+roll*r*u+.49*u**3)-UP*w*u**2*.98)
            tone=rng.choices([0,1,2,3],[.58,.36,.04,.02] if t<.69 else [.31,.42,.217,.053])[0]
            grid('Heartleaf',blade,14,9,paints[tone])
            veins.append([(*o,1.82),(*q,1.28)]+[(*(blade(k/11,.5)+normal*.33),1.51-.123*k) for k in range(12)])
            for j0 in (0,1):
                for a in (.195,.351,.51,.634):
                    eyes.append([(*(blade(a+u*.247,.5+(j0-.5)*.891*u**.84)+normal*.19),1.12-.961*u)
                                 for u in (0,.25,.5,.75,1)])
            if tone>0 or rng.random()>.62:
                v=1 if direction.x>0 else 0
                margins.append([(*(blade(u/14,v)+normal*.17),.083+sin(pi*u/14)**.81) for u in range(15)])
    many('Climbing stems',leaders,2.38,paints[1],False,1)
    many('Midribs',veins,.657,vein,False,1)
    many('Branches from vein',eyes,.29,vein,False,0)
    many('Lemon edge',margins,.926,edge,False,1)


def clover(m,materials):
    paints,vein,edge=materials
    p=V((363,757,-2688))
    cachepot(m,p,54,78)
    rng=Random(816)
    for i in range(19):
        u=V((cos(2.479*i),0,sin(2.479*i)))
        o=p+UP*68+u*24
        l=rng.uniform(53,99)
        h=rng.uniform(-5,62)
        path=[o+u*l*t+UP*(76*t*(1-t)+h*t) for t in (k/9 for k in range(10))]
        wire('Sorrel stalk',path,1.27,vein)
        for j in range(3):
            a=tilt(j*120)@u
            d=UP.cross(a)
            def heart(t,v):
                k=2*v-1
                return path[-1]+a*34*t+d*k*15*sin(t*pi)**.66+UP*(8*sin(pi*t)-13*t+7*abs(k)*t)
            grid('Sorrel',heart,10,4,paints[rng.choice((0,1,1,2,2))])


def build(m):
    materials=foliage()
    before=set(bpy.context.scene.collection.objects)
    ivy(m,materials)
    root=V((-218,757,-2662))
    small=Matrix.Translation(root) @ Matrix.Diagonal((.811,.711,.803,1)) @ Matrix.Translation(-root)
    bpy.context.view_layer.update()
    for part in bpy.context.scene.collection.objects:
        if part not in before:
            part.matrix_world=small @ part.matrix_world
    clover(m,materials)
