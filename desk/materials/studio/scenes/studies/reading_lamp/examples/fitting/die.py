"""Coined stars, lozenges and roundels. The narrow fold radii are real geometry."""
from math import cos,sin,pi,hypot,tau
from .hardware import mesh


# Radial heights in mm. Only the main 16-sided stamp changes.
RISE={'die':.0,'middle':.042,'proud':.084}


def strikes(parts,kind='die'):
    extra=RISE[kind]
    p=parts['shade.chasing']
    verts=[]
    faces=[]
    def place(angle,u,h,rise):
        theta=angle+u/51
        r=51-.25*h+.255*(1-((h+1.6)/3.21)**2)+rise
        verts.append((r*cos(theta),r*sin(theta),h))

    def stroke(angle,profile,points,x0):
        """Cut down a ridge between two flats with a small quadratic.
        The perimeter still meets the original footprint and the burnished
        lines narrow towards the hub. End the polish inside the cut edge.
        """
        start=len(verts)
        n=len(points)
        width=.041 if n==16 else .019
        for row,(scale,h) in enumerate(profile):
            for i,(x,y) in enumerate(points):
                previous=points[i-1]
                following=points[(i+1)%n]
                def setback(neighbour):
                    dx,dy=neighbour[0]-x,neighbour[1]-y
                    distance=hypot(dx,dy)
                    travel=min(width/distance,.146*scale)
                    return dx*travel,dy*travel
                a,b=setback(previous),setback(following)
                def point(f,g):
                    place(angle,x0+x*scale+a[0]*f+b[0]*g,
                          -1.60+y*scale+a[1]*f+b[1]*g,h)
                point(1.48,0)
                for q in (0,.25,.5,.75,1):
                    if row<2:
                        point(max(1-2*q,0),max(2*q-1,0))
                    else:
                        point((1-q)**2,q*q)
                point(0,1.48)
        close(angle,x0,start,n*7,len(profile),(.226+extra) if n==16 else .179)

    def close(angle,x0,start,n,rows,h):
        for row in range(rows-1):
            b=start+n*row
            for i in range(n):
                left=b+i
                right=b+(i+1)%n
                faces.append((left,right,right+n,left+n))
        center=len(verts)
        place(angle,x0,-1.60,h)
        b=center-n
        faces.extend((b+i,b+(i+1)%n,center) for i in range(n))
        # A radial fan follows the curved backing. A single projected
        # polygon can cut its own return across the narrow leaf tips.
        center=len(verts)
        place(angle,x0,-1.60,-.048)
        faces.extend((start+(i+1)%n,start+i,center) for i in range(n))

    def stud(angle):
        start=len(verts)
        n=72
        path=((1,-.048),(1,.028),(.983,.05),(.951,.073),(.905,.098),
              (.827,.141),(.712,.168),(.654,.174),(.607,.17),(.568,.162),
              (.510,.140),(.460,.115),(.398,.075),(.320,.061),(.219,.059),
              (.130,.072))
        for size,rise in path:
            for j in range(n):
                place(angle,.62*size*cos(tau*j/n),-1.6+.62*size*sin(tau*j/n),rise)
        close(angle,0,start,n,len(path),.074)

    rose=[]
    for i in range(16):
        r=1 if i%4==0 else .52 if i%2==0 else .226
        rose.append((r*3.35*cos(i*pi/8),r*2.77*sin(i*pi/8)))
    star=((1,-.048),(1,.032),(.968,.057),(.86,.079),
          (.7,.106),(.51,.139),(.32,.172),(.13,.205))
    if extra:
        # Try a deeper strike only on the main stars. Keep the standing
        # edge, backing, leaf shapes, material and buried perimeter fixed.
        star=tuple((s,h+(extra*(1-s) if h>0 else 0)) for s,h in star)
    leaf=((1,-.048),(1,.042),(.925,.059),(.73,.084),(.40,.127))
    for j in range(24):
        phase=j*tau/24
        stroke(phase,star,rose,0)
        for side in (-4.77,4.77):
            stroke(phase,leaf,[(-1.15,0),(0,-.28),(1.15,0),(0,.28)],side)
        stud(phase+pi/24)
    mesh(p,verts,faces,[p.active_material],sharp=41)
