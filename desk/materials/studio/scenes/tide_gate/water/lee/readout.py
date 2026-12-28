"""Image measurements for the held model-13 crop. No Blender imports."""
from optical import *
from support import angle
import argparse
sys.path.insert(0,str(HERE.parent/'lantern'))
from highlights import rgb16

TAGS=('quiet','bound','directional','pocket')


def raw(src,tag):
    r=read(src/(tag+'.json'))
    for key,h in r['files'].items():
        assert digest(src/key)==h,key
    return r


def load(src,tag,border=BORDER):
    r=raw(src,tag)
    def data(suffix):
        return exr(src/(tag+suffix+'.exr')).astype(float)
    frames={k:data('-'+k) for k in ('Normal','Position','Natural','Buoys','print')}
    frames['raw']=data('')
    frames['full']=rgb16(src/(tag+'.png'))
    frames['display']=(frames['full']>>8).astype(float)
    assert np.array_equal(frames['display'],np.asarray(Image.open(src/(tag+'.png')).convert('RGB')))
    assert all(list(a.shape[1::-1])==r['size'] for a in frames.values())
    assert r['clip']==border
    return r,frames


def save_plate(folder,tag,rgb):
    f=folder/(tag+'.webp')
    Image.fromarray(rgb.astype(np.uint8)).save(f,lossless=True,method=6,exact=True)
    assert np.array_equal(np.asarray(Image.open(f).convert('RGB')),rgb)
    return digest(f)


def reference(src,tag,state,A):
    label=state['mood']
    folder=src/'model-13'
    r=read(folder/(label+'.json'))
    assert r['size']==state['fullSize']
    for k in ('view','camera','device','version','seed','samples','volumeBounces','lights',
              'exposure','clampIndirect','natural','fit','fittings','craft','source',
              'objects','materials','faces','vertices','lightgroups'):
        assert state[k]==r[k],k
    for k in ('water','focusing','openSea','causeway','bent','inspection'):
        assert r['parts'][k]==state['parts'][k],k
    L,T,R,B=state['clip']
    out={}
    for name,file in (('raw',label+'.exr'),('print',label+'-print.exr'),('display',label+'.png'),
                      ('Natural',label+'-Natural.exr'),('Buoys',label+'-Buoys.exr')):
        assert digest(folder/file)==r['files'][file]
        if name=='display':
            ref=np.array(Image.open(folder/file).convert('RGB')).astype(float)
        else:
            ref=exr(folder/file).astype(float)
        delta=np.abs(A[name]-ref[T:B,L:R])
        out[name]=dict(maximum=delta.max(),mean=delta.mean(),strips=masked(delta,BORDER).mean())
    return dict(reference=digest(folder/(label+'.json')),files=out)


def longest(bits):
    a=best=0
    for k in bits:
        a=(a+1) if k else 0
        best=max(a,best)
    return best


def seven(levels,display=True):
    t,f=levels[:4],levels[4:]
    near=np.vstack((t,t[1:]))
    far=np.vstack((f,f[:-1]))
    gaps=near-far
    frac=gaps/np.maximum(near+far,1.e-10)
    worst=gaps.min(0)
    weak=frac.min(0)
    q=dict(count=len(worst),medianGap=np.median(worst),minGap=worst,
           medianRelative=np.median(weak),relative=(weak>.05).sum(),weakest=frac.argmin(0),
           allPositive=(worst>0.).sum(),gapByFace=np.median(gaps,1),relativeByFace=np.median(frac,1),
           eachRelative=(frac>.05).sum(1))
    if display:
        q.update(counts=[(worst>k).sum() for k in (8,12,16)],eachAbove12=(gaps>12.).sum(1),
             longest12=longest(worst>12.),passed12=np.flatnonzero(worst>12.))
    return q


def anchors(Y,display=True,border=BORDER):
    track=masked(Y,border)
    t=track.reshape(4,3,10,18,3).mean((-1,-2))
    seq=np.vstack((t[:,0],t[:,2]))
    extras=[]
    for d in (-1,0,1):
        a,b=separation(Y,border,d),sliding(Y,border,d)
        extras.append([a['above05'],b['above05'],b['longestPass'],a['median']])
    return dict(levels=track.mean((2,3)),six=separation(Y,border),slide=sliding(Y,border),
          seven=seven(seq,display),offset=extras)


def reg(src,tag):
    ref=read(src/('rays-'+tag+'.json'))
    key=src/ref['cache']
    assert digest(key)==ref['hash']
    a=np.load(key)
    return {k:a[k] for k in a.files}


def bins(r):
    # At least six pure stone and six pure vertical-face samples at each
    # level. Both blue trim strips and the exposed dry landing are excluded.
    x=r['x']
    labels=r['labels']
    count={}
    for left in range(614,1011,18):
        w=(x>=left)&(x<left+18)
        pop=np.bincount(labels[w],minlength=17)[1:9]
        if pop.min()>=6:
            count[left]=pop
    return count


def groups(Y,r,starts,display=True,border=BORDER):
    lefts=sorted(starts)
    x,y=r['x'],r['y']
    area=[]
    val=[]
    samples=Y[y-border[1],x-border[0]]
    labels=r['labels']
    for left in lefts:
        w=(x>=left)&(x<left+18)
        s=[samples[w&(labels==j)] for j in range(1,9)]
        assert all(len(a)>=6 for a in s)
        val.append([np.median(a) for a in s])
        area.append([len(a) for a in s])
    levels=np.asarray(val).T
    return dict(starts=lefts,area=area,levels=levels,gaps=seven(levels,display),
        roleMedian=[np.median(samples[labels==j]) for j in range(1,17)],
        roleMean=[np.mean(samples[labels==j]) for j in range(1,17)])


def footprints(A,r):
    z=A['Position']
    x,y=z[...,0],z[...,1]
    normal=A['Normal']
    q=y+lee.SKEW*(x-.9)
    Y,X=np.mgrid[BORDER[1]:BORDER[3],BORDER[0]:BORDER[2]]
    wet=(np.abs(z[...,2])<.0562)&(normal[...,2]>.93)&(y>0.)
    shelf=np.zeros_like(wet)
    shelf[r['y']-BORDER[1],r['x']-BORDER[0]]=(r['hist'][:,1:].sum(1)>=12)
    return dict(all=np.ones_like(wet),flight=shelf,wetOther=wet&~shelf,
         shoulder=wet&~shelf&(q<9.5)&(x>.25),channel=wet&(y>=9.6)&(q>11.),
         staff=(np.hypot(x-4.2,y-4.614)<.18)&(z[...,2]>.055),
         causeway=(q>10.33)&(x>4.26)&(z[...,2]>.065)&(z[...,2]<.30)&(X>883),
         glint=wet&(X>=824)&(X<891),deck=(z[...,2]>.74)&(Y>=515)&(X<839),
         blueNear=shelf&(X>720)&(X<899)&(Y>500),openLeft=wet&(X<649))


def regional(A,B,mask):
    result={}
    for label,m in mask.items():
        assert m.any(),label
        q=dict(n=m.sum())
        for key in ('display','raw','print','Natural','Buoys'):
            a,b=A[key][m],B[key][m]
            old,new=luminance(a),luminance(b)
            change=new-old
            q[key]=dict(mean=[old.mean(),new.mean()],delta=change.mean(),mae=np.abs(change).mean(),
                rms=np.sqrt(np.mean(change**2)),rgb=[a.mean(0),b.mean(0)],
                p95Abs=np.percentile(np.abs(change),95),stdev=[old.std(),new.std()])
        a,b=(np.any(data['full'][m]==65535,axis=1) for data in (A,B))
        q['ceiling']=dict(before=a.sum(),after=b.sum(),new=(b&~a).sum(),lost=(a&~b).sum())
        q['position']=np.abs(A['Position'][m]-B['Position'][m]).max()
        q['normals']=np.percentile(angle(A['Normal'][m],B['Normal'][m]),[50,95,99,100])
        result[label]=q
    return result


def fields(src,mood,cases,save=None):
    R,A=load(src,mood+'-quiet')
    ref=reference(src,mood+'-quiet',R,A)
    allR={k:reg(src,k) for k in cases}
    masks=footprints(A,allR['bound'])
    shared=sorted(set.intersection(*(set(bins(q)) for q in allR.values())))
    base=sorted(bins(allR['bound']))
    data=dict(ref=ref,staticStarts=base,sharedStarts=shared,shots={})
    for key in cases:
        tag=mood+'-'+key
        S,F=load(src,tag)
        for k in ('held','originalGraph','source','seed','samples','settings','natural','mesh',
                  'lightgroups','lights','clip','parts','camera','version','device','exposure'):
            assert R[k]==S[k],k
        restored=read(src/(tag+'-check.json'))
        assert S['held']==restored['held'] and restored['restored']==S['originalGraph']
        assert restored['installed']==S['graph']
        if mood=='day':
            assert np.count_nonzero(F['Buoys'])==0 and not any(S['lights'].values())
            assert np.abs(F['raw']-F['Natural']).mean()<1.e-6
        if save is not None:
            save_plate(save,tag,F['display'])
        snap=dict(change=S['change'],graph=S['graph'],wall_s=S['timeWithQueue_s'],
                  files=S['files'],inputs=S['inputs'],regions=regional(A,F,masks))
        for kind in ('raw','print','display'):
            is_display=kind=='display'
            Y=luminance(F[kind])
            detail=snap[kind]=dict(fixed=anchors(Y,is_display),
                    broad=groups(Y,allR['bound'],base,is_display),
                    shared=groups(Y,allR['bound'],shared,is_display),
                    aligned=groups(Y,allR[key],shared,is_display))
            q=detail['fixed']
            print(tag,kind,'fixed',q['six']['above05'],q['slide']['above05'],'relative seven',
                *[detail[k]['gaps']['relative'] for k in ('broad','shared','aligned')],
                'over 12',*[detail[k]['gaps'].get('counts') for k in ('broad','shared','aligned')],
                'median gap',*[round(detail[k]['gaps']['medianGap'],4) for k in ('broad','shared','aligned')])
        data['shots'][key]=snap
    return data


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=ROOT,type=Path)
    p.add_argument('--mood',default='day')
    p.add_argument('--cases',nargs='+',default=list(TAGS))
    p.add_argument('--save',action='store_true')
    p.add_argument('--out',default='meter.json')
    a=p.parse_args()
    state=fields(a.root,a.mood,a.cases,HERE if a.save else None)
    print('Fixed groups',state['staticStarts'],'overlap',state['sharedStarts'])
    dump(a.root/a.out,state)
