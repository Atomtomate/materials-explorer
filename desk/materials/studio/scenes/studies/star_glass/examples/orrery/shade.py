"""A shielding crescent for the deeper star, carried on two of its old seats."""
from math import cos,sin,pi,radians
from scenes.studies.star_glass.parts import Parts,direction
from .vault import X,Y,Z


def lip(p,origin):
    # The seat has a 0.39 mm shelf at z = 0.41. These two bent returns
    # occupy the two left quadrants, clear of the jaws.
    bracket=Parts(p.m,p.root,p.group,origin)
    for i,angle in enumerate((112.,214.)):
        section=[(6.51,.39),(6.735,.39),(6.76,.44),(6.76,.89),(6.69,1.14),
                 (6.34,1.797),(6.245,1.982),(6.106,1.95),(6.015,1.924),
                 (6.08,1.70),(6.42,1.04),(6.48,.779),(6.48,.417)]
        bracket.arc('shadeFoot'+str(i),X,Y,angle-5.3,angle+5.3,section,'satin',.022,pitch=.65)
    verts,faces=[],[]
    # Sweep from the back rim over a constant-clearance spherical inner
    # surface. The bellied centre stops stray light on the left only.
    counts=196
    steps=16
    for i in range(counts+1):
        u=i/counts
        angle=105.+122.*u
        normal=direction(X,Y,angle)
        start=radians(73)
        end=radians(66.-43.*(sin(pi*u)**1.39))
        stations=[(6.54,start-.009),(6.56,start-.018)]
        for j in range(steps+1):
            t=j/steps
            stations.append((6.56-.074*t*t,(start-.026)*(1-t)+(end+.027)*t))
        stations.extend([(6.473,end+.015),(6.444,end+.005),(6.397,end),
                         (6.291,end),(6.257,end+.006),(6.24,end+.018)])
        for j in range(steps+1):
            t=j/steps
            stations.append((6.24,(end+.025)*(1-t)+(start-.016)*t))
        stations.extend([(6.253,start-.005),(6.285,start),(6.49,start)])
        n=len(stations)
        verts.extend(origin+radius*(normal*sin(t)+Z*cos(t)) for radius,t in stations)
        if i:
            k=(i-1)*n
            faces.extend((k+j,k+n+j,k+n+(j+1)%n,k+(j+1)%n) for j in range(n))
    faces.extend((tuple(range(n)),tuple(reversed(range(counts*n,(counts+1)*n)))))
    plate=bracket.turned(p.solid('eclipse',verts,faces,'steel',smooth=True),origin,Z)
    plate.data.materials.append(p.m['gold'])
    plate.data.materials.append(p.m['bronze'])
    for face in plate.data.polygons[:-2]:
        j=face.index%n
        if steps+1<=j<=steps+7 or j>=n-2:
            face.material_index=1
        elif j>steps+7:
            face.material_index=2
    return plate
