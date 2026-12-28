"""Audit possible solar shadows across all exported geometry, including the distant air."""
from pathlib import Path
import argparse
import numpy as np
from paths import EYE,pixel_ray,project,SCRATCH,unit,dot,read,dump
from screen import hull,test_solar,blocked,interval,SUNS,slope_range


def screen_site(src):
    bounds=read(src/'site.json')
    body=hull(150.,48.,.405)
    z={k:(v['lo'],v['hi']) for k,v in bounds.items()}
    name='T0 · Air beyond the gate'
    # Frozen port.py fades the density from .0022 at Z=13 to zero at 42 m.
    assert z[name][1][-1]>60. and z[name][0][1]==104.5
    raw=test_solar(body,z)
    z[name][1][-1]=42.
    trimmed=test_solar(body,z)
    def unresolved(table):
        return {k:[o for o,datum in row.items() if datum['margin']<=0.] for k,row in table.items()}
    return dict(meshCount=len(bounds),unresolved=unresolved(raw),nonzero=unresolved(trimmed))


def tau(origin,directions,y0=104.5,y1=156.14,step=.5):
    """Geometric integral through the projected shadow of the nominal envelope.
    No direct or multiple-scattering intensity is inferred from this number.
    """
    ship=hull(150.,48.,.405)
    rays=directions/directions[...,1,None]
    sun=unit(np.array([.49168911576271057,.6293333768844604,.6018150448799133]))
    measure=np.zeros_like(directions[...,0])
    Lo,Hi=interval(ship)
    for y in np.arange(y0,y1,step):
        delta=min(step,y1-y)
        p=origin+(y+.5*delta-origin[1])*rays
        z=p[...,2]
        t=np.clip((42.-z)/29.,0.,1.)
        density=.0022*t*t*(3.-2.*t)
        valid=(z<42.)&(z>=.06)
        hit=blocked(p,sun,ship)
        measure+=density*delta*(hit&valid)
    return measure/directions[...,1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    args=parser.parse_args()
    src=args.root
    data=screen_site(src)
    # Locate directions worth checking with the real scene. Geometric march only.
    v,u=np.mgrid[0:308:2,360:1024:2]
    grid=tau(EYE,pixel_ray(u+1.,v+1.),step=.25)
    k=grid.argmax()
    print(data)
    valid=grid>.00001
    print('Shadowed air',grid.max(),u.ravel()[k],v.ravel()[k],np.percentile(grid[valid],[25,50,95]))
    for row in (0,40,80,120,160,200,240,280):
        m=(v>=row)&(v<row+40)&valid
        if not m.any():continue
        print(row,u[m].min(),u[m].max(),np.round([grid[m].mean(),grid[m].max()],5))
    data.update(air=dict(maxIntegratedDensity=float(grid.max()),maxPixel=[u.ravel()[k],v.ravel()[k]],
        stepY=.25,samplingPx=2,partialFrame=[360,0,1024,308],
        axes='2 pixel cells. Lower bounds in pixel indices. Unoccluded eye, solar centre and nominal hull.',
        percentiles=[25,50,95],nonzero=np.percentile(grid[valid],[25,50,95])))
    dump(src/'aircheck.json',data)


if __name__=='__main__':
    main()
