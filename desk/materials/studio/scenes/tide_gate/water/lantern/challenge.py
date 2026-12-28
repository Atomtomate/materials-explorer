"""Stress the west-end choice against an eastern competitor and pose errors."""
import argparse
from pathlib import Path
import numpy as np
from survey import SCRATCH,roles,transfer,evaluation,dump,read,sites,unobstructed

EAST=('eastOut','east','eastIn','eastShort')
PROFILES=[(a,left,21.,1.3,b) for a in (-24,-19,-14) for left in (-22,-28,-34)
                              for b in (-16,-22,-28)]
BUDGETS=(68,96,120)


def compare(src):
    baseline=read(src/'refine.json')
    best=baseline['selected']
    core,wide=roles(32),roles(38,True)
    def score(i,j,axis,power):
        c=evaluation(core,i,axis,power)
        w=evaluation(wide,j,axis,power)
        return dict(beam=axis,power=power,score=.60*c['score']+.40*w['score'],
                    centre=c['levels'],wide=w['levels'],p95=w['p95Scatter'],peak=w['maxDiffuse'],
                    eligible=bool(w['maxDiffuse']<=baseline['peakLimit'] and w['p95Scatter']<=baseline['scatterLimit']))
    comparison={}
    count=0
    for name in EAST:
        o=sites()[name]
        i=transfer(o,core,12)
        j=transfer(o,wide,12)
        rows=[score(i,j,a,b) for a in PROFILES for b in BUDGETS]
        count+=len(rows)
        eligible=sorted([r for r in rows if r['eligible']],key=lambda k:-k['score'])
        comparison[name]=dict(position=o,accepted=len(eligible),best=eligible[0],
                              at68=next(r for r in eligible if r['power']==68))
    pose=[]
    for dx,dy,dz in ((0,0,0),(.025,0,0),(-.025,0,0),(0,.025,0),(0,-.025,0),(0,0,-.005),(0,0,.005)):
        o=np.array(best['origin'])+np.array((dx,dy,dz))
        i=transfer(o,core,12)
        j=transfer(o,wide,12)
        for turn in (-2.,0.,2.):
            a=best['beam'].copy()
            a[0]+=turn
            pose.append(dict(offset=[dx,dy,dz],turn=turn,**score(i,j,a,best['budget'])))
    equal={}
    coarse=read(src/'survey.json')
    for candidate in coarse['selected']:
        k=candidate['site']
        if k not in ('staff','eastOut','pile0'):
            continue
        t=transfer(candidate['origin'],core,12)
        a=candidate['central']['beam']
        z=evaluation(core,t,a,best['budget'])
        equal[k]=dict(origin=candidate['origin'],beam=a,linear=z['levels'],clear=z['attached'],
                      scatter=z['p95Scatter'],range=z['distance'])
    equal['westSelected']=dict(origin=best['origin'],beam=best['beam'],linear=best['core']['levels'],
        clear=best['core']['attached'],scatter=best['core']['p95Scatter'],range=best['core']['distance'])
    return dict(otherTrials=count,opposed=comparison,equalBudget=best['budget'],atEqualBudget=equal,
             pose=pose,poseProfiles=len(pose),poseWithinScreen=sum(q['eligible'] for q in pose),
             peakRange=[min(q['peak'] for q in pose),max(q['peak'] for q in pose)],
             scatterRange=[min(q['p95'] for q in pose),max(q['p95'] for q in pose)])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=SCRATCH,type=Path)
    src=p.parse_args().root
    data=compare(src)
    dump(src/'challenge.json',data)
    for k,item in data['opposed'].items():
        print(k,item['accepted'],item['best']['score'],item['at68']['score'])
    print('Pose',data['poseWithinScreen'],data['poseProfiles'],data['peakRange'],data['scatterRange'])
    for k,item in data['atEqualBudget'].items():
        print(k,np.round(item['linear'][:4],5),np.round(item['clear'],2),item['scatter'])
