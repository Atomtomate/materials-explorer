"""Measure the last cool light without adding a mask or altering a photograph."""
from pathlib import Path
import argparse
import numpy as np
from PIL import Image
from .. import rays, almanac, measure, reflection, rim

BASE=rays.lifted(rim.X,rim.Y,0.)
PREV=rays.lifted(*almanac.POSITIONS[11][:3])
TURNS=(0,-5,-9,-11,-13,-15,-17,-19,-22,-25)


def position(angle):
    _,rotation=rays.camera(angle)
    return BASE+rotation@(rim.TIP-BASE)


def main_distance():
    panel=rim.panels()
    for theta in TURNS:
        p=position(theta)
        project=lambda p,a:rays.project(rays.sight(p,a)[0],a)
        a,b=project(p,0)
        x0,y0=rays.project(rays.sight(p)[0],0,rim.FRAME['rect'],6)
        onto=np.array([np.linalg.norm(project(p,t)-project(PREV,t)) for t in (-8,0,8)])
        y,x=np.mgrid[-16.:16.001:.125,-16.:65.001:.125]
        pos,ray=reflection.reflect_curve(x+x0-.5,y+y0-.5)[1]
        hit=reflection.panel(pos,ray,panel)
        near=np.hypot(x[hit],y[hit]).min()/6.
        start,d,_=rim.returns.beam(0,rim.FRAME,x+x0-.5,y+y0-.5)
        radius=np.linalg.norm(np.cross(d,start+rays.A-p),axis=-1)
        glass=radius<rim.R
        assert glass.any() and hit.any()
        overlap=np.mean(hit[glass])*100.
        gap=near-np.hypot(x[glass],y[glass]).max()/6.
        print(theta,'centre',round(a,2),round(b,2),'span',onto.round(2),'distance',
              round(near,2),'edge lower bound',round(gap,2),'overlap',round(overlap,2))
        if theta==-15:
            assert gap>4. and onto.min()>10.9 and not hit[glass].any()


def sample(frame,q,angle,target=None):
    """Dip in luma before reaching the panel. Zero means no darker pixel between."""
    assert q['angle']==0
    im=frame
    if target:
        im=im.resize((target,round(im.height*target/im.width)),Image.Resampling.LANCZOS)
    px,py=rays.project(rays.sight(position(angle))[0])
    x0,y0=rays.project(rim.CENTRE)
    scale=q['factor']*im.width/frame.width
    x=(px-q['rect'][0])*scale-.5
    y=(py-q['rect'][1])*q['factor']*im.height/frame.height-.5
    stop=(x0+5.-q['rect'][0])*scale-.5
    def colour(at):
        j=int(y)
        i=int(at)
        c=np.array([im.getpixel((u,v)) for u in (i,i+1) for v in (j,j+1)])
        return np.outer([1.-at+i,at-i],[1.-y+j,y-j]).ravel()@c
    center=colour(x)
    a=center@measure.LUMA
    b=colour(stop)@measure.LUMA
    # The minimum of the piecewise-linear sampling function between peaks
    # occurs at an integer pixel centre or the ends of the interval.
    inner=np.arange(np.ceil(x),stop)
    trough=np.min([colour(u)@measure.LUMA for u in inner],initial=min(a,b))
    return dict(width=im.width,centre=[round(float(t),2) for t in [x+.5,y+.5]],
                light=round(float(a),2),panel=round(float(b),2),
                trough=round(float(trough),2),separation=round(float(min(a,b)-trough),2))


def chart():
    """What does clearing the panel cost in the projected drawing?"""
    t=almanac.POSITIONS
    def where(k):
        return rays.project(rays.sight(rays.lifted(*t[k][:3]))[0])
    old=[]
    for group in almanac.BORES:
        pair=np.array([where(k) for k in group])
        chords=np.diff(pair,axis=0)
        spans=np.linalg.norm(chords,axis=-1)
        old.extend(spans)
        angles=np.rad2deg(np.arctan2(-chords[:,1],chords[:,0]))
        print('Port IDs',group,'spans',spans.round(2),'inclination',angles.round(1))
    u,v=where(11),where(12)
    w=rays.project(rays.sight(position(-15))[0])
    print('Tip travel in mm',round(float(np.linalg.norm(position(-15)-position(0))),4))
    print('End projected displacement',(w-v).round(3),'new span',round(float(np.linalg.norm(w-u)),3),
          'new angle',round(float(np.rad2deg(np.arctan2(u[1]-w[1],w[0]-u[0]))),2))
    print('Minimum other span',round(float(min(old[:-1])),2))


def neighbour(frame,q,angle,target=None):
    """Does the smaller separation still resolve both ends of the last link?"""
    im=frame
    if target:
        im=im.resize((target,round(im.height*target/im.width)),Image.Resampling.LANCZOS)
    project=lambda v:rays.project(rays.sight(v)[0],q['angle'],q['rect'],q['factor'])
    a,b=[project(v)*np.array(im.size)/np.array(frame.size) for v in (PREV,position(angle))]
    chord=np.linspace(a,b,49)-.5
    i,j=np.floor(chord).astype(int).T
    u,v=(chord-np.stack([i,j],axis=-1)).T
    channel=np.asarray(im)
    line=sum((channel[j+dy,i+dx]@measure.LUMA)*x*y
             for (dy,y) in ((0,1-v),(1,v)) for (dx,x) in ((0,1-u),(1,u)))
    mid=np.median(line[16:33])
    return np.round([np.linalg.norm(b-a),line[0],mid,line[-1],min(line[0],line[-1])-mid],2).tolist()


def beads(control,trial,q):
    """Check both complete 5.95 mm glass apertures at 6x, including the hood and fingers."""
    from .. import returns
    assert q['view']=='pair' and q['factor']==6 and q['rect']==[288,147,226,205]
    for j,key in enumerate(('ice','amber')):
        x0,y0=rays.pixel(key,0,q['rect'],6)
        y,x=np.mgrid[int(y0)-78:int(y0)+79,int(x0)-78:int(x0)+79]
        inside=returns.beam(j,q,x,y)[2]<5.95
        assert not (inside[[0,-1]].any() or inside[:,[0,-1]].any())
        assert inside.sum()==(9088,9130)[j]
        where=y[inside],x[inside]
        a,b=[np.asarray(frame)[where].astype(float) for frame in (control,trial)]
        e=abs((a-b)@measure.LUMA)
        switched=np.logical_xor(a@measure.LUMA>188,b@measure.LUMA>188)
        print(q['frame'],key,'pixels / changed RGB / crossed 188',
              len(e),int((a!=b).any(axis=1).sum()),int(switched.sum()),
              'absolute luma difference mean, p95 and max',
              np.round([e.mean(),np.percentile(e,95),e.max()],5))


def residual(control,trial,q):
    """Report display differences inside and outside one fixed gate on native images."""
    assert control.size==trial.size and q['angle']==0
    np.testing.assert_equal([q['width'],q['height']],list(control.size))
    yy,xx=np.ogrid[:trial.height,:trial.width]
    x=(xx+.5)/q['factor']+q['rect'][0]
    y=(yy+.5)/q['factor']+q['rect'][1]
    zone=(x>=473)&(x<499)&(y>=245)&(y<270)
    assert zone.sum()==650*q['factor']**2
    delta=np.abs((np.asarray(trial,dtype=float)-np.asarray(control,dtype=float))@measure.LUMA)
    for k,z in (('end',zone),('elsewhere',~zone)):
        print(k,'pixels',int(z.sum()),'mean',round(float(np.mean(delta[z])),4),
              '95/99/99.9/100',np.percentile(delta[z],[95,99,99.9,100]).round(3),
              'over 10',int((delta[z]>10).sum()))
    for im in (control,trial):
        result=measure.spots(im,q)
        print('Pair',[(a,v['contrast'],v['diameterPx']) for a,v in result.items()])


def compare(raw):
    im,q=measure.registered(raw)
    assert q['defaults']['star-glass']['terminalDeg']==-15
    a,b=measure.registered(raw.with_name(raw.name.replace('terminal-','almanac-')))
    measure.compare(q,b)
    residual(a,im,q)
    if q['view']=='pair':
        beads(a,im,q)
    for size in ([None,390,360,240] if q['view']!='pair' else [None]):
        for frame,angle in ((a,0),(im,-15)):
            read=sample(frame,q,angle,size)
            print(q['frame'],q['view'],angle,read)
            print('Adjacent spacing, preceding, central third, end and contrast',neighbour(frame,q,angle,size))


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('paths',nargs='*',type=Path)
    cfg=args.parse_args()
    chart()
    main_distance()
    for path in cfg.paths:
        compare(path)
