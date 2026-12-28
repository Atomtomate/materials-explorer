"""Smooth first beam over the grade chart's actual pixel-centre rays."""
import numpy as np
from .rays import R, r, dot, polar


def refract(d, normal, ratio):
    ci = -dot(d,normal)
    ct = np.sqrt(1-ratio*ratio*(1-ci*ci))
    assert np.all(ci>0) and np.all(ct>0)
    return d*ratio+normal*(ratio*ci-ct)[...,None]


def surface(b2,radius,n):
    """Power transmission in two linear polarisations, reversible in a lossless pair."""
    c = np.sqrt(1-b2/radius**2)
    g = np.sqrt(1-b2/(radius*n)**2)
    s = (c-n*g)/(c+n*g)
    p = (g-n*c)/(g+n*c)
    return 1-np.stack((s,p),axis=-1)**2


def direct(cam,n,sigma,dark,ice,strip):
    """One smooth front wall. Exclude the glare strip and the chart bars."""
    out = {}
    rays = cam.pixels()
    for name,mask,color in [('ice',ice,[1.32,2.45,3.65]),('ink',dark,[.009,.021,.049])]:
        d = rays[mask&~strip]
        depth = -dot(cam.eye,d)
        b2 = dot(cam.eye,cam.eye)-depth**2
        outer = cam.eye + d*(depth-np.sqrt(R*R-b2))[:,None]
        assert polar(outer)[0].max()<50
        glass = refract(d,outer/R,1/n)
        length = np.sqrt(R**2-b2/n**2)-np.sqrt(r**2-b2/n**2)
        inner = outer + glass*length[:,None]
        assert np.allclose(np.linalg.norm(inner,axis=1),r)
        cavity = refract(glass,inner/r,n)
        x,y,z = (inner - cavity*(inner[:,1]/cavity[:,1])[:,None]).T
        a = np.arctan2(z,x)
        delta = abs(a-np.rint(a*4/np.pi)*np.pi/4)
        h = np.hypot(x,z)
        X,Z = .135-.046*np.cos(np.pi/8),.046*np.sin(np.pi/8)
        gap = (Z*(h*np.cos(delta)-.135)+X*h*np.sin(delta))/np.hypot(X,Z)
        assert np.all((gap<0)==(name=='ice')) and np.all(h<.160)
        assert np.all((abs(x)>.022)|(abs(z)>.016))
        uncoated = (surface(b2,R,n)*surface(b2,r,n)).mean(axis=-1)
        internal = np.exp(-length[:,None]*np.asarray(sigma))
        trans = uncoated[:,None]*internal
        out[name] = dict(pixels=len(length),smallestGapMm=float(abs(gap).min()*1e3),
            meanLengthMm=float(length.mean()*1e3),maxLengthMm=float(length.max()*1e3),
            meanInterfaces=float(uncoated.mean()),meanInternal=internal.mean(axis=0).tolist(),
            firstRGB=(trans.mean(axis=0)*color).tolist())
    return out
