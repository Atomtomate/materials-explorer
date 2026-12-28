"""Cross-check oblique wind on the entire idealised corridor, including both tips."""
import argparse
from pathlib import Path
import math
import numpy as np
from optical import ROOT,Profile,read,dump
from wind import NU,physical,wall,world

ANGLES=(-15.,0.,15.)


def trial(prof,base,d,angle):
    # The affine shift moves both sides of the wind strip. Its Jacobian is
    # one. Use the same aligned sample count for each angle in a refinement.
    drift=math.tan(math.radians(angle))
    total=np.zeros(4)
    compact=0.
    count=0
    outside=0
    for start in range(0,len(d),64):
        v,z=np.meshgrid(base,d[start:start+64])
        u=v+drift*(z+wall.SETBACK)
        inside,power,_=physical(prof,u,z,30.,NU,angle)
        assert np.all(inside)
        outside+=int(np.sum((u<wall.SPAN[0])|(u>wall.SPAN[-1])))
        total+=np.sum(power**2,axis=(1,2))
        # The proposed physical fitting stays fixed under a different wind.
        # Measure the value it would supply over the *new* corridor.
        x,y=world(u,z)
        compact+=np.sum((power[0]*wall.gain_numpy('pocket',x,y))**2)
        count+=u.size
    assert count==len(base)*len(d)
    return dict(angle=angle,n=count,rms=np.sqrt(total/count),compact=np.sqrt(compact/count),
                outside=outside,outsideFraction=outside/count)


def evaluate(src=ROOT):
    prof=Profile(src)
    legacy=read(src/'wind.json')
    step=legacy['resolution_m']
    edge=wall.REACH[-1]
    width=wall.RIGHT-wall.LEFT
    # Reuse the nominal sample lattice exactly, translated laterally for
    # each downwind location. There are no tilted cutouts in this frame.
    a=np.arange(wall.SPAN[0]+step*.5,wall.SPAN[-1],step)
    base=a[(a>=wall.LEFT)&(a<=wall.RIGHT)]
    d=np.arange(step*.5,edge,step)
    old=legacy['trials']
    reference=[old[-2],old[0],old[-1]]
    assert [r['driftDeg'] for r in reference]==list(ANGLES)
    original=[trial(prof,base,d,angle) for angle in ANGLES]
    assert np.allclose(original[1]['rms'],reference[1]['rms'],rtol=0.,atol=1.e-12)
    assert all(t['n']==reference[1]['n'] for t in original)
    # Exact area omitted by the original rectangle. Lateral displacement
    # first uses the 2H margin and then grows linearly to a finite width.
    drift=math.tan(math.radians(15.))
    start=2.*wall.H/drift-wall.SETBACK
    assert 0.<start<edge and 0.<drift*(edge-start)<width
    area=.5*drift*(edge-start)**2
    checks=[]
    for max_size in (.025,.0125,.00625):
        nu,nd=math.ceil(width/max_size),math.ceil(edge/max_size)
        dx,dy=width/nu,edge/nd
        x=wall.LEFT+(np.arange(nu)+.5)*dx
        y=(np.arange(nd)+.5)*dy
        checks.append(dict(maxCell_m=max_size,shape=[nu,nd],cell_m=[dx,dy],
                           runs=[trial(prof,x,y,angle) for angle in ANGLES]))
    one=checks[-2]['runs']
    two=checks[-1]['runs']
    precision=max(float(np.max(abs(a['rms']-b['rms']))) for a,b in zip(one,two))
    assert precision<1.e-5
    assert max(abs(two[i]['outsideFraction']-area/(edge*width)) for i in (0,2))<.0002
    combined=[r['rms'][-1] for r in [*old[:-2],*two]]
    return dict(order=legacy['order'],angles=list(ANGLES),height_m=wall.H,width_m=width,reach_m=edge,
       idealArea_m2=width*edge,tipOmission_m2=area,tipOmissionFraction=area/(edge*width),
       legacy=reference,translated=original,convergence=checks,largestChange=precision,
       completeCombinedRange=[min(combined),max(combined)])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=ROOT,type=Path)
    a=p.parse_args()
    item=evaluate(a.root)
    for name in ['legacy','translated']:
        print(name,[(k['n'],float(k['rms'][-1])) for k in item[name]])
    print('Omission',item['tipOmissionFraction'],'full corridor slopes',
          [float(k['rms'][-1]) for k in item['convergence'][-1]['runs']],
          'envelope',item['completeCombinedRange'],'precision',item['largestChange'])
    dump(a.root/'corridor.json',item)
