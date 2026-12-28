"""Report sensitivity to changing the width and start of the seven adjacent gaps.

This is a secondary check of the preselected groups, never a search for the
best threshold, location or phase. Neighbouring groups overlap substantially.
"""
import argparse
import numpy as np
from optical import ROOT,read,dump,BORDER,luminance
from readout import TAGS,reg,load,seven
from phase_meter import CLIP

LEFT,RIGHT=758,992
# Thirteen is the smallest width with at least six samples for all eight
# regions in every registered image and every shifted group.
WIDTHS=(13,18,24,36)


def measure(image,registration,expected,clip=BORDER):
    x,y=registration['x'],registration['y']
    L=luminance(image)[y-clip[1],x-clip[0]]
    planes=[]
    for j in range(1,9):
        ok=(registration['labels']==j)&(x>=LEFT)&(x<RIGHT)
        order=np.argsort(x[ok])
        planes.append((x[ok][order],L[ok][order]))
    result={}
    for width in WIDTHS:
        left=np.arange(LEFT,RIGHT-width+1)
        data=[]
        counts=[]
        for u,v in planes:
            a,b=np.searchsorted(u,[left,left+width])
            counts.append(b-a)
            assert min(b-a)>=6
            data.append([np.median(v[i:j]) for i,j in zip(a,b)])
        stats=seven(np.array(data))
        worst=stats['minGap']
        valid=worst>12.
        edges=np.diff(np.r_[False,valid,False].astype(int))
        starts=left[edges[:-1]==1]
        ends=left[edges[1:]==-1]
        window=np.array([[a,b] for a,b in zip(starts,ends)],dtype=int).reshape(-1,2)
        assert np.sum(ends-starts+1)==stats['counts'][1]
        if width==18:
            assert np.allclose(worst[::18],expected)
        result[str(width)]=dict(n=len(left),minimumPopulation=np.min(counts),passing=stats['counts'],
            longest=stats['longest12'],median=stats['medianGap'],intervals=window,
            reversed=(worst<=0.).sum(),low=np.percentile(worst,25),high=np.percentile(worst,75))
    return result


def evaluate(src=ROOT,later=True):
    ref=reg(src,'bound')
    out=dict(first=LEFT,last=RIGHT-1,criteria=[8,12,16],registered={})
    baselines=read(src/'meter.json')['shots']
    for case in TAGS:
        _,A=load(src,'day-'+case)
        record=out['registered'][case]={}
        for role,mask in [('broad',ref),('aligned',reg(src,case))]:
            flat=baselines[case]['display'][role]['gaps']['minGap']
            record[role]=measure(A['display'],mask,flat)
    if later:
        out['shifted']={}
        for case,s in read(src/'second.json')['shots'].items():
            _,A=load(src/'second','day-'+case,CLIP)
            record=out['shifted'][case]={}
            for role,mask in [('broad',ref),('aligned',reg(src/'second',case))]:
                flat=s['display'][role]['gaps']['minGap']
                record[role]=measure(A['display'],mask,flat,CLIP)
    return out


if __name__=='__main__':
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=ROOT,type=Path)
    p.add_argument('--first-only',action='store_true')
    a=p.parse_args()
    data=evaluate(a.root,not a.first_only)
    for key in ('registered','shifted'):
        for k,r in data.get(key,{}).items():
            for system,table in r.items():
                print(key,k,system,'width / passing 12 / total / longest / median gap',
                      [(w,t['passing'][1].item(),t['n'],t['longest'],round(float(t['median']),1))
                        for w,t in table.items()])
    if not a.first_only:
        dump(a.root/'continuity.json',data)
