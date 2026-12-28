"""One optical assembly inside the original glass. One Studio unit is 1 mm."""
from math import cos, sin, tau, pi, radians, hypot
import bpy
from mathutils import Vector
from scenes.studies.star_glass import study as base
from scenes.studies.star_glass.parts import Parts, direction, profile
from scenes.studies.star_glass.examples.vitreous import study as held
from . import materials, vault, almanac
from .vault import X, Y, Z, O, point, front

VARIANTS = ('vault','rete','orbit','spark','flute','lapped','eclipse','chart','almanac')
DEFAULTS = {**held.DEFAULTS,'interior':'almanac'}
PAIR = [O+Vector(offset) for offset in ((-27,-2,30),(59,29,30))]


def resolve(settings=None):
    if settings is None:
        settings = {}
    if not isinstance(settings,dict):
        raise ValueError('Expected a flat settings object')
    kind=settings.get('interior',DEFAULTS['interior'])
    if type(kind) is not str or kind not in VARIANTS:
        raise ValueError(f'Choose interior from {VARIANTS}')
    return {**base.resolve({k:v for k,v in settings.items() if k!='interior'}),'interior':kind}


def light(p, old, i, sizes=((3.48,1.86),(2.77,1.42)), lens=None):
    center = PAIR[i]
    # The outer 11.90 mm ball, four seats, four fingers and both optical
    # centres come from the original assembly. Only the optical stack changes.
    old['stars.binary'+str(i)].data.materials[0] = p.m['south' if i else 'north']
    if lens:
        lens(p,center,i,sizes[i][0],'amber' if i else 'ice')
    else:
        p.bead('mantle'+str(i),center,sizes[i][0],'amber' if i else 'ice',72)
    p.bead('source'+str(i),center-Z*.28,sizes[i][1],'ember' if i else 'hot',64)
    # Back mirror, pierced collar and a terminal for the lead from the dish.
    body=[(-11.82,2.65),(-11.54,2.93),(-10,2.93),(-9.75,3.54),(-8.8,3.81),
          (-7.52,6.15),(-6.3,7.23),(-5.96,7.6),(-4.5,7.6),(-4.27,7.93),
          (-3.92,7.93),(-3.73,7.4),(-1.83,7.4),(-1.4,7.14),(-1.4,6.09),
          (-2.82,5.75),(-4.8,4.35),(-5.96,2.89),(-6.55,1.71),(-6.68,.78)]
    p.turn('mirror'+str(i),Z,body,'satin',center,steps=144)
    p.ring('shoulder'+str(i),center-Z*4.68,Z,7.51,.34,'gold',112)
    p.band('neck'+str(i),Z,profile(7.37,7.61,-3.56,-1.89,.1),'deep',center,128)
    p.ring('coupling'+str(i),center-Z*10.54,Z,2.94,.37,'steel',86)


def post(p,key,xy,top,rad=1.38):
    """Feed from a boss following the curved face of the rear mask."""
    x,y=xy
    seat=point(x,y,front(x,y))
    z=(O-seat).normalized()
    hub=seat+z*2.15
    p.turn('foot'+key,z,[(-.33,rad*2.14),(.08,rad*2.33),(.47,rad*2.33),
                         (.68,rad*2.01),(1.2,rad*2.01),(1.73,rad*1.52),(2.46,rad*1.37)],
           'bronze',seat,steps=88)
    p.ring('footrim'+key,seat+z*.48,z,rad*2.18,.21,'gold',64)
    axis=top-hub
    h=axis.length
    assert h>11
    p.turn('stem'+key,axis,[(-.64,rad),(1,rad*1.26),(3,rad*1.26),(4,rad),
               (h-6,rad*.81),(h-5.3,rad*1.17),(h-4,rad*1.17),(h-3.8,rad*1.24),
               (h-3.35,rad*1.24),(h-3,rad),(h,rad)],'satin',hub,steps=56)
    p.ring('lead'+key,hub+axis.normalized()*2.2,axis,rad*1.23,.14,'steel',64)


def sight(t):
    # A bent side-emitting lead terminates on the two lamp bodies. A real bow
    # towards the viewer makes its projection change against the star mask.
    a,b=PAIR
    start=a+X*7.19-Z*2.68
    end=b-X*7.19-Z*2.68
    v=sin(pi*t)
    return start.lerp(end,t)+Y*(6.61*v)+Z*(19.5*v*v)


def fibre(p):
    # A closed tube with a transported cross-section and clean end faces.
    count,steps=24,156
    points=[sight(i/steps) for i in range(steps+1)]
    verts,faces=[],[]
    for i,here in enumerate(points):
        tangent=(points[min(i+1,steps)]-points[max(i-1,0)]).normalized()
        u=Z.cross(tangent).normalized()
        v=tangent.cross(u)
        verts.extend(here+.29*direction(u,v,360*j/count) for j in range(count))
        if i:
            k=i*count
            faces.extend((k-count+j,k-count+(j+1)%count,k+(j+1)%count,k+j)
                         for j in range(count))
    faces.extend((tuple(reversed(range(count))),tuple(range(k,k+count))))
    return p.solid('ephemeris',verts,faces,'route',smooth=True)


def transit(p,broken=False,lens=None):
    lead=fibre(p)
    if broken:
        from .spark import break_lead
        break_lead(lead,p)
    for i in (0,1):
        a,b=sight(i),sight(i+(.021 if i==0 else -.021))
        h=(b-a).length
        station=.49
        collar=[(-.18,.66),(.09,.87),(.58,.87),(.67,.78),(1.04,.78),(1.21,.55),(h,.48)]
        if broken:
            # Sit the retaining wire in a turned relief past the socket wall.
            station=.754
            s=h*station
            collar=[(-.18,.66),(.09,.87),(s-.29,.87),(s-.21,.78),(s-.15,.78),
                    (s-.105,.69),(s-.067,.658),(s+.067,.658),(s+.105,.69),
                    (s+.15,.745),(s+.21,.745),(s+.26,.537),(h,.48)]
        p.turn('ferrule'+str(i),b-a,collar,'satin',a,steps=56)
        p.ring('lock'+str(i),a+(b-a)*station,b-a,.76,.12,'steel',56)
    for i in range(1,26):
        t=.015+.97*i/26
        major=i%5==0
        q=sight(t)
        size=1.085 if major else .565
        slot='fifth' if major else 'pip'
        if major and lens:
            lens(p,i,q,(sight(t+.002)-sight(t-.002)).normalized())
            continue
        if broken and not major:
            size=(.44,.635,.413,.524)[i%5-1]
            slot='half' if i%5 in (1,3) else 'pip'
        p.bead('minute'+str(i),q,size,slot,36)
        if major:
            a=(sight(t+.002)-sight(t-.002)).normalized()
            for j in (-1,1):
                p.ring(f'division{i}.{j}',q+a*(j*.99),a,.385,.17,'gold',32)


def rete(p):
    """A dished star field overlaid with a single inclined skeleton rule."""
    c = point(2,5,-12)
    u=direction(X,Y,21)
    v=direction(X,Y,111)*cos(radians(55))-Z*sin(radians(55))
    n=u.cross(v)
    r=67.
    p.band('year',n,profile(r-2.15,r+2.15,-1.21,1.21,.29),'satin',c,448)
    p.band('yearface',n,profile(r-1.11,r+1.11,1.17,1.42,.09),'deep',c,448)
    for j in (-1,1):
        p.ring('yearwire'+str(j),c+n*1.18,n,r+1.71*j,.29,'gold',360)
    verts,faces=[],[]
    stations=(64,132,249)
    for a in range(0,360,3):
        if min(abs(a-b) for b in stations)<1.86:
            continue
        d=direction(u,v,a)
        across=n.cross(d)
        j=len(verts)
        length=1.97 if a%15==0 else .86
        verts.extend(c+d*(r+1.+x)+y*across+z*n for z in (1.36,1.48)
                     for x,y in [(-length,-.104),(0,-.104),(0,.104),(-length,.104)])
        faces.extend((j+i,j+(i+1)%4,j+(i+1)%4+4,j+i+4) for i in range(4))
        faces.extend([(j+3,j+2,j+1,j),(j+4,j+5,j+6,j+7)])
    p.solid('calibration',verts,faces,'pale',.035)
    for j,a in enumerate(stations):
        d=direction(u,v,a)
        t=c+d*r
        x,y=(t-O).dot(X),(t-O).dot(Y)
        post(p,'orbit'+str(j),(x,y),t,1.)
        p.pin('rivets'+str(j),t+n*1.28,t+n*1.89,1.52,'gold',.17)
        p.pin('centres'+str(j),t+n*1.84,t+n*2.2,.72,'steel',.12)
    for i,a in enumerate((41,99,151,234,319)):
        d=direction(u,v,a)
        across=n.cross(d)
        length=(13,9,16,11,13)[i]
        t=c+d*(r-1.92)
        outline=[(0,-2.62),(2.3,-1.53),(length,-.37),(length+.3,.1),
                 (length,.51),(3.8,1.05),(1.47,1.9),(0,3.5)]
        p.prism('finger'+str(i),t,-d,-across,outline,-.6,.64,'gold',.13)
        p.ring('bezel'+str(i),t-d*length,n,1.79,.44,'satin',52)
        p.bead('register'+str(i),t-d*length,1.5,'port2' if i%2 else 'port',40)


def build(m,settings=None):
    """Drop-in for the upper assembly. The outer mechanism and dial stay original."""
    values=resolve(settings)
    kind=values.pop('interior')
    root=held.build(m,values)
    root['interior']=kind
    old={o['pieceId']:o for o in root.children_recursive if 'pieceId' in o}
    # These are disposable pieces of this new instance only. Preserve the
    # original dial, shell, complete carrier, bead centres, clips and seats.
    removed=[o for k,o in old.items() if o['partId']=='stars' and not
             k.startswith(('stars.binary','stars.reticle','stars.ray'))]
    bpy.data.batch_remove(ids=removed)
    p=Parts(materials.stocks(),root,'stars',O)
    terminals=(52,) if kind in ('eclipse','chart') else ()
    if kind=='almanac':
        terminals=(52,14,15)
    holes=vault.mask(p,clean=kind in ('spark','flute','eclipse','chart','almanac'),
                     terminals=terminals,layout=almanac.layout if kind=='almanac' else None)
    vault.rim(p)
    vault.pads(p,old['globe.shell'])
    if kind in ('spark','flute','eclipse','chart','almanac'):
        from . import spark,flute,eclipse
        if kind=='almanac':
            from . import pointers,margin
            eclipse.mount(p,old,holes,light,post,transit,PAIR,almanac.STATIONS,margin.reflector)
            pointers.fit(p,holes,almanac.STATIONS,almanac.EDGES,breaks=almanac.BREAKS)
            margin.finish_pair(p,old)
        else:
            selected={'spark':spark,'flute':flute,'eclipse':eclipse,'chart':eclipse}[kind]
            selected.mount(p,old,holes,light,post,transit,PAIR)
            if kind=='chart':
                from . import pointers
                pointers.fit(p,holes,eclipse.POINTS)
        return root
    if kind in ('orbit','lapped'):
        from . import orbit
        if kind=='lapped':
            from .receiver import polish
            dish,=(o for o in root.children_recursive if o.get('pieceId')=='stars.vault')
            polish(dish)
        orbit.bind(p)
        for i in range(2):
            light(p,old,i,orbit.SIZES)
        orbit.carrier(p,PAIR,post)
        orbit.hood(p)
    else:
        for i,xy in enumerate(((-49,-24),(58,11))):
            light(p,old,i)
            post(p,str(i),xy,PAIR[i]-Z*11.54)
    transit(p)
    if kind=='rete':
        rete(p)
    return root
