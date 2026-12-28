"""Measure the finite direction of the pad on the *evaluated* new brass.

The coordinates are read in the lamp frame, using the tool-distance
attribute used by Cycles. Omit the common tiny jitter, interpolation
inside a triangle, noise fractals and optical weights.
"""
import numpy as np
import bpy
from scenes.studies.reading_lamp.examples.fitting import check
from . import cloth,dome,dressed,turn
from .mapping import camera,centre,delta,measures,norm,unit,vec


def fields(xyz,s):
    x,y,z=xyz.transpose(2,0,1)
    r=np.hypot(x,y)
    a=np.arctan2(y,x)
    old={(1.09,):(5,0),(.083,):(12,.142),(1.48,.684):(6,0),(1.06,.112):(4.7,.069)}
    for size,(k,lead,slope,phase,ratio) in cloth.PASSES.items():
        prev,skew=old[size]
        u=s+r*(slope/k)*np.cos(k*a+lead*s+phase)
        yield size[0],vec(s+skew*x,x/prev,y/prev),vec(u,x/ratio,y/ratio)


def report(model='dressed'):
    root=dressed.experiment(check.setup(),version=model)
    bpy.context.view_layer.update()
    calc=turn.parts(root)['shade'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    eye,project=camera(calc)
    xyz=dome.coordinates(calc.data).astype(float)
    start,=np.nonzero((abs(xyz[:,2]-4)<.00001)&(xyz[:,0]>48)&(abs(xyz[:,1])<.00001))[0]
    start+=dome.STEPS
    n=dome.STEPS*3
    pick=slice(start,start+n*159)
    P=xyz[pick].reshape(159,n,3)
    s=np.empty(len(xyz),dtype='f')
    calc.data.attributes[dome.LENGTH].data.foreach_get('value',s)
    s=s[pick].reshape(159,n).astype(float)
    assert np.min(np.diff(s,axis=0))>0.
    # Area weights of the visible side neglect occlusion near the collar.
    u,v=delta(P)
    pos=centre(P)
    area=np.cross(u,v)
    cosine=np.sum(unit(area)*unit(eye-pos),axis=2)
    keep=(cosine>0)&(pos[:,:,2]>6.15)&(pos[:,:,2]<31.)
    weight=(cosine*norm(area)/norm(eye-pos)**2)[keep]
    a=unit(u)
    c=np.sum(a*v,axis=2)
    k=norm(v-c[...,None]*a)
    def measure(uvw):
        angular,rise=delta(uvw)
        j=angular/norm(u)[...,None]
        h=(rise-c[...,None]*j)/k[...,None]
        i11=(j*j).sum(-1)
        i22=(h*h).sum(-1)
        i12=(j*h).sum(-1)
        big=(i11+i22+np.hypot(i11-i22,2*i12))*.5
        ratio=big/np.sqrt(i11*i22-i12**2)
        assert np.isfinite(ratio[keep]).all()
        def out(values):
            return np.round(measures(values[keep],weight),3).tolist()
        # The local angle measured across constant meridian coordinate.
        angle=np.degrees(np.arctan2(abs(j[...,0]),h[...,0]))
        return dict(ratio=out(ratio),angle_deg=out(angle))
    for size,prior,current in fields(P,s):
        print(size,'mm, p50 p95 max',measure(prior),'to',measure(current))


if __name__=='__main__':
    report()
