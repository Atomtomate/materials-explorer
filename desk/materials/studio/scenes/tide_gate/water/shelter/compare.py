"""Matched controls for the sky experiment. Always measure before WebP encoding."""
import argparse
import hashlib
import math
from pathlib import Path
import re
import numpy as np
from PIL import Image
from paths import (EYE,F,Surface,SCRATCH,HERE,strip_mask,unit,dot,vec,read,dump,
                   project,points)
from measure import plate,masked,luminance,exr,digest,separation,sliding
from support import ledges
from screen import SUNS,slope_range


def timing(src):
    """Only estimate post-acquisition times. Queue messages are rounded to 0.1 s."""
    data={}
    for file,tags in (('open.log',('open',)),('look.log',('inspection',)),('fly.log',('ship','shadow')),
                      ('air.log',('air',))):
        logfile=src/file
        if not logfile.is_file():
            continue
        raw=logfile.read_bytes()
        log=raw.decode('utf-16' if raw[:2] in (b'\xff\xfe',b'\xfe\xff') else 'utf-8-sig',errors='replace')
        wait=re.findall(r'CYCLES_SLOT Acquired after ([.0-9]+) s',log)
        if len(wait)!=len(tags):
            continue
        for tag,num in zip(tags,wait):
            r=read(src/(tag+'.json'))
            whole=r.get('elapsedWithQueue_s',r.get('secondsWithQueue'))
            data[tag]=dict(withQueue=whole,wait=float(num),estimatedAfterSlot=round(whole-float(num),3))
    return data


def plate_stats(a,rect):
    waves={k:luminance(a[k]) for k in ('raw','gloss','trans','display')}
    vals={k:masked(v,rect).mean((-1,-2)) for k,v in waves.items()}
    for key in ('raw','display'):
        vals[key+'Separators']=separation(waves[key],rect)
        vals[key+'Sliding']={str(k):sliding(waves[key],rect,k) for k in (-1,0,1)}
        vals[key+'Nudge']=[separation(waves[key],rect,k)['above05'] for k in (-1,1)]
    vals['glossShare']=vals['gloss']/vals['raw']
    vals['residual']=vals['raw']-vals['gloss']-vals['trans']
    patch=masked(a['display'],rect)
    vals['stripRGB']=patch.mean((0,1,2,3))
    vals['blueFraction']=vals['stripRGB'][2]/vals['stripRGB'].sum()
    return vals


def change(was,now,mask):
    """Brightness change and blue fraction on the identical membership mask."""
    assert mask.sum()>0
    a,b=was[mask],now[mask]
    Y0,Y1=luminance(a),luminance(b)
    rgb0,rgb1=a.mean(0),b.mean(0)
    return dict(n=len(a),a=rgb0,b=rgb1,blueShare=[rgb0[2]/rgb0.sum(),rgb1[2]/rgb1.sum()],
                luminance=[Y0.mean(),Y1.mean()],relativeY=Y1.mean()/Y0.mean()-1.,
                meanAbsDeltaY=np.abs(Y1-Y0).mean(),p95AbsDeltaY=np.percentile(np.abs(Y1-Y0),95),
                p99AbsDeltaY=np.percentile(np.abs(Y1-Y0),99))


def regions(s,r,base):
    rect=r['clip']
    x0,y0,x1,y1=rect
    y,x=np.mgrid[y0:y1,x0:x1]
    pos=base['position']
    normal=unit(base['normal'].astype(float))
    water=(np.abs(pos[...,2])<.05)&(normal[...,2]>.93)&(x>=600)&(y>=421)
    # Position is the first camera sample. Only test actual boundary points.
    idx=np.where(water)
    z=s.mesh(pos[idx][...,0],pos[idx][...,1])[0]
    water[idx]&=np.abs(pos[idx][...,2]-z)<.00025
    direction=unit(pos-EYE)
    who=ledges(s,pos,direction,normal)
    staff=(np.hypot(pos[...,0]-4.2,pos[...,1]-4.614)<.18)&(pos[...,2]>.05)
    return dict(flight=water&(who>0),clearWater=water&(who==0),staff=staff,
                full=np.ones(y.shape,bool),**{'return'+str(j):water&(who==j+4) for j in range(1,5)})


def band(a,b,mask,offset=(0,0)):
    """A transparent screening rule for a horizontal four-code dark stripe."""
    count=0
    best=0
    diff=luminance(b)-luminance(a)
    for row in ((diff<-4)&mask):
        count=0
        for dark in row:
            count=count+1 if dark else 0
            best=max(best,count)
    box=(3,60)
    def sums(x):
        im=np.pad(x,((1,0),(1,0))).cumsum(0).cumsum(1)
        h,w=box
        return im[h:,w:]+im[:-h,:-w]-im[h:,:-w]-im[:-h,w:]
    windows=sums(mask.astype(float))>=math.prod(box)
    avg=sums(diff)/math.prod(box)
    values=avg[windows]
    regions=(avg<-4)&windows
    j,i=np.nonzero(regions)
    if len(j):
        x,y=offset
        h,w=box
        bbox=[int(x+i.min()),int(y+j.min()),int(x+i.max()+w),int(y+j.max()+h)]
        k=avg[j,i].argmin()
        worst=[int(x+i[k]),int(y+j[k]),int(x+i[k]+w),int(y+j[k]+h)]
    else:
        bbox=worst=None
    return dict(longestRunOver4Codes=best,window=list(box),windows=int(windows.sum()),
                mostNegative=float(values.min()) if len(values) else None,
                windowsDarkerThan4Codes=int(np.sum(values<-4)),affectedBounds=bbox,worstWindow=worst)


def solar_summary():
    """Both dawn cones are inside the camera's angular aperture, including edges."""
    import itertools
    report={}
    for az,elev,diam in SUNS:
        bounds=slope_range(az,elev,diam)
        rays=np.array([(a,1.,b) for a,b in itertools.product(*bounds)])
        u,v=project(EYE+rays)
        report[str(az)]=dict(diameter=diam,elevation=elev,x=[min(u),max(u)],y=[min(v),max(v)])
    return report


def shadow_box(solar):
    """Project the daylight-footprint limits on mean water, including the sun cone."""
    import itertools
    from screen import interval,hull
    box=interval(hull(150.,48.,.405))
    corners=np.array(list(itertools.product(*zip(*box))))
    hits=[]
    for a,h in itertools.product(*slope_range(*SUNS[0])):
        hits.append(corners-(corners[:,2]/h)[:,None]*np.array((a,1.,h)))
    xy=np.concatenate(hits)
    u,v=project(xy)
    return dict(lo=xy.min(0),hi=xy.max(0),x=[u.min(),u.max()],y=[v.min(),v.max()])


def shadow(src,air,save):
    r,a=plate(src,"shadow")
    ref=read(src/'model-9'/'day.json')
    for k in ('lights','camera','source','seed','device','samples','version','natural','exposure','fit',
              'fittings','craft','volumeBounces','clampIndirect','lightgroups'):
        assert r[k]==ref[k] and r[k]==air[k]
    x,y,X,Y=r['clip']
    base=exr(src/'model-9'/'day.exr')[y:Y,x:X]
    old=np.asarray(Image.open(src/'model-9'/'day.png').convert('RGB'))[y:Y,x:X].astype(float)
    yp,xp=np.mgrid[y:Y,x:X]
    reach=shadow_box(solar_summary())
    assert x<reach['x'][0] and X>reach['x'][1] and y<reach['y'][0] and Y>reach['y'][1]
    # One-pixel safety padding on the dawn-independent day shadow.
    mask=(xp>=255)&(xp<954)&(yp>=312)&(yp<321)
    wet=mask&(np.abs(a['position'][...,2])<.052)&(a['normal'][...,2]>.88)
    obj=(np.abs(a['position'][...,2])>.25)&(yp>=300)&(yp<337)&(xp>=560)&(xp<974)
    interior=(xp>=x+10)&(xp<X-10)&(yp>=y+10)&(yp<Y-10)
    zones={}
    for key,sel in [('water',mask),('interior',interior)]:
        result=band(old,a['display'],sel,(x,y))
        l,t,rr,bb=result['worstWindow']
        win=(xp>=l)&(xp<rr)&(yp>=t)&(yp<bb)
        zones[key]=dict(band=result,display=change(old,a['display'],win),raw=change(base,a['raw'],win))
    if save:
        with Image.open(src/'model-9'/'day.png') as im:
            im.crop((x,y,X,Y)).save(HERE/'shadow-open.webp',lossless=True)
    return dict(clip=r['clip'],prism=reach,files=r['files'],elapsedWithQueue_s=r['elapsedWithQueue_s'],
                display=change(old,a['display'],mask),raw=change(base,a['raw'],mask),
                sea=change(old,a['display'],wet),seaRaw=change(base,a['raw'],wet),
                distantObjects=change(old,a['display'],obj),band=band(old,a['display'],mask,(x,y)),
                peaks=zones)


def skyline(src,after,save):
    """Matched sky and gate crop around the strongest predicted outer-air shadow."""
    from aircheck import tau
    from paths import pixel_ray
    r,a=plate(src,'air')
    for k in ('lights','camera','source','seed','device','samples','version','natural','exposure','fit',
              'fittings','craft','volumeBounces','clampIndirect','lightgroups','prop'):
        assert r[k]==after[k]
    for name,h in r['addedFiles'].items():
        assert digest(HERE/name)==h
    x,y,X,Y=r['clip']
    raw=exr(src/'model-9'/'day.exr')[y:Y,x:X]
    with Image.open(src/'model-9'/'day.png') as im:
        photo=im.crop((x,y,X,Y))
        old=np.asarray(photo.convert('RGB')).astype(float)
        if save:
            photo.save(HERE/'air-open.webp',lossless=True)
    rows,cols=np.mgrid[y:Y,x:X]
    weight=tau(EYE,pixel_ray(cols+.5,rows+.5),step=.25)
    p=a['position']
    # Background may have an empty Position or a distant shell.
    sky=(p[...,1]>104.5)|(np.linalg.norm(p,axis=-1)<.01)
    central=(rows>=y+10)&(rows<Y-10)&(cols>=x+10)&(cols<X-10)
    regions=dict(interior=central,nearStructures=central&~sky,distant=central&sky,
                 high=central&sky&(weight>.02),low=central&sky&(weight<.012))
    stats={}
    for name,m in regions.items():
        if m.any():
            stats[name]=dict(display=change(old,a['display'],m),raw=change(raw,a['raw'],m),
                             predictedColumn=weight[m].mean())
    return dict(clip=r['clip'],files=r['files'],elapsedWithQueue_s=r['elapsedWithQueue_s'],
                zones=stats,band=band(old,a['display'],central,(x,y)))


def publication(src,tags):
    images={}
    for tag in tags:
        target=HERE/(tag+'.webp')
        with Image.open(src/(tag+'.png')) as im:
            im.save(target,lossless=True)
        with Image.open(target) as im:
            assert np.array_equal(np.array(im.convert('RGB')),np.array(Image.open(src/(tag+'.png')).convert('RGB')))
        images[target.name]=digest(target)
    return images


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    parser.add_argument('--save',action='store_true')
    parser.add_argument('--main-only',action='store_true')
    args=parser.parse_args()
    src=args.root
    before,a=plate(src,'open')
    after,b=plate(src,'ship')
    for key in ('clip','size','mood','view','camera','device','seed','samples','version','natural','lights',
                'fit','fittings','craft','source','exposure','lightgroups','volumeBounces','clampIndirect'):
        assert before[key]==after[key],key
    for key in ('water','focusing'):
        assert before['parts'][key]==after['parts'][key]
    assert not any(before['lights'].values())
    assert before['runner']==after['runner']==digest(HERE/'harbour.py')
    for file,h in after['addedFiles'].items():
        assert digest(HERE/file)==h
    areas=regions(Surface(src),before,a)
    totals={k:{p:change(a[p],b[p],mask) for p in ('raw','display')} for k,mask in areas.items()}
    totals['flight'].update({p:change(a[p],b[p],areas['flight']) for p in ('gloss','trans','direct','indirect')})
    pair=dict(control=plate_stats(a,before['clip']),airship=plate_stats(b,after['clip']),regions=totals,
              fullBand=band(a['display'],b['display'],areas['full'],before['clip'][:2]),
              waterBand=band(a['display'],b['display'],areas['flight']|areas['clearWater'],before['clip'][:2]),
              positionDrift=float(np.abs(a['position']-b['position']).max()),
              normalDrift=float(np.abs(a['normal']-b['normal']).max()))
    for label in ('control','airship'):
        q=pair[label]
        print(label,q['displaySeparators'],q['displayNudge'],q['rawSeparators']['above05'],q['stripRGB'])
        print('gloss',q['gloss'],'trans',q['trans'])
    print('full',pair['fullBand'],'water',pair['waterBand'])
    print('drift',pair['positionDrift'],pair['normalDrift'])
    for k,row in totals.items():
        print(k,row['display']['n'],'dY',round(row['display']['relativeY'],5),
              'rgb',np.round(row['display']['b']-row['display']['a'],3))
    if args.main_only:
        return
    other=shadow(src,after,args.save)
    print('Shadow',other['sea'],other['band'])
    overhead=skyline(src,after,args.save)
    print('Air',overhead['zones'].keys(),overhead['band'])
    inspection=read(src/'inspection.json')
    assert after['prop']==inspection['prop']
    counts=read(src/'counts.json')
    assert counts['before']==counts['restored']
    assert counts['before']['dataFaces']==before['faces']
    assert counts['installed']['byObject']==after['withPropFaces']
    assert counts['runner']==digest(HERE/'counts.py')
    ledger=dict(assembly='joint/model-9/code',frame={k:before[k] for k in
                ('mood','view','clip','fullSize','seed','samples','camera','lights','exposure','version','device',
                 'natural','fit','fittings','craft','volumeBounces','clampIndirect','source')},
                focus={k:before['parts']['focusing'][k] for k in ('mode','spectrum','harmonics')},
                sub=before['parts']['focusing']['measure']['sub'],water=before['parts']['water'],
                boundary=before['probe'],files={r['tag']:r['files'] for r in (before,after)},
                secondsWithQueue={r['tag']:r['elapsedWithQueue_s'] for r in (before,after)},
                originalFaces=counts['before']['byObject'],originalObjects=before['objects'],prop=after['prop'],
                geometryAudit=counts,
                totalFaces=after['withPropFaces'],totalObjects=after['withPropObjects'],
                airshipInspection=inspection,disk=solar_summary(),day=pair,distance=other,
                search=read(src/'screen.json'),actualIntersections=read(src/'raycheck.json'),
                calibration=read(src/'support.json'),access=read(src/'access.json'),timing=timing(src),
                originals=read(src/'model-9'/'day.json')['files'],air=overhead,
                airCheck=read(src/'aircheck.json'),banks=read(src/'banks.json'))
    if args.save:
        ledger['images']=publication(src,['open','ship','shadow','inspection','air'])
        ledger['images']['shadow-open.webp']=digest(HERE/'shadow-open.webp')
        ledger['images']['air-open.webp']=digest(HERE/'air-open.webp')
        for name in ('directions.png','footprints.png','profile.png'):
            ledger['images'][name]=digest(HERE/name)
        ledger['tools']={f.name:digest(f) for f in sorted(HERE.glob('*.py')) if f.name!='test.py'}
        dump(HERE/'evidence.json',ledger)
        print('Wrote',HERE/'evidence.json')


if __name__=='__main__':
    main()
