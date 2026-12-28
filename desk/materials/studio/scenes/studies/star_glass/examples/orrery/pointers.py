"""Unlit pointing vanes and an alternative with formed links between the cups."""
from math import sin,pi
from library.trial.window import Finish
from . import receiver
from .vault import Z,point,front

EDGES=tuple((i,i+1) for i in range(12) if i!=5)+((12,9),)


def plan():
    return [(x,y) for a,b in EDGES for x,y in ((a,b),(b,a)) if x!=2]


def vane(p,station,neighbour,start,end,n,r,reach=.254,half_width=.33):
    # The long axis is the azimuth of the other actual point, projected
    # onto the plane of this socket. The two sides of each vane have unequal
    # facets. No part of it is a lamp.
    chord=end-start
    forward=chord-n*chord.dot(n)
    length=forward.length*(.34 if neighbour==2 else reach)
    u=forward.normalized()
    v=n.cross(u)
    slope=.14*chord.dot(n)/chord.length
    initial=.611*r
    profile=[(-.74,-.118),(.73,-.118),(1.,-.052),(.97,.043),
             (.35,.165),(-.084,.176),(-.92,.083),(-1.,-.048)]
    vertices,faces=[],[]
    steps=16
    m=len(profile)
    for k in range(steps+1):
        t=k/steps
        run=(length-initial)*t
        width=.041+half_width*(1.-t)**.82
        bow=.013*run*sin(pi*t)
        rise=run*slope-.12*t*t
        center=start+u*(initial+run)+v*bow+n*(-1.079*r+rise)
        vertices.extend(center+v*(width*x)+n*(y*(1.-.77*t)) for x,y in profile)
        if k:
            j=(k-1)*m
            faces.extend((j+h,j+(h+1)%m,j+m+(h+1)%m,j+m+h) for h in range(m))
    faces.extend((tuple(reversed(range(m))),tuple(range(m*steps,m*(steps+1)))))
    p.solid(f'hand{station}.{neighbour}',vertices,faces,
            'warm-hand' if station<6 or station>=13 else 'blue-hand',smooth=True)


def fit(p,holes,stations,indices=None,reach=.254,half_width=.33,breaks=None):
    for slot,title,tone in [('warm-hand','gold sight',(.948,.63,.257,1.)),
                            ('blue-hand','pale sight',(.623,.819,.976,1.))]:
        g=Finish('Glass · '+title)
        polish=g.linear(g.grain((.58,.22,.37),2.3,.24),.176,.331)
        g.finish(tone,polish,1.)
        p.m[slot]=g.material
    positions={}
    if indices is None:
        indices=plan()
    for j,(index,h,r) in enumerate(stations):
        if index==52:
            continue
        _,n,end=receiver.centre(holes[index],h)
        positions[index]=end,n,r
        # The drawn glass fits a ferrule which flares up to a short seat
        # on the sphere. The front opening and its centre are untouched.
        throat=.092 if j%3 else .103
        shape=[(.39*r,-1.45*r),(.43*r,-1.39*r),(.43*r,-1.22*r),
               (.67*r,-1.16*r),(.705*r,-1.12*r),(.705*r,-.87*r),
               (.688*r,-.816*r),(.654*r,-.773*r),(.605*r,-.773*r),
               (.567*r,-.814*r),(.485*r,-.874*r),(.31*r,-.978*r),
               (throat,-1.029*r),(throat,-1.45*r)]
        p.band(f'guide{index}',n,shape,'satin' if index<6 or index>=13 else 'steel',end,64)
    x,y=holes[2][:2]
    positions[2]=point(x,y,front(x,y)-.33),Z,0.
    if breaks is not None:
        for i,(index,adjacent) in enumerate(indices):
            gap=breaks.get((index,adjacent))
            if gap:
                bridge(p,i,index,adjacent,positions,0.,gap[0])
                bridge(p,i,index,adjacent,positions,gap[1],1.)
            else:
                bridge(p,i,index,adjacent,positions,0.,1.)
        return
    for index,adjacent in indices:
        a,n,r=positions[index]
        vane(p,index,adjacent,a,positions[adjacent][0],n,r,reach,half_width)



def bridge(p,sequence,a,b,positions,lo,hi):
    """Press one facet down each side. Turn flat at each socket.

    An unbroken tie actually seats at both ends. At a break, both tips
    follow that same three-dimensional curve as far as the two stops.
    """
    left,na,ra=positions[a]
    right,nb,rb=positions[b]
    d=right-left
    ua=(d-na*d.dot(na)).normalized()
    ub=(d-nb*d.dot(nb)).normalized()
    c0=left+ua*.611*ra-na*1.079*ra
    c1=right-ub*.611*rb-nb*1.079*rb
    span=(c1-c0).length
    ma=ua*(c1-c0).dot(ua)
    mb=ub*(c1-c0).dot(ub)
    nominal=.244+(.037,.013,-.012,.025,.002)[sequence%5]
    profile=[(-.78,-.108),(.71,-.108),(1.,-.052),(.97,.032),
             (.36,.12),(-.097,.142),(-.91,.067),(-1.,-.042)]
    steps=max(21,round(span*(hi-lo)*3.2))
    m=len(profile)
    vertices,faces=[],[]
    for k in range(steps+1):
        frac=k/steps
        t=lo+(hi-lo)*frac
        u=1.-t
        centre=c0*(1.+2.*t)*u*u+ma*t*u*u+c1*(1.+2.*u)*t*t-mb*t*t*u
        normal=na.lerp(nb,t).normalized()
        across=normal.cross(ua.lerp(ub,t)).normalized()
        # A shallow camber between the ferrules catches a travelling
        # highlight. Both ends are tangent to their own retaining lips.
        bow=sin(pi*t)**2
        centre+=normal*(.038*span*bow)+across*((.12 if sequence%2 else -.14)*bow)
        half=nominal+.151*(1.-bow)**2
        strength=.87+.13*(1.-bow)
        if lo or hi<1:
            outer=frac if hi<1 else 1.-frac
            half=.062+(half-.062)*(1.-outer)**.74
            strength*=1.-.49*outer**2
        vertices.extend(centre+across*(x*half)+normal*(y*strength) for x,y in profile)
        if k:
            j=(k-1)*m
            faces.extend((j+h,j+(h+1)%m,j+m+(h+1)%m,j+m+h) for h in range(m))
    faces.extend((tuple(reversed(range(m))),tuple(range(m*steps,m*(steps+1)))))
    key=f'link{a}.{b}' if not lo and hi==1 else f'hand{a}.{b}' if not lo else f'hand{b}.{a}'
    p.solid(key,vertices,faces,'warm-hand' if a<6 or a>=13 else 'blue-hand',smooth=True)
