"""What makes the left star uneven? Trace the physical guard in front of it.

No render, capture, overlay or file write. A clean default assembly supplies
the actual guard and feet. Ideal rays are traced through the front glass and
stopped at the ball. A second construction without the guard predicts where
the pressed foil would reflect the small source. Compare the photographs.
"""
import argparse
from pathlib import Path
import numpy as np
from . import measure, rays, returns, margin, speculum as optic


def guard():
    import bpy
    from scenes.trial import workshop
    from scenes.studies.star_glass import check
    from . import study
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with workshop.section('02 · Star glass'):
        root=study.build(workshop.materials())
    bpy.context.view_layer.update()
    assert root['interior']=='almanac'
    pieces=check.snapshot(bpy.data.collections['02 · Star glass'])
    return [pieces['stars.'+part].tree for part in ('eclipse','shadeFoot0','shadeFoot1')]


def assign(q,screen):
    cx,cy=rays.pixel('ice',q['angle'],q['rect'],q['factor'])
    a,b=int(cx),int(cy)
    w=10*q['factor']
    y,x=np.mgrid[b-w:b+w+1,a-w:a+w+1]
    origin,d,r=returns.beam(0,q,x,y)
    use=r<optic.BALL
    origin,d,r,x,y=(u[use] for u in (origin,d,r,x,y))
    p,v=returns.toward(origin,d,optic.BALL,1./optic.INDEX)
    end=np.linalg.norm(p-origin,axis=-1)
    shade=np.array([any(obj.ray_cast(o,f,float(h))[0] is not None for obj in screen)
                    for o,f,h in zip(origin+rays.A,d,end)])
    basis=np.stack([rays.X,rays.Y,rays.Z])
    _,foil,lit=optic.receive(0,p@basis.T,v@basis.T,margin)
    assert np.all(~lit|foil)
    if q['view']=='pair':
        assert lit.sum()==986 and (shade&lit).sum()==75
    return x,y,r,shade,foil,lit


def groups(im,q,assignment):
    x,y,r,shade,foil,lit=assignment
    signal=np.asarray(im)[y,x].astype(float)
    luma=signal@measure.LUMA
    values={}
    for name,mask in (
        ('behindLip',shade&lit),
        ('exposed',~shade&lit),
        ('foilAway',~shade&foil&~lit&(r>2.42)&(r<5.39)),
        ('leftHalf',x+.5<rays.pixel('ice',q['angle'],q['rect'],q['factor'])[0]),
        ('rightHalf',x+.5>=rays.pixel('ice',q['angle'],q['rect'],q['factor'])[0]),
    ):
        if mask.any():
            values[name]=(int(mask.sum()),round(float(luma[mask].mean()),2),
                          np.mean(signal[mask],axis=0).round(1).tolist())
    # Restrict the comparison to the reflecting annulus outside the mantle.
    # An upper/lower split tests whether the active part of the foil predicts
    # the widening seen on the side opposite the guard.
    cy=rays.pixel('ice',q['angle'],q['rect'],q['factor'])[1]
    for name,side in (('above',y+.5<cy),('below',y+.5>=cy)):
        mask=side&~shade&foil&(r>2.42)&(r<5.39)
        if mask.any():
            values[name]=dict(total=int(mask.sum()),predicted=int((mask&lit).sum()),
                              observed=int(np.sum(luma[mask]>188.)),
                              mean=round(float(luma[mask].mean()),2))
    return values


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--saved',action='store_true',help='Use local WebPs')
    source.add_argument('--raw',type=Path,nargs='+',help='Use native frames')
    args=parser.parse_args()
    if args.saved:
        from .archive import read_saved
        pairs=((measure.image_data(measure.HERE/q['file']),q)
               for q in read_saved()['frames'].values() if q['label']=='almanac')
    else:
        pairs=(measure.registered(q) for q in args.raw)
    screen=guard()
    bins={}
    for im,q in pairs:
        assert q['interior']=='almanac'
        key=q['view']
        if key not in bins:
            bins[key]=assign(q,screen)
        print(q['frame'],key,groups(im,q,bins[key]),flush=True)


if __name__=='__main__':
    main()
