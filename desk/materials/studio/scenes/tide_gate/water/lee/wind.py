"""An order-of-magnitude check of a passive lee taper, separate from Cycles."""
import math
import argparse
from pathlib import Path
import numpy as np
from optical import ROOT,Profile,lee,dump,read,gain
import pocket as wall

NU = 1.e-6
GAMMA = .072
RHO = 1000.


def world(u,d):
    x=lee.WEST+(u-lee.SKEW*d)/wall.ARC
    return x,lee.FRONT-lee.SKEW*(x-.9)-wall.ARC*d


def physical(prof,u,d,reach_h=30.,nu=NU,oblique=0.):
    """No input where sheltered. Outside the lee return to ambient immediately.

    Two-dimensional finite fetch, bounded by the two ends of the upper step.
    For the alternate winds turn the lateral coordinate along the path.
    A direction exactly parallel to an edge has no intersection with that edge.
    """
    x,y=world(u,d)
    drift=math.tan(math.radians(oblique))
    up=u-(d+wall.SETBACK)*drift
    end=reach_h*wall.H-wall.SETBACK
    inside=(d>0)&(d<end)&(up>=wall.LEFT)&(up<=wall.RIGHT)
    orig,leeOnly,windOnly,both=[np.zeros_like(x) for _ in range(4)]
    results=[]
    def time_to_edge(x,s,low,high):
        if abs(s)<1.e-9:
            return np.full_like(x,np.inf)
        return ((high if s>0. else low)-x)/s
    for (_,kx,ky,_),power in zip(prof.short,prof.energy):
        k=math.hypot(kx,ky)
        back=-(ky+lee.SKEW*kx)/(k*wall.ARC)
        side=(kx-lee.SKEW*ky)/(k*wall.ARC)-drift*back
        length=np.minimum(time_to_edge(d,back,0.,end),time_to_edge(up,side,wall.LEFT,wall.RIGHT))
        length=np.where(inside,np.maximum(0.,length),0.)
        # Clean gravity-capillary deep-water limit. This time scale is for
        # dissipation only. Never change host phase or spectral components.
        omega=math.sqrt(9.81*k+GAMMA/RHO*k**3)
        cg=(9.81+3.*GAMMA/RHO*k*k)/(2.*omega)
        attenuation=2.*nu*k*k/cg
        factor=np.exp(-attenuation*length)
        wall_gain=gain('directional',x,y,kx,ky)
        orig+=power
        leeOnly+=power*np.square(wall_gain)
        windOnly+=power*np.square(factor)
        both+=power*np.square(factor*wall_gain)
        results.append((math.tau/k,cg,attenuation,math.exp(-attenuation*3.)))
    return inside,np.sqrt(np.stack([orig,leeOnly,windOnly,both])),results


def evaluate(src=ROOT):
    prof=Profile(src)
    # Integrate in the wall frame, using no camera geometry or image masks.
    H=wall.H
    step=.025
    u0,u1=wall.SPAN[0],wall.SPAN[-1]
    d0,d1=wall.REACH[0],wall.REACH[-1]
    u,d=np.meshgrid(np.arange(u0+.5*step,u1,step),np.arange(d0+.5*step,d1,step))
    x,y=world(u,d)
    compact=wall.gain_numpy('pocket',x,y)
    assert compact.min()>=.8-1.e-7 and compact.max()<=1.
    rows=[]
    for end,nu,angle in [(30.,NU,0.),(20.,NU,0.),(25.,NU,0.),(30.,NU*.8,0.),
                          (30.,NU*1.4,0.),(30.,NU,-15.),(30.,NU,15.)]:
        wet,power,summary=physical(prof,u,d,end,nu,angle)
        if not rows:
            modes=summary
        values=power[:,wet]
        slopes=np.sqrt(np.mean(values*values,axis=1))
        simulated=values[0]*compact[wet]
        rows.append(dict(limitH=end,nu=nu,driftDeg=angle,n=wet.sum(),
               rms=slopes,ratio=slopes[-1]/slopes[0],
               compact=np.sqrt(np.mean(simulated**2)),compactError=np.mean(np.abs(simulated-values[-1])),
               combinedFraction=np.percentile(values[-1]/values[0],[5,25,50,75,95])))
    x,y=world(np.array([u0,u1,u1,u0]),np.array([d0,d0,d1,d1]))
    coords=np.stack([x,y],1)
    return dict(order=['quiet','directional','noWindInput','combined'],resolution_m=step,viscosity=NU,
        tension=GAMMA,density=RHO,area_m2=(u1-u0)*(d1-d0),effectiveArea_m2=np.sum(
          (1.-compact)/(1.-wall.FLOOR))*step**2,supportXY=coords,reach=wall.REACH,span=wall.SPAN,
        floor=wall.FLOOR,angles='Positive drift is toward the east end in the lee',
        courseHeight=H,columns=['wavelength_m','groupSpeed_m_s','loss_m_inv','fractionAfter3m'],
        spectral=modes,trials=rows)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=ROOT,type=Path)
    a=p.parse_args()
    data=evaluate(a.root)
    for it in data['trials']:
        print('Height multiple, direction, viscosity',it['limitH'],it['driftDeg'],it['nu'],
              'RMS',it['rms'].round(4),'relative',round(it['ratio'],4), 'compact',round(it['compact'],4))
    dump(a.root/'wind.json',data)
