"""A return from the actual core through six broad flutes and their narrow valleys."""
from math import cos, sin, tau

import numpy as np
from library.trial.window import Finish
from . import speculum as optic
from . import spark
from .orbit import diffuse_core
from .materials import phosphor
from .vault import X,Y,Z,O

SIZES=((2.03,optic.SOURCE[0]),(2.29,optic.SOURCE[1]))


def surfaces(p):
    # Keep both exterior surfaces, the feed and every transit graduation.
    # Only the bodies *inside* the 11.90 mm glass envelopes change.
    spark.surfaces(p)
    p.m.update({
        'ice':diffuse_core('lampblue',(.11,.54,1.),SIZES[0][0],.273),
        'amber':diffuse_core('honey', (1.,.53,.125),SIZES[1][0],.247),
        'hot':phosphor('small white filament',(.72,.93,1.),8.3),
        'ember':phosphor('small gold filament',(1.,.851,.62),7.8),
    })
    for i,colour in enumerate(((.184,.477,.762,1.),(.753,.412,.138,1.))):
        g=Finish('Glass · pressed fluted return '+str(i))
        polish=g.linear(g.grain((.48,.21,.56),2,.33),.061,.124)
        g.finish(colour,polish,1.)
        p.m['speculum'+str(i)]=g.material


def reflector(p,q,i,radius,slot,surface=optic.section):
    """Press a 0.145 mm foil with opposed polished faces and a bore."""
    p.bead('mantle'+str(i),q,radius,slot,72)
    n,m=288,26
    radii=np.linspace(*optic.RIM,m)
    angles=np.arange(n)*tau/n
    h=surface(radii[:,None],angles[None,:],i)
    verts=[]
    for depth in (0.,.145):
        for j,r in enumerate(radii):
            for k,phi in enumerate(angles):
                verts.append(q+float(r)*(X*cos(phi)+Y*sin(phi))+Z*float(h[j,k]-depth))
    faces=[]
    length=n*m
    for j in range(m-1):
        for k in range(n):
            a=n*j+k
            b=n*j+(k+1)%n
            faces.append((a,a+n,b+n,b))
            faces.append((a+length,b+length,b+n+length,a+n+length))
    for k in range(n):
        l=(k+1)%n
        a,b=k+length-n,l+length-n
        faces.append((k,l,l+length,k+length))
        faces.append((b,a,a+length,b+length))
    return p.solid('foil'+str(i),verts,faces,'speculum'+str(i),smooth=True)


def mount(p,old,holes,light,post,transit,pair):
    surfaces(p)
    for i,v in enumerate(pair):
        light(p,old,i,SIZES,reflector)
        u=v-O
        post(p,str(i),(u.dot(X),u.dot(Y)),v-Z*11.54,1.01)
    transit(p,broken=True)
    from . import receiver
    receiver.tips(p,holes)
