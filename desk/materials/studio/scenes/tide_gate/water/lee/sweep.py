"""Spatial support, subpixel registration and phase checks. No light transport."""
from optical import *
from support import angle
import argparse

TIMES = np.arange(12)*.137
FIELDS = ('quiet','directional','bound')
STRENGTHS = (.875,.75,.625,.50,.375,.25,.125)


def water(src):
    prof=Profile(src)
    # First-hit positions come from the frozen eye. Use a single selection
    # for all cases. Stay inside the host's unblended quiet plateau.
    p=exr(src/'day-quiet-Position.exr')
    n=exr(src/'day-quiet-Normal.exr')
    y,x=np.mgrid[420:576,600:1024]
    pick=(y-BORDER[1],x-BORDER[0])
    q=p[pick]
    z=prof.mesh(q[...,0],q[...,1])[0]
    use=(np.abs(q[...,2]-z)<.00025)&(n[pick][...,2]>.93)
    x,y=x[use],y[use]
    hit=prof.sample(x+.5,y+.5)
    safe=hit.island&(hit.x<6.26)&(hit.y<8.08)&(hit.y>.49)
    return prof,x[safe],y[safe]


def support(prof):
    u,v=points()
    ref=prof.sample(u+.5,v+.5)
    trace=trace_extent(prof,ref.x,ref.y)
    hard=trace['footprintFraction']
    rm=trace['directionalRMS']
    assert np.allclose(rm,ref.slope('directional'))
    assert np.all(ref.island) and np.all(ref.slope('bound')==0.)
    return dict(shape=list(u.shape),num=u.size,xBounds=[ref.x.min(),ref.x.max()],
          qBounds=[ref.q.min(),ref.q.max()],heightLimits=trace['heightLimits'],
          dryHitPower=hard.mean((1,2,3)),dryByCourse=hard.mean((2,3)),
          frontPower=trace['frontFraction'].mean(),frontByCourse=trace['frontFraction'].mean((1,2)),
          originalRMS=np.sqrt(prof.energy.sum()),directionalRMS=np.sqrt((rm*rm).mean()),
          rmsByCourse=np.sqrt((rm*rm).mean((1,2))),rmsFullDry=np.sqrt((1.-hard.mean((1,2,3)))*prof.energy.sum()),
          componentFraction=prof.energy/prof.energy.sum())


def row(s,truth,n,where=None):
    labels=s.classify(n)
    v=s.compare(truth,labels,where)
    counts=v['original'].reshape(4,4).sum(1)
    hits=v['hits'].reshape(4,4).sum(1)
    return dict(overall=v['hits'].sum()/v['total'],byPart=hits/counts,byCourse=v['share'],
        sameLevel=v['sameLevel'],shift95=np.asarray(v['offsetQ_m'])[:,1],through=v['meanThrough'],
        meanAbsThroughChange=v['meanAbsThroughChange'])


def forecast(src,modes=FIELDS):
    prof,x,y=water(src)
    s=prof.sample(x+.5,y+.5)
    assert np.all(s.island)
    truth=s.classify(s.n)
    core=truth[0]>0
    data={name:[] for name in (*modes,*STRENGTHS)}
    for t in TIMES:
        reuse=s.tangents('quiet',t)
        for key,rows in data.items():
            n=s.normal(key,t,reuse=reuse if key in ('quiet','bound') or key in STRENGTHS else None)
            rows.append(row(s,truth,n))
    result=dict(samples=len(x),selected=core.sum(),phase_s=TIMES,
       labels=LABELS,truthCounts=np.bincount(truth[0],minlength=17)[1:],modes={})
    for key,rows in data.items():
        moments={}
        for metric in rows[0]:
            u=np.array([v[metric] for v in rows])
            moments[metric]=dict(mean=u.mean(0),minimum=u.min(0),maximum=u.max(0),first=u[0])
        rms=s.slope(key)[core]
        result['modes'][str(key)]=dict(byPhase=rows,stats=moments,rms=np.sqrt(np.mean(rms*rms)),
            affected=(rms<.0639999).mean(),belowHalf=(rms<.032).mean())
        print('Short field',key,'slope RMS',round(result['modes'][str(key)]['rms'],5),
            'retained, stone / riser / lip / thin line',np.round(moments['byPart']['mean'],3),
            'q95, mm',np.round(moments['shift95']['mean']*1000),flush=True)
    return result


def registration(src,mode,sub=4,out=None,shifted=False):
    prof,x,y=water(src)
    shot='day-'+mode
    folder=src/'second' if shifted else src
    meta=read(folder/(shot+'.json'))
    dt=meta['shortClock']['seconds'] if shifted else 0.
    clip=meta['clip']
    assert clip==([600,420,1024,576] if shifted else BORDER)
    a=exr(folder/(shot+'-Normal.exr'))
    pos=exr(folder/(shot+'-Position.exr'))
    original=exr(src/'day-quiet-Position.exr')
    sel=(y-clip[1],x-clip[0])
    target=a[sel]
    reference=original[y-BORDER[1],x-BORDER[0]]
    hist=np.zeros((len(y),17),dtype=np.int16)
    nSum=np.zeros_like(target,dtype=float)
    transfer=np.zeros((16,17),dtype=np.int64)
    first=[]
    count=0
    for dy in filter_nodes(sub):
        for dx in filter_nodes(sub):
            r=prof.sample(x+.5+dx,y+.5+dy)
            n=r.normal(mode,dt)
            truth=r.classify(r.n)
            current=r.classify(n)
            hist[np.arange(len(y)),current[0]]+=1
            q=r.compare(truth,current)
            transfer+=q['transition']
            nSum+=n
            count+=int(r.island.sum())
            first.append(q['meanThrough'])
    err=angle(target,nSum)
    assert np.isfinite(err).all()
    pure=np.max(hist,axis=1)>=.75*sub**2
    labels=hist.argmax(1)
    labels[~pure]=0
    # The ideal first-hit ground truth is geometric. These images never
    # substitute a predicted colour for the measured camera sample.
    filename='rays-'+mode+'.npz'
    dest=folder if out is None else out
    np.savez_compressed(dest/filename,x=x,y=y,hist=hist,labels=labels,sub=sub)
    main=np.diag(transfer[:,1:])
    counts=transfer.sum(1)
    assert counts.min()>0
    return dict(label=mode,box=[600,420,1024,576],samplePixels=len(y),sub=sub,
        totalRays=len(y)*sub**2,interiorRays=count,transfer=transfer,labels=LABELS,
        retained=main/counts,byPart=main.reshape(4,4).sum(1)/counts.reshape(4,4).sum(1),
        normalErrorDeg=np.percentile(err,[50,90,95,99]),meanThrough=np.mean(first),
        maxPositionShift=np.abs(pos[sel]-reference).max(),
        purePixels=np.bincount(labels,minlength=17)[1:],uncertain=(~pure).sum(),
        footprint=(hist[:,1:]/sub**2).sum(0),cache=filename,hash=digest(dest/filename))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=ROOT,type=Path)
    p.add_argument('--forecast',action='store_true')
    p.add_argument('--cases',nargs='+',default=list(FIELDS))
    p.add_argument('--map',nargs='+')
    p.add_argument('--shifted',action='store_true',help='Use the second clock for registration only')
    p.add_argument('--out',default='phase.json')
    a=p.parse_args()
    if a.shifted and a.forecast:
        p.error('The forecast covers all clocks. Use --shifted with --map only.')
    base=support(Profile(a.root))
    print('Central dry obstruction',base['dryHitPower'],'straight',base['frontPower'],
         'RMS',base['directionalRMS'],flush=True)
    if a.forecast:
        dump(a.root/a.out,dict(central=base,whole=forecast(a.root,tuple(a.cases))))
    for field in (a.map or ()):
        r=registration(a.root,field,shifted=a.shifted)
        print(field,r['samplePixels'],'rays',r['totalRays'],'normal error',r['normalErrorDeg'],
              'positions',r['maxPositionShift'],'retained',r['byPart'],flush=True)
        folder=a.root/'second' if a.shifted else a.root
        dump(folder/('rays-'+field+'.json'),r)
