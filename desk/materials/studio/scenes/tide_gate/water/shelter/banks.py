"""Locate the unexpected day shadow without changing or disabling any volume."""
from pathlib import Path
import numpy as np
from PIL import Image
from paths import EYE,SCRATCH,pixel_ray,Surface,dot,read,dump,strips
from screen import hull,test_solar,blocked,safe,assess
from measure import luminance,exr,plate


def envelopes(src,data):
    r,a=plate(src,'shadow')
    x,y,X,Y=r['clip']
    rows,cols=np.mgrid[296:320,694:879]
    q=(rows-y,cols-x)
    cut=(cols>=754)&(cols<814)&(rows>=304)&(rows<307)
    # A primary hit at or beyond the far bank gives a useful line of sight.
    far=a['position'][q][...,1]
    direct=(far>98.25)|(np.linalg.norm(a['position'][q],axis=-1)<.01)
    d=pixel_ray(cols+.5,rows+.5)
    solar=np.array(data['natural']['direction'])
    shape=hull(150.,48.,.405)
    raw=luminance(exr(src/'model-9'/'day.exr')[296:320,694:879])-luminance(a['raw'][q])
    display=np.asarray(Image.open(src/'model-9'/'day.png').convert('RGB')).astype(float)
    display=luminance(display[296:320,694:879])-luminance(a['display'][q])
    out={}
    curves={}
    for bank in data['parts']['air']['banks']:
        if bank['name'] not in ('Western shelf','Eastern shelf','Last shoal'):
            continue
        c=np.array(bank['centre'])
        r=np.array(bank['radii'])
        total=np.zeros(rows.shape)
        shadowed=np.zeros_like(total)
        for t in np.arange(c[1]-r[1]+.05,c[1]+r[1],.10):
            p=EYE+((t-EYE[1])/d[...,1])[...,None]*d
            local=(p-c)/r
            weight=(np.maximum(0.,1.-dot(local,local))**2)*.10*bank['scale']/d[...,1]
            total+=weight
            shadowed+=weight*blocked(p,solar,shape)
        out[bank['name']]=dict(centre=c,radii=r,scale=bank['scale'],
            peakShadow=shadowed.max(),sampledRays=int((shadowed>0.).sum()),
            coreEnvelope=total[cut].mean(),coreInShadow=shadowed[cut].mean(),
            fraction=shadowed[cut].sum()/total[cut].sum())
        if bank['name']=='Last shoal':
            curves['last']=shadowed
    assert len(out)==3
    # Compare the same 60 columns through the candidate shadow and its neighbours.
    u=(cols>=754)&(cols<814)
    take=lambda z:z[u].reshape(len(rows),60).mean(1)
    series=dict(y=rows[:,0],rawLoss=take(raw),displayLoss=take(display),predicted=take(curves['last']))
    series['rawCorrelation']=np.corrcoef(series['rawLoss'],series['predicted'])[0,1]
    series['displayCorrelation']=np.corrcoef(series['displayLoss'],series['predicted'])[0,1]
    w=curves['last']
    return dict(notes='Shape taper before folds or noise, centre sun, ideal ellipsoid. No radiance inference.',
             region=[694,296,879,320],core=[754,304,814,307],step_m=.10,models=out,profile=series,
             behindFraction=direct[cut].mean(),brightBandPixels=int(cut.sum()),
             rawCorrelationBehind=np.corrcoef(w[direct],raw[direct])[0,1],
             displayCorrelationBehind=np.corrcoef(w[direct],display[direct])[0,1])


def alternatives(src):
    """Repeat the design screen keeping the 11 local mist cells clear as well."""
    bounds=read(src/'site.json')
    mist={k:(v['lo'],v['hi']) for k,v in bounds.items() if k.startswith('T1 · ')}
    assert len(mist)==11
    surface=Surface(src)
    coarse=strips(surface,2)
    high=strips(surface,8)
    counts={}
    for name,ymax,lmax in [('original',190,60),('extended',270,84)]:
        valid=[]
        for y in range(90,ymax+1,5):
            for length in range(24,lmax+1,12):
                for mid in np.arange(.27,.48,.015):
                    body=hull(y,float(length),mid)
                    if not safe(body):
                        continue
                    tests=test_solar(body,mist)
                    if min(d['margin'] for tab in tests.values() for d in tab.values())<=0:
                        continue
                    q=assess(coarse,body)
                    valid.append((min(q['per_level']),q['weight'],body))
        valid.sort(key=lambda i:i[:2],reverse=True)
        choices=[]
        for size in sorted({c['radii'][0] for _,_,c in valid}):
            candidate=next(c for _,_,c in valid if c['radii'][0]==size)
            results=assess(high,candidate)
            choices.append(dict(hull=candidate,weight=results['weight'],
                             weakest=min(results['per_level']),profile=results['profile']))
        counts[name]=dict(maxY=ymax,maxLength=lmax,number=len(valid),bestBySize=choices)
    return counts


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=SCRATCH)
    src=parser.parse_args().root
    evidence=envelopes(src,read(src/'open.json'))
    print('Models',evidence['models'])
    print('Profiles',evidence['profile'])
    print('Behind',evidence['behindFraction'],evidence['rawCorrelationBehind'],evidence['displayCorrelationBehind'])
    more=alternatives(src)
    for k,item in more.items():
        print(k,item['number'])
        for candidate in item['bestBySize']:
            print(2*candidate['hull']['radii'][0],np.round(candidate['hull']['centre'],3),
                   np.round([candidate['weight'],candidate['weakest']],5))
    dump(src/'banks.json',dict(registered=evidence,clear=more))


if __name__=='__main__':
    main()
