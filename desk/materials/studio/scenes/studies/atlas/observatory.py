"""The two facing nebula plates. Millimetres from the upper left of each leaf."""
from copy import copy
from math import cos, sin, log, radians, pi, tau, hypot
from random import Random

from .plates import (BLUE, BLACK, WHITE, RUST, UMBER, GROOVE, OCHRE,
                     _Cut, _bow, _arc, _field, _scroll)


def _vortex(p, y, angle, slope, phase):
    """Reserve a white eye inside two inked, feathered logarithmic arms."""
    ca, sa = cos(radians(angle)), sin(radians(angle))
    k = cos(radians(slope))
    b = _Cut(p, p.x, y)

    def project(x,z):
        return x*ca-z*sa*k, x*sa+z*ca*k

    for arm in (0, 1):
        rng = Random(134 + arm)

        def place(t,d):
            phi = arm*pi + phase + 3.17*log(.105+.895*t) + .042*sin(t*16+arm)
            w = 1.8 + 10.1*sin(pi*t)**.77
            r = 5.1 + t*51 + w*d
            return project(r*cos(phi),r*sin(phi))

        # A broad cut holds at table scale. The opposite banks of the same
        # cut have different kinds of shading at the scale of the engraving.
        upper = [place(i/200,.5) for i in range(201)]
        lower = [place(i/200,-.68) for i in range(201)]
        b.line(upper+lower[::-1], .23, BLACK, BLUE)
        for i in range(-11,13):
            d = i*.093
            start = rng.uniform(.03,.15)
            end = 1-.062*rng.random()
            bend = rng.uniform(0,tau)
            pts = []
            for j in range(159):
                t = start+(end-start)*j/158
                pts.append(place(t,d + .029*cos(bend+t*29)+rng.uniform(-.012,.012)))
            b.line(pts, max(.18,.95-.65*abs(d)), BLUE if i%4 else BLACK)
        for i in range(67):
            d = rng.uniform(-.85,.78)
            t = rng.uniform(.06,.85)
            b.line([place(t+j*.002,d) for j in range(rng.randint(9,65))],
                   rng.uniform(.17,.53),WHITE if i%3==0 else BLACK)
        for i in range(214):
            t = .19+i*.0037
            rise = rng.uniform(.84,1.22)
            b.line([place(t,.61),place(t+.01,rise)],.18, BLACK)
        for i in range(1340 if p.engraved else 330):
            t = rng.uniform(.04,.998)
            d = rng.gauss(0,.92)
            px,py = place(t,d)
            if hypot(px,py) < 56.8:
                c = WHITE if abs(d)<.53 else OCHRE if i%6==0 else BLUE
                b.dot(px,py,.08+.48*rng.random()**3,c)

    for i in range(28):
        r = 6+i*.28
        b.line([project(*pt) for pt in _arc(0,0,r,r)],.34 if i<17 else .17,BLUE)
    b.dot(0,0,6.27,BLUE)
    b.dot(0,0,5.25,WHITE,.21)
    for i in range(24):
        t = i*tau/24
        length = 9.7 if i%6==0 else 6.4 if i%3==0 else 4.52
        b.line([(r*cos(t),r*sin(t)) for r in (1.7,length)],.26,WHITE)
    p.star(p.x,y,7.3,WHITE)


def _dome(p):
    """Rotating shutter, brass refractor and the fixed masonry beneath it."""
    x,y = p.x+46,210
    b = _Cut(p,x,y)
    # Curved courses of ashlar, cornice and sill. Carry the masonry seams
    # under the windows, offset by half a stone on alternate rows.
    def lip(radius,v):
        return _arc(0,v,radius,1.36,0,pi)
    for row in range(10):
        v = 2+row*1.72
        b.line(lip(17,v),.16,GROOVE)
        for i in range(-4,5):
            t = (i+.5*(row%2))*pi/10
            u,h = 17*sin(t),v+1.36*cos(t)
            b.line([(u,h),(u,h+1.72)],.17,GROOVE)
    for k in (-1,1):
        for i in range(10):
            u = k*(17-.39*i)
            b.line([(u,2),(u,19)],.39 if i==0 else .17,UMBER)
    for t in (-1.10,-.55,0,.55,1.10):
        u,v,w = 16*sin(t),11+1.36*cos(t),2.13*cos(t)
        for i in range(3):
            r = w+.49*(2-i)
            b.line([(u-r,v+5)]+_arc(u,v,r,r,pi,tau,22)+[(u+r,v+5)],
                   .26,UMBER,BLACK if i==2 else WHITE)
        b.line([(u,v-w),(u,v+5)],.26,WHITE)
        b.line([(u-w,v+1),(u+w,v+1)],.23,WHITE)
        b.line([(u-w-1.6,v+5.4),(u+w+1.6,v+5.4)],.59)
    # Vertical cuts on the shadowed side of the hammered copper dome.
    b.line(_arc(0,0,17.6,17,pi,tau),.54,UMBER,WHITE)
    for i in range(-39,40):
        t = i*pi/80
        if -.93<t<-.6 and i%3:
            continue
        b.line([(17.6*sin(t)*sin(h),-17*cos(h)) for h in
                (j*pi/64 for j in range(33))],.15+.18*(i>12),GROOVE)
    for i in range(-5,6):
        t = i*pi/11
        b.line([(17.6*sin(t)*sin(h),-17*cos(h)) for h in
                (j*pi/64 for j in range(33))],.51,UMBER)
    # Open shutter, with the pier and tube visible against the dark slot.
    slit = (_bow((-1.7,-16.9),(-7,-16),(-13,-10),(-13.8,.4))+
            _bow((-4.6,1.2),(-4,-9),(1,-14),(3,-16.9)))
    b.line(slit,.94,WHITE,BLACK)
    b.line(slit,.34,UMBER)
    b.line([(-8,1),(-7,-5),(-4,-8)],1.9,OCHRE)
    for r in (2.7,1.75,.9):
        b.dot(-4,-8,r,WHITE)
        b.dot(-4,-8,r,UMBER,.45)
    # Axis goes through the centre of the printed field.
    d = hypot(46,91)
    def tube(a,h):
        return (91*a-46*h)/d,(-46*a-91*h)/d
    b.line([tube(-2,8),tube(-3,28),tube(3,28),tube(2,8)],.56,BLACK,WHITE)
    for i in range(-5,6):
        if i not in (-3,-2):
            b.line([tube(.34*i,8),tube(.55*i,28)],.26,UMBER)
    for h,w in ((9,2.4),(11,2.6),(18,3),(20,3.2),(24,3.5),(27,3.7),(28,3.7)):
        b.line([tube(-w,h),tube(w,h)],.63,BLACK)
    b.line([tube(a,28+h) for a,h in _arc(0,0,3.6,.88)],.37,UMBER,BLACK)
    b.line([tube(-2,28.3),tube(.6,28.3)],.27,WHITE)
    # Gallery and balusters, and the heavy line of the foundation.
    for i in range(-15,16):
        t = i*pi/30
        u,h = 19.5*sin(t),1.36*cos(t)
        b.line([(u,h+2.7),(u,h+5.7)],.46 if i%3==0 else .22)
    for r,h,w in [(18,0,.72),(18,.96,.46),(19.5,2.7,.45),(19.5,5.7,.65),
                  (18.7,6.6,.44),(18,18.3,.46),(19,19.1,.71),(20,20,.43)]:
        b.line(lip(r,h),w,UMBER)
    b.line([(-21.7,22),(21.7,22)],.52,BLACK)


def _legend(p, angle, slope, transit):
    x = p.x
    heading = copy(p)
    if p.engraved:
        _dome(p)
        # The fold is centred over the column of notes.
        heading.x -= 21
    _scroll(heading,200,29)
    p.text(heading.x,200,'OBSERVATIONS',5.58,RUST,745,.37)
    lines = (['The oval narrows.', 'The core remains bright.']
             if transit else ['Two arms leave the core.', 'Stars trace the outer turns.'])
    for i, line in enumerate(lines):
        p.text(heading.x,215+i*9,line,5.68,BLACK,730)
    p.line([(x-65,235),(x+65,235)],.44,OCHRE)
    p.text(x,243,f'Axis  {90-angle}°    ·    Inclination  {slope}°',6.6,BLUE,740,.18)
    p.text(x,252,'Position angle measured east from north.',4.6,BLACK,615)


def nebula(p, transit):
    """Draw the recto selected by the same settings as the facing chart."""
    angle, slope = (28,68) if transit else (-24,44)
    p.frame('XV' if transit else 'XIII', 'Oblique Disc' if transit else 'Spiral Nebula')
    _field(p,119,False,134 if transit else 89)
    _vortex(p,119,angle,slope,1.6)
    _legend(p,angle,slope,transit)
