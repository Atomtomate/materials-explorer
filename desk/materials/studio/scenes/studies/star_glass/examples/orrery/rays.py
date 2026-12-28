"""Forward model for parallax on the clear patch of the front glass.

Only the two polished spherical interfaces enter this construction. It is
independent of Cycles and not intended for the plane-cut shoulders. All
values are millimetres except angles in degrees and image coordinates in px.
"""
from math import degrees, acos, cos, sin, radians, pi, sqrt
import numpy as np


def unit(x):
    return x/np.linalg.norm(x)


O=np.array([-299.,339.,-12.])
Y=np.array([0.,1.,0.])
Z=unit(np.array([.233,0.,.972]))
X=np.cross(Y,Z)
EYE=np.array([0.,310.,1200.])
A=O+[-27.,-2.,30.]
B=O+[59.,29.,30.]
INDEX=1.51680
FOCAL=36*1750/1672


def point(x,y,z):
    return O+X*x+Y*y+Z*z


def port(x,y):
    return point(x,y,-sqrt(92**2-x*x-y*y)-.33)


def lifted(x,y,length):
    base=point(x,y,-sqrt(92**2-x*x-y*y)-.42)
    return base+unit(.91*Z+.09*unit(O-base))*length


def reading(deg):
    n=unit(np.array([-.26,.903,.365]))
    z=unit(np.array([0.,0.,1.])-n*n[2])
    t=radians(deg-26.)
    return O+166.*(cos(t)*z+sin(t)*np.cross(n,z))+2.35*n


def route(t):
    q=(1-t)*(A+X*7.19)+t*(B-X*7.19)-Z*2.68
    return q+Y*(6.61*sin(pi*t))+Z*(19.5*sin(pi*t)**2)


TARGETS={'ice':A,'amber':B,'bow':route(.5),'high':port(-32,33),'west':port(-52,46),
         'east':port(42,-11),'low':port(-16,-19),'south':port(20,-20),
         'marker':route(.015+.97*15./26), 'lifted':lifted(-1,46,24),
         'dipper':lifted(6,-9,18),'crossing':point(13.06,26.49,-52.)}


def camera(angle):
    c,s=cos(radians(angle)),sin(radians(angle))
    frame=np.array([[c,0,s],[0,1,0],[-s,0,c]])
    return O+frame@(EYE-O),frame


def project(p,angle=0,rect=(0,0,1664,936),factor=1):
    eye,rotation=camera(angle)
    x,y,z=rotation.T@(p-eye)
    full=np.array([836-1750*x/z,300+1750*y/z])*1664/1672
    return (full-np.asarray(rect[:2]))*factor


def interface(p,d,radius,index_ratio):
    a=p@d
    length=sqrt(a*a+radius*radius-p@p)-a
    q=p+d*length
    normal=q/radius
    tangent=(d-normal*(normal@d))*index_ratio
    refracted=tangent+normal*sqrt(1-tangent@tangent)
    return q,refracted,length,degrees(acos(normal@Z))


def traverse(p,angle=0):
    eye=camera(angle)[0]-O
    d=unit(eye-(p-O))
    for _ in range(24):
        inside,d1,air,in_angle=interface(p-O,d,102.,1/INDEX)
        outside,d2,wall,out_angle=interface(inside,d1,107.,INDEX)
        difference=unit(eye-outside)-d2
        if np.linalg.norm(difference)<1e-12:
            break
        d=unit(d+difference)
    assert np.linalg.norm(difference)<1e-10
    return O+inside,O+outside,dict(airMm=air,glassMm=wall,polarDeg=max(in_angle,out_angle))


def sight(p,angle=0):
    _,outside,values=traverse(p,angle)
    return outside,values


def pixel(name,angle=0,rect=(0,0,1664,936),factor=1):
    point,values=sight(TARGETS[name],angle)
    if values['polarDeg']>=42:
        raise ValueError(f'{name} reaches the cut shoulder at {angle:g} degrees.')
    return project(point,angle,rect,factor)


def predicted(name):
    seen=[pixel(name,a) for a in (-8,0,8)]
    return dict(frontPx=seen[1].tolist(),leftPx=seen[0].tolist(),rightPx=seen[2].tolist(),
                shiftPx=(seen[2]-seen[0]).tolist(),**sight(TARGETS[name])[1])


def main():
    for name in TARGETS:
        try:
            q=predicted(name)
        except ValueError as error:
            print(error)
            continue
        print(name, np.round(q['frontPx'],2),'shift',np.round(q['shiftPx'],2),
              'gap',round(q['airMm'],2),'wall',round(q['glassMm'],3),'polar',round(q['polarDeg'],1))
    print('70 deg mark',project(reading(70)))


if __name__=='__main__':
    main()
