"""Sample the unlit vanes beside the raised chart points, compared to clear sky.

No scene dependencies. Supply two front PNG captures with their JSON records
or a view name from this folder's archive. The probes are fixed by the model.
Take each little vane from 42 to 82 percent of its actual length, avoiding the
ferrule and the visually unresolved end, and compare the two shoulders 1.65 mm
either side. Also check the empty middle third of each of the twelve joins.
Display contrast here is a clue for reading the figures, not a visibility model.
"""
from pathlib import Path
import argparse
import numpy as np
from PIL import Image
from . import archive, rays, points, measure, folds

EDGES=tuple((a,a+1) for a in range(12) if a!=5)+((12,9),)


def positions():
    stations={2:(rays.port(-32,33),rays.Z,0.)}
    for j,(x,y,_,h,_) in enumerate(points.STATIONS):
        end=rays.lifted(x,y,h)
        direction=rays.unit(end-rays.lifted(x,y,0.))
        stations[j+(j>=2)]=(end,direction,folds.RADII[j])
    return stations


def project(p,record):
    q,path=rays.sight(p)
    assert path['polarDeg']<42.
    return rays.project(q,0,record['rect'],record['factor'])


def line(i,j,record):
    # Reconstruct the centre of the physical vanes from their station plans.
    start,n,r=positions()[i]
    chord=positions()[j][0]-start
    d=chord-n*(n@chord)
    length=np.linalg.norm(d)*(.34 if j==2 else .254)
    u=rays.unit(d)
    v=np.cross(n,u)
    slope=.14*n@rays.unit(chord)
    probes=[]
    for t in np.linspace(.42,.82,13):
        run=(length-.611*r)*t
        c=start+u*(.611*r+run)+v*(.013*run*np.sin(np.pi*t))
        c+=n*(-1.079*r+run*slope-.12*t*t+.168*(1.-.77*t))
        probes.append([project(c+k*v,record) for k in (0,-1.65,1.65)])
    return np.array(probes)


def samples(y,xy):
    p=xy-.5
    i,j=np.floor(p).astype(int).T
    assert min(i)>=0 and min(j)>=0 and max(i)+1<y.shape[1] and max(j)+1<y.shape[0]
    u,v=p.T-[i,j]
    return (1-v)*((1-u)*y[j,i]+u*y[j,i+1])+v*((1-u)*y[j+1,i]+u*y[j+1,i+1])


def read(im,record,width=None):
    assert record['angle']==0
    size=(width,round(width*im.height/im.width)) if width else im.size
    ratio=np.array(size)/np.array(im.size)
    y=np.asarray(im.resize(size,Image.Resampling.LANCZOS),dtype=float)@measure.LUMA
    values=[]
    mid=[]
    stations=positions()
    for a,b in EDGES:
        for i,j in [(a,b),(b,a)]:
            if i==2:
                continue
            probes=line(i,j,record)*ratio
            centre,left,right=[samples(y,probes[:,k]) for k in range(3)]
            values.append([i,j,np.median(centre),np.median(centre-.5*(left+right))])
        first,last=[project(stations[j][0],record)*ratio for j in [a,b]]
        mid.extend(samples(y,np.linspace(first,last,49)[16:33]))
    assert len(values)==22 and len(mid)==204
    return np.asarray(values),np.asarray(mid)


def compare(control,trial,width,detail=False):
    base,a=control
    image,b=trial
    for name in ('view','frame','rect','factor','samples','rig','angle','matrix'):
        assert a[name]==b[name],name
    first,m=read(base,a,width)
    second,n=read(image,b,width)
    np.testing.assert_array_equal(first[:,:2],second[:,:2])
    print(a['view'],width or 'native','empty middle >140 of 204 samples',sum(m>140),sum(n>140))
    for label,group in [('crown',first[:,0]<6),('dipper',first[:,0]>=6)]:
        before,after=first[group,3],second[group,3]
        difference=after-before
        print(label,'vanes',len(before),'median luma along projected vane minus flanks',
              np.round([np.median(before),np.median(after)],2),
              'change p10/50/90',np.round(np.percentile(difference,[10,50,90]),2),
              'stronger absolute contrast',int(sum(abs(after)>abs(before))))
    if detail:
        for f,s in zip(first,second):
            print('%02d to %02d  axis contrast %7.2f to %7.2f' % (*f[:2],f[3],s[3]))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--saved',choices=('desk','pair','room'))
    source.add_argument('--raw',nargs=2,type=Path,metavar=('BARE','POINTERS'))
    parser.add_argument('--detail',action='store_true')
    args=parser.parse_args()
    if args.saved:
        records=archive.read_saved()['frames']
        entries=[records[k+'-0615-off-'+args.saved] for k in ('eclipse','chart')]
        base,after=[(measure.image_data(archive.HERE/q['file']),q) for q in entries]
    else:
        base,after=[measure.registered(p) for p in args.raw]
        measure.compare(base[1],after[1])
    assert [base[1]['interior'],after[1]['interior']]==['eclipse','chart']
    compare(base,after,None,args.detail)
    if base[1]['view'] in ('desk','room'):
        compare(base,after,390)


if __name__=='__main__':
    main()
