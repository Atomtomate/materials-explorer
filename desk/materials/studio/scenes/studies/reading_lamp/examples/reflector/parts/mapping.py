"""One density-only test, one test for a singular brush coordinate.

Compute the maximum distance between the midpoint of each possible
trimming diagonal and the generating surface at its centre parameter.
This is a sampled chord error, not a continuous Hausdorff bound. The
coordinate report deliberately leaves out random phase perturbations.
"""
import bpy
import numpy as np
from mathutils import Vector as V
from scenes.studies.reading_lamp.examples.fitting import check
from scenes.trial import workshop as w
from . import dome,study,turn


def centre(v):
    return .25*(v[:-1]+v[1:]+np.roll(v[:-1],-1,axis=1)+np.roll(v[1:],-1,axis=1))


def delta(v):
    low,high=v[:-1],v[1:]
    a,b=.5*(low+high),high-low
    # Change over a tangential edge and over a meridian edge.
    return np.roll(a,-1,axis=1)-a,.5*(b+np.roll(b,-1,axis=1))


def norm(v):
    return np.linalg.norm(v,axis=-1)


def unit(v):
    return v/norm(v)[...,None]


def vec(*p):
    return np.stack(p,axis=-1)


def measures(d,weights=None):
    if weights is None:
        z=np.percentile(d,[50,95,100])
    else:
        d=d.ravel()
        i=np.argsort(d)
        c=weights.ravel()[i].cumsum()
        z=np.interp(np.array([.5,.95,1]),c/c[-1],d[i])
    return np.round(z,6).tolist()


def camera(obj):
    m=obj.matrix_world
    origin=np.array(m.translation)-np.array(w.EYE)
    matrix=np.array(m.to_3x3()).T
    def project(p):
        ray=origin+p@matrix
        factor=-w.FOCAL*1664/w.WIDTH/ray[...,2]
        return ray[...,:2]*factor[...,None]
    return np.array(m.inverted()@V(w.EYE)),project


def map_stretch(mesh,mask,weight):
    xyz=mesh
    x,y,z=xyz.transpose(2,0,1)
    r=np.hypot(x,y)
    s=dome.length(xyz)
    # Exact unperturbed transform of the long roller field in
    # fitting/metal.py. The tangential term uses one projected axis.
    prior=vec(z-.24*r,.19*(.048*x+.052*y),.123*r)
    measured=vec(s,x/6,y/6)
    for name,p in [('projected',prior),('arclength',measured)]:
        across,along=delta(xyz)
        cross,lift=delta(p)
        k=(along*across).sum(-1)/(across*across).sum(-1)
        u=cross/norm(across)[...,None]
        v=(lift-k[...,None]*cross)/norm(along-k[...,None]*across)[...,None]
        a=(u*u).sum(-1)
        b=(v*v).sum(-1)
        c=(u*v).sum(-1)
        hi=(a+b+np.sqrt((a-b)**2+4*c*c))*.5
        lo=np.maximum(a*b-c*c,1e-17)/hi
        ratio=np.sqrt(hi/lo)
        print(name,'ratio median/p95/max',measures(ratio[mask],weight[mask]),
              'over 20',round(float((weight[mask]*(ratio[mask]>20)).sum()/weight[mask].sum()),4),
              'tangential pitch at 1.48 mm',measures((1.48/np.sqrt(a))[mask],weight[mask]))


def report(obj,outer,n,count,kind):
    eye,project=camera(obj)
    v=dome.model(outer,n,count,kind)[0]
    twice=dome.model(outer,n*2,count*2,kind)[0][1::2,1::2]
    # The adjacent four points follow the same die even on fluted runs.
    tangent,rise=delta(v)
    normals=unit(np.cross(tangent,rise))
    to_eye=unit(eye-twice)
    cos=np.sum(normals*to_eye,axis=-1)
    mask=cos>0
    weight=cos*norm(np.cross(tangent,rise))/norm(eye-twice)**2
    chord_a=(v[:-1]+np.roll(v[1:],-1,axis=1))*.5
    chord_b=(v[1:]+np.roll(v[:-1],-1,axis=1))*.5
    radial=unit(twice[...,:2])
    sine=abs((normals[...,0]*radial[...,1]-normals[...,1]*radial[...,0]))
    tilt=np.degrees(np.arcsin(np.clip(sine,0,1)))
    print(kind,n,count*10,'normal away from axial plane (deg)',measures(tilt[mask],weight[mask]))
    e=np.maximum(abs(((chord_a-twice)*normals).sum(-1)),abs(((chord_b-twice)*normals).sum(-1)))
    shift=norm(project(twice+normals*e[...,None])-project(twice))
    print('normal chord (mm)',measures(e[mask],weight[mask]),'6x (px)',measures(shift[mask]*6,weight[mask]),
          '18x (px)',measures(shift[mask]*18,weight[mask]))
    if n==576 and kind=='same':
        map_stretch(v,mask,weight)


def main():
    root=study.experiment(check.setup(),version='opal')
    o=turn.parts(root)['shade']
    bpy.context.view_layer.update()
    _,_,_,outer=dome.rings(o.data)
    for kind,n,k in [('same',576,4),('same',1728,12),('plain',1728,12),('reed',1728,12)]:
        report(o,outer,n,k,kind)


if __name__=='__main__':
    main()
