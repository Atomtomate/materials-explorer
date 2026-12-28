"""Read the last blue point against the warm panel at natural contrast.

This ideal ray construction predicts the panel footprint on the two smooth
surfaces. It does not estimate light power, roughness or occlusion on the
path back to the room. Sample the finished images separately to check the
colour at the centre, on each side and at the adjacent panel.
"""
import argparse
from pathlib import Path
import numpy as np
from . import almanac, measure, rays, reflection, returns


FRAME={'angle':0,'factor':6,'rect':(288,147,226,205)}
X,Y,L,R=almanac.POSITIONS[12]
TIP=rays.lifted(X,Y,L)
CENTRE,TRACE=rays.sight(TIP)
XY=rays.project(CENTRE,0,FRAME['rect'],6)


def radius(x,y):
    p,d,_=returns.beam(0,FRAME,x+XY[0]-.5,y+XY[1]-.5)
    return np.linalg.norm(np.cross(d,p+rays.A-TIP),axis=-1)


def panels():
    states=[]
    for time in ('06:15','00:00'):
        states.append(next(g for g in reflection.get_panels(time) if g['name']=='Rim'))
    for field in ('at','target','size'):
        assert states[0][field]==states[1][field]
    return states[0]


def footprint():
    assert TRACE['polarDeg']<40
    y,x=np.mgrid[-16.:16.001:.125,-16.:27.001:.125]
    radial=radius(x,y)
    outer=radial<R
    # For the concentric glass sphere, Snell's law implies b_glass=b_air/n.
    # Check this against an explicit third refraction on every hitting ray.
    p,d,_=returns.beam(0,FRAME,x[outer]+XY[0]-.5,y[outer]+XY[1]-.5)
    b,d=returns.toward(p+rays.A-TIP,d,R,1./1.485)
    direct=np.linalg.norm(np.cross(d,b),axis=-1)
    np.testing.assert_allclose(direct,radial[outer]/1.485,atol=2e-8,rtol=0.)
    emitter=radial<.288*R*1.485
    assert outer[:,0].sum()+outer[:,-1].sum()+outer[0].sum()+outer[-1].sum()==0
    assert outer[128,128] and emitter[128,128]
    panel=panels()
    print('Tip, centre on 6×',XY.round(3),'polar angle',round(float(TRACE['polarDeg']),3))
    print('Glass extent',x[outer].min(),x[outer].max(),y[outer].min(),y[outer].max(),
          'refracted emitter',x[emitter].min(),x[emitter].max())
    seen=[]
    for n,(p,d) in enumerate(reflection.reflect_curve(x+XY[0]-.5,y+XY[1]-.5)):
        hit=reflection.panel(p,d,panel)
        col=(y==0)&hit
        assert col.any()
        stats=(float(x[col].min()),float(np.mean(hit[outer])*100),
               float(np.mean(hit[emitter])*100))
        print(('Outside','Inside first return')[n],panel['name'],
              'edge at y0',stats[0],'glass overlap %',round(stats[1],3),
              'emitter overlap %',round(stats[2],3))
        seen.append(stats)
    assert seen[0][1]==0 and 24<seen[1][1]<27
    return seen


def sample(im,q,width=None):
    assert q['interior']=='almanac' and q['angle']==0
    factor=q['factor']
    if width:
        factor*=width/im.width
        im=im.resize((width,round(width*im.height/im.width)),measure.Image.Resampling.LANCZOS)
    px=rays.project(CENTRE,0,q['rect'],factor)-.5
    def colour(distance):
        x,y=px+np.array((distance*factor/6.,0))
        i,j=int(x),int(y)
        assert i>0 and i+1<im.width and j>0 and j+1<im.height
        c=np.array([im.getpixel((u,v)) for u in (i,i+1) for v in (j,j+1)])
        value=np.outer([1.-x+i,x-i],[1.-y+j,y-j]).ravel()@c
        return [*(round(float(z),1) for z in value),round(float(value@measure.LUMA),1)]
    return dict(width=im.width,centre=(px+.5).round(2).tolist(),samples={
        x:colour(x) for x in (-30,-7,0,4,7,18,30)})


def report(im,q):
    for w in ([None,390] if q['view'] in ('desk','room') else [None]):
        print(q['frame'],q['view'],sample(im,q,w))


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    source=args.add_mutually_exclusive_group()
    source.add_argument('--saved',action='store_true',help='Use local WebPs')
    source.add_argument('--raw',nargs='+',type=Path,help='Use scratch PNGs and their receipts')
    conf=args.parse_args()
    footprint()
    if conf.saved:
        from .archive import read_saved
        for q in read_saved()['frames'].values():
            if q['label']=='almanac' and q['view'] in ('desk','pair','room'):
                report(measure.image_data(measure.HERE/q['file']),q)
    elif conf.raw:
        for path in conf.raw:
            report(*measure.registered(path))
