"""A stop on the deeper bead, tapering reflections and one physical transit crossing."""
from math import cos,sin
from library.trial.window import Finish
from . import folds,flute,spark,receiver,shade
from .orbit import diffuse_core
from .materials import marble
from .vault import X,Y,Z,O

SIZES=((1.88,folds.SOURCE[0]),(2.31,folds.SOURCE[1]))
RADII=folds.RADII
POINTS=tuple((index,h,r) for (index,h,_),r in zip(receiver.POINTS,RADII))+((52,33,1.293),)
POS={52:(13.06,26.49,-52.)}


def surfaces(p):
    spark.surfaces(p)
    p.m.update({
        'ice':diffuse_core('cold veil in crystal',(.14,.48,.935),SIZES[0][0],.348),
        'amber':diffuse_core('saffron veil in crystal',(.997,.57,.204),SIZES[1][0],.419),
        'hot':diffuse_core('pale core',(.78,.952,1.),SIZES[0][1],10.9),
        'ember':diffuse_core('hot core',(1.,.846,.604),SIZES[1][1],8.17),
        'north':marble('northern drop',(.41,.78,.994),.129,.017),
        'south':marble('southern drop',(.99,.835,.558),.108,.019),
    })
    for i,colour in enumerate(((.319,.595,.783,1.),(.806,.432,.172,1.))):
        g=Finish('Glass · dished return '+str(i))
        polish=g.linear(g.grain((.361,.212,.612),2.5,.34),.097,.158)
        g.finish(colour,polish,1.)
        p.m['speculum'+str(i)]=g.material
    # Each large station is a bored, self-luminous sleeve. The light from
    # the continuous fibre can enter its inner and outer curved surfaces.
    g=Finish('Glass · transit collar')
    body=g.node('BsdfGlass',(1.,1.,1.,1.),.067,1.485)
    body.distribution='MULTI_GGX'
    source=g.node('Emission',(1.,.693,.25,1.),1.082)
    tint=g.node('VolumeAbsorption',(1.,.702,.233,1.),.437)
    g.wire(g.out.inputs['Surface'],body.outputs[0])
    g.wire(g.out.inputs['Volume'],g.node('AddShader',source.outputs[0],tint.outputs[0]).outputs[0])
    p.m['sleeve']=g.material


def index(p,i,centre,axis):
    """Two crimped collars hold a bored globule over every fifth window."""
    r=1.085
    section=[(r*cos(t*.91/18),r*sin(t*.91/18)) for t in range(-18,19)]
    section.extend([(.63,.874),(.598,.88),(.415,.88),(.365,.83),
                    (.365,-.83),(.415,-.88),(.598,-.88),(.63,-.874)])
    p.band('minute'+str(i),axis,section,'sleeve',centre,72)
    stop=[(.347,.751),(.347,.867),(.549,.867),(.593,.892),
          (.593,.998),(.537,1.031),(.417,1.031),(.379,1.108),
          (.298,1.124),(.26,1.107),(.26,.798),(.29,.751)]
    for sign in (-1,1):
        p.band(f'division{i}.{sign}',axis*sign,stop,'gold',centre,64)


def reflector(p,q,i,radius,slot):
    flute.reflector(p,q,i,radius,slot,surface=folds.section)


def mount(p,old,holes,light,post,transit,pair,stations=POINTS,mirror=reflector):
    surfaces(p)
    for i,v in enumerate(pair):
        light(p,old,i,SIZES,mirror)
        u=v-O
        post(p,str(i),(u.dot(X),u.dot(Y)),v-Z*11.54,1.01)
    shade.lip(p,pair[0])
    transit(p,broken=True,lens=index)
    receiver.tips(p,holes,stations,POS)
