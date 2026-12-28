"""Display-referred checks on native, unlabelled Cycles frames. No file writes."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
from math import sqrt,pi,sin
import numpy as np
from PIL import Image
from . import rays

HERE=Path(__file__).resolve().parent
SCRATCH=HERE.parents[4]/'.work/study-star_glass/orrery'
PLATES=HERE/'plates'
LUMA=np.array([.2126,.7152,.0722])
PHONE=(560,390,360,240)
FIXED=('device','active','edition','renderer','build','skySize','lens','seed','adaptive',
       'denoise','exposure','look','transform','transmission','diffuse','glossy','bounces','clamp')


def image_data(path):
    with Image.open(path) as src:
        assert src.mode=='RGB'
        return src.copy()


def registered(path):
    path=Path(path)
    record=json.loads(path.with_suffix('.json').read_text(encoding='utf-8'))
    data=image_data(path)
    assert data.size==(record['width'],record['height'])
    assert sha256(data.tobytes()).hexdigest()==record['rgbSHA256']
    assert record['registration']['maxErrorPx']<.1
    assert record['device']['backend']==record['active'][0][0]
    assert record['device']['device']==record['active'][0][1]
    eye,rotation=rays.camera(record['angle'])
    M=np.array(record['matrix'])
    np.testing.assert_allclose(M[:3,3],eye,rtol=0,atol=.001)
    np.testing.assert_allclose(M[:3,:3],rotation,rtol=0,atol=2e-6)
    return data,record


def compare(first,second):
    for k in (*FIXED,'frame','view','angle','rect','factor','samples','matrix','rig','registration'):
        assert first[k]==second[k],k
    for name in ('reading-lamp','atlas'):
        assert first['defaults'][name]==second['defaults'][name],name
    for key in ('contacts','lampSaucerClearanceMm','framing'):
        assert first['fixed'][key]==second['fixed'][key],key


def distance(shape,centre,ppm):
    y,x=np.ogrid[:shape[0],:shape[1]]
    return np.hypot((x+.5-centre[0])/ppm,(y+.5-centre[1])/ppm)


def spots(data,record,width=None):
    """The central 2.4 mm, the luminous shoulder and a 12–20 mm local surround."""
    angle,rect,factor=(record[k] for k in ('angle','rect','factor'))
    if width:
        factor*=width/data.width
        data=data.resize((width,round(width*data.height/data.width)),Image.Resampling.LANCZOS)
    rgb=np.asarray(data,dtype=float)
    y=rgb@LUMA
    result={}
    for name in ('ice','amber'):
        eye=rays.camera(angle)[0]
        mm=factor*(1664./1672)*1750/np.linalg.norm(rays.TARGETS[name]-eye)
        centre=rays.pixel(name,angle,rect,factor)
        d=distance(y.shape,centre,mm)
        live=y[d<=max(2.4,.85/mm)]
        scene=y[(d>=12)&(d<=20)]
        if not live.size or not scene.size:
            continue
        base=float(np.median(scene))
        contrast=float(np.median(live))-base
        row=dict(contrast=round(contrast,2),sky=round(base,2),core=round(float(np.median(live)),2))
        if not width:
            edge=(3.25,4.59) if name=='ice' else (2.5,3.8)
            lip=rgb[(d>edge[0])&(d<edge[1])]
            row.update(rim=np.median(lip,axis=0).round(2).tolist(),
                       diameterPx=round(2*sqrt(np.count_nonzero((d<=6)&(y>=164))/pi),2))
        result[name]=row
    return result


def centroid(data,record,name):
    """Compare measured highlights with the predicted centres of isolated ports."""
    angle,rect,factor=(record[k] for k in ('angle','rect','factor'))
    expected=rays.pixel(name,angle,rect,factor)
    point=name not in ('ice','amber')
    radius=(2.65 if point else 5.85)*factor
    x,y=expected
    a,b=int(x-radius)-1,int(y-radius)-1
    patch=data.crop((a,b,int(x+radius)+2,int(y+radius)+2))
    values=np.asarray(patch,dtype=float)@LUMA
    yy,xx=np.mgrid[:patch.height,:patch.width]
    xx=xx+.5+a
    yy=yy+.5+b
    mask=np.hypot(xx-x,yy-y)<=radius
    threshold=max(np.percentile(values[~mask],80)+23,78) if point else 163.
    w=np.maximum(0,values-threshold)*mask
    if w.sum()<10:
        return None
    centre=np.array([np.sum(w*xx),np.sum(w*yy)])/np.sum(w)
    return {'px':centre.round(3).tolist(),'model':expected.round(3).tolist(),
            'errorPx':round(float(np.linalg.norm(centre-expected)),3),
            'peak':round(float(values[mask].max()),2)}


def motion(left,right):
    a,b=registered(left)
    c,d=registered(right)
    assert b['angle']==-8 and d['angle']==8
    for key in (*FIXED,'rig','rect','factor','samples','defaults'):
        assert b[key]==d[key],key
    measurements={}
    names=['ice','amber']
    if b['interior']!='held':
        names+=['high','marker']
    if b['interior'] in ('spark','flute','eclipse','chart','almanac'):
        names+=['lifted','dipper']
    if b['interior'] in ('eclipse','chart','almanac'):
        names+=['crossing']
    for name in names:
        first=centroid(a,b,name)
        last=centroid(c,d,name)
        if not first or not last:
            continue
        shift=float(last['px'][0]-first['px'][0])
        predicted=float(last['model'][0]-first['model'][0])
        location=rays.predicted(name)
        measurements[name]=dict(observed=round(shift,3),predicted=round(predicted,3),
                                wallMm=round(location['airMm'],3),
                                front=rays.pixel(name,0,b['rect'],b['factor']).round(3).tolist(),
                                left=first,right=last)
    return measurements


def old_lines(data,record):
    """Pixels above 140 on centre portions of the original secondary lines.

    Sample within the straight joins, leaving 20 percent at each end for
    the old endpoint designs. A reflection or a new crossing can also count.
    """
    assert record['angle']==0
    values=np.asarray(data,dtype=float)@LUMA
    routes=[[(-64,23),(-52,46),(-32,33),(-21,62),(-1,46),(17,58)],
            [(-16,-19),(6,-9),(20,-20),(42,-11),(49,4),(62,-1),(56,-15),(42,-11)]]
    samples=[]
    for group in routes:
        pts=[rays.point(x,y,-sqrt(82**2-x*x-y*y)) for x,y in group]
        for a,b in zip(pts,pts[1:]):
            for k in np.linspace(.20,.80,40):
                crystal,trace=rays.sight(a*(1-k)+b*k)
                if trace['polarDeg']>=41:
                    continue
                x,y=rays.project(crystal,0,record['rect'],record['factor']).astype(int)
                if 0<=x<values.shape[1] and 0<=y<values.shape[0]:
                    samples.append(values[y,x])
    return dict(count=len(samples),bright=round(float(np.mean(np.asarray(samples)>140)*100),2))


def thread(data,record,width=None):
    """Brightness down the actual route, using the construction of each trial.

    Use the centre of a bead and the halfway position between adjacent beads.
    Fractional projected coordinates are sampled bilinearly. A pair of
    parallel probes 3 mm to either side estimates the local field.
    """
    assert record['angle']==0
    original=record['interior']=='held'
    factor=record['factor']
    if width:
        factor*=width/data.width
        data=data.resize((width,round(width*data.height/data.width)),Image.Resampling.LANCZOS)
    y=np.asarray(data,dtype=float)@LUMA
    def at(v):
        screen,_=rays.sight(v)
        x0,y0=rays.project(screen,0,record['rect'],factor)-.5
        a,b=int(x0),int(y0)
        assert 0<=a<y.shape[1]-1 and 0<=b<y.shape[0]-1
        u,w=x0-a,y0-b
        return float((1-u)*((1-w)*y[b,a]+w*y[b+1,a])+u*((1-w)*y[b,a+1]+w*y[b+1,a+1]))
    def position(i):
        if original:
            t=.103+.794*i/26
            return rays.A*(1-t)+rays.B*t+[0.,7*sin(pi*t),12*sin(pi*t)**2-3*sin(2*pi*t)]
        return rays.route(.015+.97*i/26)
    marker=[at(position(i)) for i in range(1,26)]
    between=[at(position(i+.5)) for i in range(1,25)]
    flank=[at(position(i)+rays.Y*j) for i in range(1,26) for j in (-3.,3.)]
    result={}
    for name,row in (('marker',marker),('halfway',between),('field',flank)):
        result[name]=np.percentile(row,(10,50,90)).round(2).tolist()
    result['difference']=round(float(np.median(marker)-np.median(between)),2)
    return result


def analyse(data,record):
    values={'native':spots(data,record)}
    if record['view'] in ('room','desk','test'):
        for width in PHONE:
            values[str(width)]=spots(data,record,width)
    if record['view'] in ('desk','pair'):
        values['oldLines']=old_lines(data,record)
    if record['view'] in ('desk','pair','room'):
        values['thread']=thread(data,record)
    if record['view'] in ('desk','room'):
        values['thread390']=thread(data,record,390)
    return values


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths',nargs='+',type=Path)
    parser.add_argument('--angles',action='store_true')
    args=parser.parse_args()
    if args.angles:
        assert len(args.paths)==2
        print(json.dumps(motion(*args.paths),indent=2))
    else:
        first=None
        for path in args.paths:
            data,record=registered(path)
            if first:
                compare(first,record)
            first=record
            print(path.name,json.dumps(analyse(data,record)))


if __name__=='__main__':
    main()
