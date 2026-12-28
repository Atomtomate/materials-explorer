"""One dressed spillway. Reference geometry stays in cascade.

The iron mouth receives the flow upstream of the crest. Each bank
interrupts the hard edge of the structure. A tapering rake of water
threads and terrace spray use the same gravity and nominal impact.
"""
from math import cos,sin,pi,tau,sqrt
from random import Random

from mathutils import Vector

from . import cascade as C
from .joinery import Hull,X,Y,Z,collection
from .spindrift import tide


def throat(metal,P,arch,boss,centre,bronze,copper,patina,gold):
    # The outer bronze return overlaps the real back of the lining. Only
    # the 1.55 m of painted inner recess appears beyond the copper flare.
    dark = C._finish('Recess behind the vanes',(.019,.046,.054),.44,.19,11,(.003,.009,.014))
    rim = [(1.18*cos(t),centre+1.18*sin(t)) for t in (i*pi/40 for i in range(41))]
    rim.extend([(-1.18,3.8),(1.18,3.8)])
    metal.sweep([[P(x,y,z) for x,z in rim] for y in (22.425,22.304)],dark)
    # A shallow cambered grille, sunk below the water line. The narrow
    # high edges catch the sky where the original plate returned a flat disc.
    for i in range(13):
        t = i*pi/12
        def spoke(r):
            theta = t+.335*(r-.17)
            w = .094-.067*r
            return [P(r*cos(theta+a),y,centre+r*sin(theta+a)) for a,y in
                    ((-w,22.274),(-w,22.179),(-.28*w,22.136),(w,22.188),(w,22.274))]
        # Ring in the tangent/axial plane. Flush rear edges seat in both rings.
        metal.sweep([spoke(.087+.115*j)[::-1] for j in range(7)],bronze if i%3 else copper)
    for r,w,mat in ((.727,.041,patina),(.74,.017,gold),(.433,.027,bronze),(.438,.01,copper)):
        arch(metal,mat,r-w,r,22.147 if mat in (patina,bronze) else 22.119,22.247)
    boss(0,22.272,centre,.194,.146,bronze)
    boss(0,22.141,centre,.155,.066,gold)
    boss(0,22.081,centre,.103,.071,patina)
    boss(0,22.027,centre,.067,.039,gold)
    for i in range(8):
        t = (i+.5)*pi/8
        boss(.926*cos(t),22.137,centre+.926*sin(t),.019,.025,gold)
    return 13


def terraces(s,m):
    """Build the terraces only after the parent has prepared its planting palette."""
    from .gardens import ivy,shrub
    from .paint import finish
    rng = Random(78312)
    u = rng.uniform
    group = collection(s,'Cistern roof and spring bank')
    h = Hull(group,m,'Water worn abutment')
    green = Hull(group,m,'Thrift at the spring')
    m.update({'wet':finish('Banded serpentinite',(.069,.154,.181),.26,.08,
                           low=(.018,.034,.065),pattern=1.98,relief=.021,coat=.36),
              'seam':finish('Moss in the seam',(.141,.251,.039),.635,
                            low=(.027,.073,.018),pattern=5.1,relief=.014)})
    counts = dict(shrubs=0,vines=0,columns=0)
    def plant(p,r,length=0.,lush=0):
        shrub(green,rng,p,r,lush)
        counts['shrubs'] += 1
        if length>0.:
            ivy(green,rng,p,length)
            counts['vines'] += 1

    def bank(x,y,z,r,low=False):
        count = rng.randint(6,9)
        phase = u(0,tau)
        points = [(a+u(-.13,.13),r*u(.78,1.3),u(-.27,.14)*r)
                  for a in (i*tau/count+phase for i in range(count))]
        rings = []
        for dz,k in ((-z-.55,1.17),(-.94*r,1.09),(-.285*r,1),(-.134*r,.959),(.048*r,.778)):
            rings.append([(x+k*v*cos(a)+.11*dz,y+1.05*k*v*sin(a),z+dz+noise)
                          for a,v,noise in points])
        h.stack(rng.choice(('wet','shale','stone')) if not low else 'wet',rings,soft=False)
        counts['columns'] += 1
        if z>.27 and rng.random()<.86:
            h.sphere('seam',(x,y,z-.019*r),r*.76,8,4,(1.,1.,.232),False)
            for i in range(rng.randint(1,3)):
                plant(Vector((x+r*u(-.49,.47),y+r*u(-.66,-.42),z+r*.092)),
                      r*u(.285,.738),min(z-.08,u(.316,1.02)) if i==1 else 0.,rng.randint(0,1))
    # Keep the central free stream and the route into the harbour open.
    for x,y,z,r in ((-4.2,21.76,4.93,.672),(-3.94,21.64,4.3,.446),
                    (-4.04,21.17,3.46,.46),(-3.65,21.02,3.29,.408),
                    (-3.29,20.79,1.58,.357),(-3.61,20.11,1.379,.594),
                    (-3.12,19.914,.923,.491),(-3.56,19.546,.578,.416),
                    (-.144,21.646,3.28,.362),(.227,21.347,2.77,.507),
                    (.203,21.008,2.481,.39),(.273,20.65,1.85,.428),
                    (.356,20.18,1.054,.45),(.172,19.75,.41,.285)):
        bank(x,y,z,r)
    for i in range(19):
        x,y = (u(-3.72,-2.636),u(18.47,20.)) if i<14 else (u(.33,.664),u(19.2,20.113))
        bank(x,y,u(.065,.34),u(.142,.313),True)
    # Entwine one side of the arch, tapering the mass toward the keystone.
    for left,right,length in ((-3.98,-2.64,.86),(-1.1,-.38,.49)):
        for i in range(14):
            x = u(left,right)
            z = 6.023 if -3.945<x<-.276 else 5.86
            plant(Vector((x,u(21.84,22.256),z)),u(.106,.298),
                  u(.27,length) if i%3==0 else 0.,rng.choice((0,1,1,2)))
    for i in range(12):
        side = -1 if i<8 else 1
        plant(Vector((C.LIP[0]+side*u(1.335,1.672),21.78,4.116)),
              u(.103,.186),u(.312,.9) if i%3==1 else 0.,1)
    h.finish()
    green.finish()
    return counts


def aeration(collection,white,pale,water):
    """Thin short-lived filaments and bubbles on the outlet and over the plume."""
    level = tide(water)
    rng = Random(54194)
    u = rng.uniform
    q = Hull(collection,{'spray':white,'bubbles':pale},'Spring lace')
    strands = 0
    # Faster, thinner rivulets off the downstream edge. These are resolved
    # geometry with changing cross section, lit by the sky and sun.
    for i in range(63):
        side = -1 if i%2 else 1
        edge = i<21
        x0 = (side*u(.866,1.094) if edge else u(-1.093,1.096))
        dx = side*u(.226,.474) if edge else u(-.16,.19)
        dv = u(.15,.428)
        start = u(.012,.684)
        duration = min(1.002-start,u(.072,.55))
        phase = u(0,tau)
        rad = u(.008,.028)
        n = max(6,int(duration*72))
        sections = []
        for j in range(n+1):
            t = start+duration*j/n
            x,y,z = C._path(t)
            px = x+x0+t*(dx+.046*cos(32*t+phase))+.021*sin(14*t-phase)
            py = y-dv*t+.012*sin(31*t+phase)
            pz = z+.018*cos(42*t+phase)
            # (x lateral, upstream / down) oriented to the flow.
            a = Vector((1,0,0))
            b = Vector((0,-2*C.HEIGHT*t,C.THROW)).normalized()
            p = Vector((px,py,pz))
            r = rad*(.073+.971*max(0.,sin(pi*j/n))**.42)*u(.68,1.34)
            sections.append([p+r*(a*cos(k*tau/5)+b*sin(k*tau/5)) for k in range(5)])
            if rng.random()<.111:
                q.sphere('spray',p+Vector((u(-.061,.061),-.057,u(-.03,.03))),u(.007,.017),
                         4,3,(1.,1.,1.61))
        q.stack('spray' if i%4 else 'bubbles',sections)
        strands += 1
    # The foam beds overlap and break up toward the left, above the separate
    # lobes of entrained air contributed by the water study.
    for i in range(39):
        r = u(.84,3.54)
        angle = u(-2.992,-.13)
        da = u(.078,.638)
        n = int(da*r*13)+3
        rings = []
        phase = u(0,tau)
        for k in range(n+1):
            t = angle+da*k/n
            rr = r+.093*cos(11*t+phase)+.061*sin(15*t+phase)
            x = C.IMPACT[0]-.322*r+rr*cos(t)
            y = C.IMPACT[1]+.663*rr*sin(t)
            z = level(x,y)
            width = (.08+max(0.,sin(pi*k/n))**.46)*u(.036,.104)*(1.26-.2*r)
            height = u(.12,.39)*width
            q0 = Vector((x,y,z))
            a = Vector((-cos(t),-sin(t),0))
            rings.append([q0+a*width*cos(j*tau/6)+Z*height*sin(j*tau/6) for j in range(6)])
            if rng.random()<.62:
                q.sphere('spray',q0+a*width*u(-3.,3.),width*u(.16,.83),4,3,(1.,.51,.383))
        q.stack('spray' if i%3 else 'bubbles',rings)
    s = q.finish()
    return dict(filaments=strands,arcs=39,extraFaces=len(s.data.polygons))
