"""Do the brightest parts of the photographed bead follow the machined mirror?

No annotations or image outputs. Each test ray starts at the real camera and
passes through the 107 and 102 mm spherical surfaces and the ball. Inside the
bead a single reflection is tested against its luminous core. On a different
trial, the same sampling windows give a negative control.
"""
import argparse
from pathlib import Path
import numpy as np
from . import measure, rays, folds, margin
from . import speculum as optic


def toward(origin,direction,radius,index_ratio):
    a=-(origin*direction).sum(-1)
    dt=a-np.sqrt(radius**2-(origin*origin).sum(-1)+a*a)
    p=origin+dt[...,None]*direction
    n=p/radius
    tangent=index_ratio*(direction-n*(direction*n).sum(-1)[...,None])
    return p,tangent-n*np.sqrt(1.-(tangent*tangent).sum(-1))[...,None]


def beam(i,rec,x,y):
    angle,factor,rect=(rec[k] for k in ('angle','factor','rect'))
    point=(rays.A,rays.B)[i]
    eye,rotation=rays.camera(angle)
    px=((x+.5)/factor+rect[0])*1672./1664.-836
    py=300.-((y+.5)/factor+rect[1])*1672./1664.
    d=optic.unit(np.stack([px,py,np.full_like(px,-1750)],axis=-1))@rotation.T
    p,d=toward(eye-rays.O,d,107.,1./rays.INDEX)
    p,d=toward(p,d,102.,rays.INDEX)
    origin=p+rays.O-point
    b=optic.norm(np.cross(d,origin))
    return origin,d,b


def trace(i,rec,x,y):
    origin,d,b=beam(i,rec,x,y)
    use=(b>2.42)&(b<5.39)
    rot=np.stack([rays.X,rays.Y,rays.Z])
    q,d=toward(origin[use],d[use],optic.BALL,1./optic.INDEX)
    profile={'eclipse':folds,'chart':folds,'almanac':margin}.get(rec.get('interior'))
    direct,live,returned=optic.receive(i,q@rot.T,d@rot.T,profile)
    return use,b,direct,live,returned


def ray_set(i,rec):
    angle,factor,rect=(rec[k] for k in ('angle','factor','rect'))
    cx,cy=rays.pixel(('ice','amber')[i],angle,rect,factor)
    width=factor*11
    y,x=np.mgrid[int(cy)-width:int(cy)+width+1,int(cx)-width:int(cx)+width+1]
    use,b,direct,live,returned=trace(i,rec,x,y)
    assert not direct.any() and live.any() and returned.any()
    return x[use],y[use],b[use],live,returned


def compare(image,rec):
    assert rec['factor']>=2
    result={}
    for i,name in enumerate(('ice','amber')):
        x,y,b,live,bright=ray_set(i,rec)
        luminance=np.asarray(image)[y,x]@measure.LUMA
        groups=[]
        for u,v in zip((2.42,3.41,4.40),(3.41,4.40,5.39)):
            a=live & (b>=u) & (b<v)
            hit=luminance[a&bright]
            miss=luminance[a&~bright]
            assert min(len(hit),len(miss))>0
            groups.append(dict(samples=[len(hit),len(miss)],hit=round(float(hit.mean()),2),
                               miss=round(float(miss.mean()),2)))
        diff=np.mean([q['hit']-q['miss'] for q in groups])
        result[name]=dict(effect=round(float(diff),2),bands=groups)
    return result


def white(image,rec):
    """How much of a 2.4 mm central patch has lost almost all colour?

    Use the ray's perpendicular distance to the bead centre in air inside
    the shell, before entering the bead. All three display channels have
    to reach the given level. This does not measure sensor saturation.
    """
    assert rec['view']=='pair' and rec['angle']==0
    data=np.asarray(image)
    result={}
    for i,name in enumerate(('ice','amber')):
        cx,cy=rays.pixel(name,0,rec['rect'],rec['factor'])
        y,x=np.mgrid[int(cy)-65:int(cy)+66,int(cx)-65:int(cx)+66]
        _,_,radius=beam(i,rec,x,y)
        value=np.min(data[y,x],axis=-1)
        core=value[radius<2.4]
        assert core.size>850
        percentages=[round(float(100*np.mean(core>=level)),2) for level in (245,248,255)]
        result[name]=dict(samples=len(core),at245=percentages[0],at248=percentages[1],
                          at255=percentages[2])
    return result


def parallax(i,rec):
    """Where would a front-on highlight move if it was painted on a flat insert?

    Compare an unchanging frontal pattern, translated by the entire shift
    of the bead centre, with a new ray trace from the actual position.
    Only pixels that reach both mirrors and change status are counted.
    """
    assert rec['angle'] in (-8,8)
    name=('ice','amber')[i]
    a=rays.pixel(name,rec['angle'],rec['rect'],rec['factor'])
    b=rays.pixel(name,0,rec['rect'],rec['factor'])
    dx,dy=b-a
    x,y,r,actual,hit=ray_set(i,rec)
    use,_,_,front,reference=trace(i,{**rec,'angle':0},x+dx,y+dy)
    both=actual[use]&front
    fresh=both&hit[use]&~reference
    gone=both&~hit[use]&reference
    assert min(len(x[use][fresh]),len(x[use][gone]))>12
    return x[use],y[use],fresh,gone


def shift(image,rec):
    data=np.asarray(image)
    result={}
    for i,name in enumerate(('ice','amber')):
        x,y,fresh,gone=parallax(i,rec)
        luminance=data[y,x]@measure.LUMA
        a,b=luminance[fresh],luminance[gone]
        result[name]=dict(samples=[len(a),len(b)],returned=round(float(a.mean()),2),
                          lost=round(float(b.mean()),2),difference=round(float(a.mean()-b.mean()),2))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths',nargs='+',type=Path)
    args=parser.parse_args()
    first=None
    for path in args.paths:
        im,info=measure.registered(path)
        if first:
            measure.compare(first,info)
        first=info
        print(path.name,compare(im,info))
        if info['view']=='pair':
            print('Near white in a 2.4 mm radius',white(im,info))
        if info['angle']:
            print('Moving against a translated front pattern',shift(im,info))
