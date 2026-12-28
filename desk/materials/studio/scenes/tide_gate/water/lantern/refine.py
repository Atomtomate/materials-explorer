"""Second screen to balance the full stair, centre and peak using one fitting."""
import argparse
from pathlib import Path
import numpy as np
from survey import (SCRATCH,roles,transfer,evaluation,dump,read,TINT,unobstructed,
                    beam,unit,vec,CROSS,LENGTH,LENS)
import math

WEST=((.49,4.86,-.100),(.48,4.83,-.102),(.42,4.79,-.105),(.48,5.,-.099),(.55,4.95,-.10))
COARSE=[(a,-34.,r,1.3,-b) for a in (71,75,79) for r in (31,36,41) for b in (22,26,30)]
POWER=(48,68,88)


def screen(src):
    core,wide=roles(32),roles(38,True)
    options=[]
    for o in WEST:
        a,b=transfer(o,core,12),transfer(o,wide,12)
        for setting in COARSE:
            for power in POWER:
                c=evaluation(core,a,setting,power)
                w=evaluation(wide,b,setting,power)
                score=.60*c['score']+.40*w['score']
                options.append(dict(origin=o,beam=setting,budget=power,core=c,wide=w,score=score))
    ranked=sorted(options,key=lambda k:k['score'],reverse=True)
    # Choose only proposals that do not predict a concentrated hotspot.
    best=next(o for o in ranked if o['wide']['maxDiffuse']<=.13 and o['wide']['p95Scatter']<=.02)
    print('Top',ranked[0]['origin'],ranked[0]['beam'],ranked[0]['budget'],ranked[0]['score'])
    print('Selected',best['origin'],best['beam'],best['budget'],best['score'])
    print('Core',best['core']['levels'],best['core']['haze'],'max',best['core']['maxDiffuse'])
    print('Wide',best['wide']['levels'],best['wide']['haze'],'max',best['wide']['maxDiffuse'])
    return dict(positions=WEST,axes=[71,75,79],right=[31,36,41],down=[22,26,30],budgets=POWER,
                count=len(options),selected=best,
                peakLimit=.13,scatterLimit=.02,nominees=[next(item for item in ranked if item['origin']==o) for o in WEST])


def emission(profile,azstep=.5):
    """Integrate clear angular acceptance, including a finite face and head-on cosine."""
    a,b=np.mgrid[-89.75:90.:azstep,-89.75:90.:azstep]
    pitch=np.deg2rad(b)
    yaw=np.deg2rad(a+profile[0])
    d=vec(np.sin(yaw)*np.cos(pitch),np.cos(yaw)*np.cos(pitch),np.sin(pitch))
    flux=beam(d,profile)*np.cos(pitch)*math.radians(azstep)**2
    keep=flux>0.
    return dict(integral=flux.sum(),openFraction=flux.sum()/math.pi,
                upwardFraction=flux[b>0.].sum()/flux.sum(),
                elevationRange=[b[keep].min(),b[keep].max()],
                azimuthRange=[a[keep].min()+profile[0],a[keep].max()+profile[0]])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    src=parser.parse_args().root
    data=screen(src)
    data['distribution']=emission(data['selected']['beam'])
    print(data['distribution'])
    dump(src/'refine.json',data)
