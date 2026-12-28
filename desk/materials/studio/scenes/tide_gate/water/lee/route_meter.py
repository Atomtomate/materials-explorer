"""Audit the measured glossy/transmission light contributions in unfiltered linear RGB."""
from optical import *
from readout import raw
import argparse

CLIP = [744,432,952,576]
ORDER = ['T1/F1','T2/F2','T3/F3','T4/F4','T2/F1','T3/F2','T4/F3']


def measure(src,key):
    tag='day-'+key
    small=src/'passes'
    r=raw(small,tag)
    full=raw(src,tag)
    assert r['main']==digest(src/(tag+'.json'))
    assert r['clip']==CLIP and full['clip']==BORDER
    for name in ('graph','source','seed','samples','settings','natural','parts','camera','device','exposure'):
        assert r[name]==full[name],name
    assert r['held']==full['held'] and r['restored']==full['originalGraph']
    def fetch(suffix):
        return exr(small/(tag+suffix+'.exr')).astype(float)
    frames=dict(total=fetch(''))
    for item in ('Glossy','Transmission'):
        colour=fetch('-'+item+'Color')
        frames[item]=sum(colour*fetch('-'+item+k) for k in ('Direct','Indirect'))
        frames[item+'Direct']=colour*fetch('-'+item+'Direct')
    frames['residual']=frames['total']-frames['Glossy']-frames['Transmission']
    x0,y0,x1,y1=CLIP
    bounds=(slice(y0-BORDER[1],y1-BORDER[1]),slice(x0-BORDER[0],x1-BORDER[0]))
    drift={}
    for suffix in ('','-Position','-Normal'):
        d=np.abs(exr(src/(tag+suffix+'.exr'))[bounds]-fetch(suffix))
        drift[suffix or 'raw']=dict(peak=d.max(),mean=d.mean())
    assert drift['-Position']['peak']<1.e-5 and drift['-Normal']['peak']<.00001
    assert drift['raw']['mean']<.00001
    result={}
    for name,rgb in frames.items():
        Y=luminance(rgb)
        g=masked(Y,CLIP).reshape(4,3,10,18,3).mean((-1,-2))
        t,f=g[:,0],g[:,2]
        gap=np.vstack((t-f,t[1:]-f[:-1]))
        levels=g.mean(2)
        result[name]=dict(levels=levels,gaps=gap,mean=gap.mean(1),neg=(gap<=0).sum(1),
            absMean=masked(np.abs(Y),CLIP).mean(),
            absPeak=masked(np.abs(Y),CLIP).max(),stripMean=levels.mean())
        if name in ('total','Glossy','Transmission'):
            result[name].update(relative=separation(Y,CLIP),slide=sliding(Y,CLIP))
    G,T,V=[result[k]['gaps'] for k in ('Glossy','Transmission','total')]
    assert np.allclose(G+T+result['residual']['gaps'],V)
    diff=dict(reflectedShare=result['Glossy']['stripMean']/result['total']['stripMean'],
              byRole=result['Glossy']['levels']/result['total']['levels'],
              spreadGloss=np.std(G,axis=1),spreadTrans=np.std(T,axis=1),
              loss=(V<=0).sum(),lossByPair=(V<=0).sum(1),
              overturnedByGloss=((T>0)&(V<=0)&(G<0)).sum(),
              lostTransmission=(T<=0).sum(),negativeGloss=(G<0).sum(),
              transPositiveGroups=(T.min(0)>0).sum(),combinedPositiveGroups=(V.min(0)>0).sum(),
              transMedianMin=np.median(T.min(0)),totalMedianMin=np.median(V.min(0)))
    return dict(order=ORDER,drift=drift,parts=result,explanation=diff,
                files=r['files'],inputs=r['inputs'],seconds=r['timeWithQueue_s'])


def describe(record):
    a=record['parts']
    e=record['explanation']
    print('Gloss fraction',round(e['reflectedShare'],4),'lost pairs',e['loss'],
         'despite positive transmission',e['overturnedByGloss'],
         'transmission comparisons <= 0',e['lostTransmission'])
    for k in ('total','Transmission','Glossy'):
        print(k,'positive signature',np.round(a[k]['mean'],4),
              'groups',a[k]['relative']['above05'],a[k]['slide']['above05'])
    print('Residual',a['residual']['absMean'],'opposition',e['lossByPair'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=ROOT,type=Path)
    p.add_argument('--cases',nargs='+',default=['quiet','bound'])
    a=p.parse_args()
    record={}
    for k in a.cases:
        print('Model-13',k)
        record[k]=measure(a.root,k)
        describe(record[k])
    dump(a.root/'routes.json',record)
