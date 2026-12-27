"""Machined crown for the friction joint. All dimensions in millimetres."""
from math import atan2, cos, sin, sqrt, pi, tau

from scenes.trial.workshop import FRONT, solid
from .machining import arc


def turned_head(f, center):
    # A shallow cup above the pin. The high inner rim receives the edge of
    # the screw. The small gap against the dome shows the depth of the seat.
    f.lathe('pivot.boss',center,FRONT,[
        (15.79,6.51),(15.88,6.67),(16.18,6.67),(16.31,6.56),(16.54,6.36),
        (16.71,6.04),(16.75,5.84,'oxide'),(16.75,5.39),(16.85,5.32),
        (16.89,5.21),(16.89,4.95),(16.81,4.77,'oxide'),(16.58,4.54,'oxide'),
        (15.79,4.54)],'bright',hole=True,count=144)
    f.ring('pivot.screw.seat',center,FRONT,15.79,16.03,4.53,'oxide',3.79,.035,count=144)
    return screw_cap(f,center,FRONT,'pivot.screw',1,16.03,.69)


def screw_cap(f,center,n,key,scale,seat,angle):
    # Radial samples follow the projected slot outline. Extra samples on
    # the end arcs keep the finite end walls round at inspection distance.
    half, r = 2.8,.40
    around = 224 if scale==1 else 112 if f.density==2 else 56
    tip = 24 if scale==1 else 12 if f.density==2 else 6
    angles = sorted([tau*(i+.5)/around for i in range(around)]+[
        (atan2(r*sin(t),half+r*cos(t))+turn)%tau
        for turn in (0,pi) for t in (pi*(i/tip-.5) for i in range(tip+1))])
    angles = [a for i,a in enumerate(angles) if i==0 or a-angles[i-1]>.0001]
    count = len(angles)
    verts, faces = [], []

    def boundary(t, width):
        # Intersection of a radial spoke with the milled capsule.
        x, y = abs(cos(t)),abs(sin(t))
        if half*y >= width*x:
            return width/y
        return half*x+sqrt(max(0,width**2-(half*y)**2))

    def band(radius, height):
        start = len(verts)
        for t in angles:
            d = radius(t) if callable(radius) else radius
            z = height(d) if callable(height) else height
            verts.append((cos(t+angle)*d*scale, sin(t+angle)*d*scale, seat+(z-16.03)*scale))
        if start:
            for i in range(count):
                j=(i+1)%count
                faces.append((start-count+i,start-count+j,start+j,start+i))

    def dome(d):
        return 17.15-.0315*d*d

    for d,h in ((4.11,16.03),(4.26,16.13),(4.30,16.24),(4.30,16.43),
                (4.22,16.55),(4.07,16.615),(3.96,dome)):
        band(d,h)
    for i in range(1,13):
        band(lambda t:3.96+(boundary(t,r+.09)-3.96)*i/12,dome)
    band(lambda t:boundary(t,r+.023),lambda d:dome(d)-.042)
    band(lambda t:boundary(t,r),lambda d:dome(d)-.10)
    band(lambda t:boundary(t,r),16.416)
    band(lambda t:boundary(t,r-.046),16.37)
    faces.extend((tuple(reversed(range(count))),tuple(range(len(verts)-count,len(verts)))))
    screw = f.shape(key,center,n,verts,faces,'steel')
    # Preserve the machined flats of the slot at grazing angles.
    screw.data.polygons[-1].use_smooth = False
    screw.data.polygons[-2].use_smooth = False
    floor = solid('Lamp · Recessed tool steel', (.087,.112,.146), .82, .44)
    screw.data.materials.append(floor)
    screw.data.polygons[-1].material_index = 1
    return screw


def graduation(f,a,c):
    """Stop-to-stop reading. The narrow tip nearly reaches the rotating scale."""
    a.slabs('pivot.scale',c,FRONT,[arc(i-.72,i+.72,14.74,16.79)
            for i in (172,176,184,188)],6.9,7.06,'bright',.03)
    a.slabs('pivot.ends',c,FRONT,[arc(i-1.09,i+1.09,13.55,16.77)
            for i in (168,192)],6.9,7.06,'steel',.035)
    a.slabs('pivot.zero',c,FRONT,[[(0,-13.59),(-.67,-15.58),(0,-16.88),(.67,-15.58)]],
            6.9,7.06,'ruby',.04)
    a.ring('pivot.rule',c,FRONT,6.89,7.06,17.29,'bright',17.02,.04,count=144)
    a.slabs('pivot.engraving',c,FRONT,
            [arc(i+j,i+j+14,15.78,15.96) for i in (46,204) for j in range(0,112,16)],
            6.9,7.01,'brass',.024)
    f.slabs('pivot.fiducial',c,FRONT,[[(-1.78,-10.65),(1.78,-10.65),(0,-13.44)]],
            7.24,7.69,'bright',.10)
    f.slabs('pivot.riser',c,FRONT,[[(-1.4,-10.65),(1.4,-10.65),(1.28,-11.23),(-1.28,-11.23)]],
            7.69,8.94,'bright',.056)
