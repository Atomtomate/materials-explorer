"""Paired model-10 photographs and radiometric evidence. No Blender imports."""
from pathlib import Path
import argparse
import json
from types import SimpleNamespace
import re
import numpy as np
from PIL import Image
from survey import HERE,SCRATCH,assert_frozen,read,dump,digest
from measure import exr,luminance,masked,separation,sliding
from support import ledges
from paths import EYE,unit,strip_mask,vec,project,dot

WGTS=np.array([.2126,.7152,.0722])
BORDER=[504,400,1024,576]


def load(src,tag):
    r=read(src/(tag+'.json'))
    for k,h in r['files'].items():
        assert digest(src/k)==h,k
    q={}
    for k in ('','-print','-Buoys','-Position','-Normal'):
        q[k[1:] if k else 'raw']=exr(src/(tag+k+'.exr')).astype(float)
    q['display']=np.asarray(Image.open(src/(tag+'.png')).convert('RGB')).astype(float)
    assert all(v.shape==q['display'].shape and np.isfinite(v).all() for v in q.values())
    assert r['clip']==BORDER and r['size']==list(q['display'].shape[1::-1])
    return r,q


def original(src,mood):
    ref=assert_frozen(src,mood)
    path=src/'model-10'
    x,y,X,Y=BORDER
    d={}
    for key in ('','-print','-Buoys'):
        name=mood+key+'.exr'
        if not (path/name).exists():
            continue
        assert digest(path/name)==ref['files'][name]
        d[key[1:] if key else 'raw']=exr(path/name)[y:Y,x:X].astype(float)
    assert digest(path/(mood+'.png'))==ref['files'][mood+'.png']
    d['display']=np.array(Image.open(path/(mood+'.png')).convert('RGB'))[y:Y,x:X].astype(float)
    return ref,d


def views(record,control):
    x,y,X,Y=BORDER
    v,u=np.mgrid[y:Y,x:X]
    p=control['Position']
    n=unit(control['Normal'])
    wet=(np.abs(p[...,2])<.0562)&(n[...,2]>.93)&(v>=420)
    model=SimpleNamespace(stamp={'water':record['parts']['water']})
    who=ledges(model,p,unit(p-EYE),n)
    flight=wet&(who>0)
    staff=(np.hypot(p[...,0]-4.2,p[...,1]-4.614)<.18)&(p[...,2]>.055)
    # Pixel masks are defined geometrically, before reading the paired light changes.
    body=(u>=535)&(u<604)&(v>=460)&(v<514)
    bank=(u>=600)&(u<1024)&(v>=420)
    horizon=(v>=402)&(v<426)&(u>=565)
    glint=(u>=857)&(u<915)&(v>=405)
    buoy=(u>=919)&(u<966)&(v>=405)
    ground=(p[...,2]>.74)&(v>=515)
    return dict(all=np.ones_like(wet),flight=flight,staff=staff,apertureVicinity=body,
        water=wet&bank&(who==0),skyTrack=glint,buoyTrack=buoy,outerWater=horizon,
        deck=ground,offGlint=flight&~glint&~buoy,litEnd=flight&(u<710),
        **{'tread'+str(k):wet&(who==k) for k in range(1,5)},
        **{'front'+str(k):wet&(who==4+k) for k in range(1,5)})


def strips(values,dy=0):
    section=masked(values,BORDER,dy).reshape(4,3,10,18,3).mean((-1,-2))
    t,m,f=section[:,0],section[:,1],section[:,2]
    dl=np.minimum(t[1:]-f[:-1],t[1:]-f[1:])
    weakest=dl.min(0)
    floor=t.min(0)
    return dict(weakest=weakest,treadFloor=floor,positive=np.sum(weakest>0),above12=np.sum(weakest>12),
         above18=np.sum(weakest>18),at55=np.sum(floor>55),
         both=np.sum((weakest>12)&(floor>55)),pairPass=(dl>12).sum(1),
         medianWeakest=np.median(weakest),medianTreadFloor=np.median(floor))


def levels(data):
    out={}
    for key in ('display','raw','print','Buoys'):
        if key not in data:
            continue
        a=data[key]
        Y=luminance(a)
        rgb=masked(a,BORDER)
        maxima=np.max(rgb,(2,3))
        avg=rgb.mean((2,3))
        value=masked(Y,BORDER)
        byStrip=value.mean((2,3))
        median=np.median(value,(2,3))
        out[key]=dict(rgb=avg,maximum=maxima,Y=byStrip,medianY=median,trackMax=value.max(),
                      tracksP99=np.percentile(value,99))
        if key in ('raw','display'):
            out[key]['separators']=separation(Y,BORDER)
            out[key]['sliding']=sliding(Y,BORDER)
        if key=='display':
            out[key]['absolute']={str(d):strips(Y,d) for d in (-1,0,1)}
    return out


def split_data(a,b,mask):
    A,B=a[mask],b[mask]
    old,new=A@WGTS,B@WGTS
    dy=new-old
    return dict(a=A.mean(0),b=B.mean(0),meanY=[old.mean(),new.mean()],
         dY=dy.mean(),absY=np.abs(dy).mean(),medianY=[np.median(old),np.median(new)],
         medianDelta=np.median(dy),y95=[np.percentile(old,95),np.percentile(new,95)],
         p99Delta=np.percentile(dy,99),extreme=[old.max(),new.max()],
         minMaxDelta=[dy.min(),dy.max()])


def stats(base,now,mask):
    assert mask.sum()>0
    q=dict(n=mask.sum())
    for key in ('display','raw','Buoys','print'):
        if key in base and key in now:
            q[key]=split_data(base[key],now[key],mask)
    a=base['display'][mask]
    b=now['display'][mask]
    group={}
    for label,check in [('at255',lambda t:(t>=255).any(-1)),('white',lambda t:(t>=250).all(-1)),
                        ('bright',lambda t:t@WGTS>=180)]:
        before,after=check(a),check(b)
        group[label]=dict(before=before.sum(),after=after.sum(),new=(after&~before).sum(),
                          gone=(before&~after).sum())
    q['clipping']=group
    if 'raw' in q and 'Buoys' in q:
        q['otherGroupsDelta']=q['raw']['dY']-q['Buoys']['dY']
        residual=(now['raw'][mask]-base['raw'][mask])-(now['Buoys'][mask]-base['Buoys'][mask])
        q['otherGroupsAbs']=np.abs(luminance(residual)).mean()
    return q


def same(A,B,alternate=False):
    for k in ('mood','view','camera','device','version','volumeBounces','lights',
              'exposure','clampIndirect','natural','fit','fittings','craft','source',
              'objects','materials','faces','vertices','samples','seed','lightgroups',
              'held','geometry','clip','size','fullSize','parts','addedSources'):
        assert A[k]==B[k],k
    if alternate:
        # The diagnostic sweep uses the shot's nominated positive scale.
        # The dark fitting itself remains at zero for every budget.
        def guards(seq):
            return [[m,bool(active),state,value>0] for m,active,state,value in seq]
        assert len(A['switches'])==len(B['switches'])==12
        assert guards(A['switches'])==guards(B['switches'])
        assert all(v==B['lamp']['strength'] for m,a,s,v in B['switches'] if v>0)
    else:
        assert A['switches']==B['switches']
    assert A['lamp']['state']=='control' and A['lamp']['strength']==0 and not A['lamp']['lit']
    assert B['lamp']['state']=='field' and B['lamp']['strength']>0 and B['lamp']['lit']
    for k in ('origin','axis','hood','seat','colour','emitter','aperture_m2','lightgroup'):
        assert A['lamp'][k]==B['lamp'][k]


def save_plate(rgb,name,output):
    dst=output/(name+'.webp')
    a=rgb.astype(np.uint8)
    Image.fromarray(a).save(dst,lossless=True)
    with Image.open(dst) as im:
        assert np.array_equal(a,np.array(im.convert('RGB')))
    return digest(dst)


def summary(src,mood,tagA,tagB,save=False,out=HERE,variant=None):
    before,a=load(src,tagA)
    after,b=load(variant or src,tagB)
    same(before,after,variant is not None)
    ref,base=original(src,mood)
    for k in ('camera','natural','fit','fittings','craft','device','source','seed','version','lights','lightgroups'):
        assert ref[k]==before[k],k
    masks=views(before,a)
    detail={label:stats(a,b,mask) for label,mask in masks.items()}
    plain={label:stats(base,a,masks[label]) for label in ('all','flight','staff','apertureVicinity')}
    diff={k:float(np.max(np.abs(b[k]-a[k]))) for k in ('Position','Normal')}
    # Native sample counts, unchanged hardware, fields and switch proof.
    result=dict(name=mood,tags=[tagA,tagB],drift=diff,regions=detail,mountOnly=plain,
         original=levels(base),dark=levels(a),lit=levels(b),lamp=after['lamp'],geometry=before['geometry'],
         held=before['held'],switches=before['switches'],fieldSwitches=after['switches'],
         files={r['tag']:r['files'] for r in (before,after)},
         inputs={r['tag']:r['addedSources'] for r in (before,after)},
         seconds={r['tag']:r['timeWithQueue_s'] for r in (before,after)},
         originalFiles=ref['files'],params={k:before[k] for k in
                ('view','camera','device','version','volumeBounces','lights','exposure','clampIndirect',
                'natural','fit','fittings','craft','source','objects','materials','faces','vertices',
                'samples','seed','lightgroups','clip','size','fullSize')})
    for key in ('dark','lit'):
        q=result[key]['display']
        print(mood,key,'displayY',np.round(q['Y'],2),
              'separators',q['separators']['above05'],'absolute',q['absolute']['0'])
    print('Drift',diff)
    for k,row in detail.items():
        s=row['display']
        print(k,row['n'],'Y',np.round(s['meanY'],1),'change',round(s['dY'],2),
           'Δraw',round(row['raw']['dY'],5),'Buoys',round(row['Buoys']['dY'],5),
           'clip',row['clipping']['at255']['new'])
    if save:
        result['plates']={k+'.webp':save_plate(v['display'],k,out) for k,v in ((tagA,a),(tagB,b))}
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=SCRATCH)
    parser.add_argument('--mood',choices=['night','dawn'],default='night')
    parser.add_argument('--dark')
    parser.add_argument('--lit')
    parser.add_argument('--save',action='store_true')
    a=parser.parse_args()
    tagA=a.dark or a.mood+'-dark'
    tagB=a.lit or a.mood+'-lit'
    result=summary(a.root,a.mood,tagA,tagB,a.save)
    out=(HERE if a.save else a.root)/(tagB+'-meter.json')
    dump(out,result)
    print('Saved',out)


if __name__=='__main__':
    main()
