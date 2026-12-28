"""Short breaking crests trailing the four runners in one posed turn.

Foam is laid on the same broad waves as the inlet. The two rows of
diverging subsidiary crests are designed strokes, not a velocity solve.
No light is attached to any of them.
"""
from math import cos, sin, tau, pi, sqrt
from random import Random

from . import ferry as F
from .water import module as sea


def tide(part):
    waves = []
    if part and part['moving']:
        for amp,wavelength,angle,phase in sea.SWELL:
            k = tau/wavelength
            waves.append((amp,k*sin(angle),k*cos(angle),phase+sqrt(9.81*k)*part['seconds']))
    def level(x,y):
        z = sum(a*sin(b*x+c*y+d) for a,b,c,d in waves)
        if part and part['spring'] and 13<y<25 and -7<x<4:
            r = ((x-sea.IMPACT[0])**2+(y-sea.IMPACT[1])**2)**.5
            z += .016*max(0.,1-r/5)**2*cos(5.2*r-4.4*part['seconds'])
        return z
    return level


def trail(part):
    level = tide(part)
    p = F._Part()
    rng = Random(77831)
    u = rng.uniform
    yaw = F._YAW
    vx,vy = cos(yaw),sin(yaw)
    def z0(x,y):
        return level(F._ORIGIN[0]+x*vx-y*vy,F._ORIGIN[1]+x*vy+y*vx)

    def crest(path,start,end,radius,high,n,dense,phase):
        # The crest has a windward lip and a shallow broken back edge.
        # Rocking the azimuth breaks long continuous strips at oblique views.
        rows = []
        for j in range(n+1):
            t = j/n
            d = start+t*(end-start)
            x,y = path(d)
            a,b = path(d+.008)
            k = ((a-x)**2+(b-y)**2)**.5
            nx,ny = (b-y)/k,(x-a)/k
            r = radius*(.04+sin(t*pi)**.61)*u(.68,1.42)
            y += sin(phase+d*48)*r*.225
            z = z0(x,y)
            h = high*(.05+sin(t*pi)**.62)*u(.48,1.46)
            h *= .72+.26*cos(d*18+phase)
            rows.append([(x+r*nx*side,y+r*ny*side,z+h*height-.004) for side,height in
                         ((-1,-.28),(-.32,.42),(.23,1),(.41,.44),(1,-.31))])
            if rng.random()<dense:
                for _ in range(1+int(rng.random()*3)):
                    w = u(.14,.46)*r
                    off = u(-2.01,2.01)*r
                    x1 = x+nx*off+u(-.02,.02)
                    y1 = y+ny*off+u(-.02,.02)
                    p.fleck(x1,y1,z+u(.01,.65)*h,w*1.68,w,.006+w*u(.15,.55),
                            'froth' if abs(off)<r*1.3 else 'lace')
        p.skin(rows,lambda j,k:'froth' if k in (1,2) and rng.random()<dense+.14 else 'lace',
               caps=False,loop=False,smooth=True)

    for front in (False,True):
        for side in (-1,1):
            ox,oy,_ = F._runner(front,side,0.)
            # The launch is coming about. Split each wake into short crests,
            # with a thin gap where the next pocket of foam begins.
            for lane in (0,-1,1):
                phase = u(0,tau)
                length = (2.31 if front else 7.16)*(1. if lane==0 else .87)
                def wake(d):
                    x = ox+.075-d
                    y = oy+side*d*.12-.052*d*d+lane*(.027+.083*d)
                    y += .053*sin(d*4.8+phase)+.084*sin(d*1.83-phase)
                    return x,y
                a = u(.0,.13) if lane else 0.
                while a<length:
                    l = min(length-a,u(.116,.439)+(.36 if a<.14 else 0.))
                    aged = (1-.76*a/length)
                    r = (.122 if not lane else .059)*(.63 if front else 1.)*aged
                    crest(wake,a,a+l,r,u(.33,.86)*r,3+int(l*23),.58 if not lane else .28,phase)
                    a += l+u(.012,.071)+u(.013,.185)*a/length
            # A kicked fan. Each tiny string has one ballistic trajectory,
            # clipped before its last member can fall through the water.
            for i in range(43 if front else 66):
                x,y = ox+u(-.18,.06),oy+u(-.06,.06)
                z = z0(x,y)+.006
                dx,dy,dz = -u(.69,3.8),side*u(-.41,1.3),u(.52,2.21)
                t1 = 2*dz/9.81
                size = u(.008,.025)*(1. if i%7 else 1.36)
                for j in range(5):
                    t = (j+u(.05,.81))*.2*t1
                    xx,yy = x+dx*t+u(-.018,.018),y+dy*t+u(-.016,.016)
                    zz = z+dz*t-4.905*t*t
                    if zz<z0(xx,yy)-.006:
                        continue
                    w = size*u(.54,1.19)*(1-.53*t/t1)
                    p.fleck(xx,yy,zz,w*1.51,w,w*1.09,'spray' if j in (1,2) else 'froth')
    # The long outside crest catches a fragment of the sky at a grazing
    # angle, bending round into the turn. Gaps dominate towards the end.
    ox,oy,_ = F._runner(False,-1,0.)
    for sign in (-1,1):
        for i in range(3):
            bend = .022+i*.0022
            def arc(d):
                return (ox+.64-d+.072*sin(3.43*d),
                        sign*(abs(oy)+.328*d+(.82+.24*d)*i)-bend*d*d+.11*sin(d*4.2+i))
            d = .91 if i==0 else 1.34+.48*i
            while d<7.7:
                l = u(.14,.81)
                strength = u(.56,1.12)*(.87-.15*i)
                crest(arc,d,d+l,.075*strength,.036*strength,3+int(l*25),.34,u(0,tau))
                d += l+u(.13,.41)*(1+.56*i)
    return p
