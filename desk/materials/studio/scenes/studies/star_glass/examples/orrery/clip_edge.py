"""What does an actual metal edge look like in the same 18x photograph?

The retaining fingers are seen through the outer wall, without a second
glass surface or a reflection in the little mirror. Compare their silhouettes
with the reflected panel edge. Do not equate this local comparison with a
point spread function. Nothing here changes the assembly or its photographs.
"""
from argparse import ArgumentParser

import numpy as np

from . import archive, diagnostics, measure

# Rows on two pointed ends beyond the ring, corresponding to the 21 strips
# used in spread.py. Find each side from the real geometry, never brightness.
LINES=(
  (230,(
       [522,522,522,521,521,521,521,520,520,520,520,520,519,519,519,519,518,518,518,518,518],
       [535,536,536,536,536,536,537,537,537,537,538,538,538,538,538,539,539,539,539,539,540])),
  (677,(
       [518,518,518,519,519,519,519,519,520,520,520,520,520,521,521,521,521,522,522,522,522],
       [540,539,539,539,539,539,538,538,538,538,537,537,537,537,537,536,536,536,536,536,535])),
)


def verify():
    from . import facets, rays, well
    import bpy
    well.guard()
    graph=bpy.context.evaluated_depsgraph_get()
    parts={o.get('pieceId'):o for o in bpy.context.scene.objects}
    shell,clip=[facets.Surface(parts[k],graph) for k in ('globe.shell','stars.ray0.0')]
    for start,(first,last) in LINES:
        y,x=np.meshgrid(np.arange(start,start+21),np.arange(490,570),indexing='ij')
        a,d=facets.eye(x.ravel(),y.ravel())
        a,d=shell.refract(a,d,1./rays.INDEX)
        a,d=shell.refract(a,d,rays.INDEX)
        _,_,_,live=clip.cast(a,d)
        live=live.reshape(y.shape)
        # One uninterrupted interval across each narrow tip.
        assert np.array_equal((x>=np.array(first)[:,None])&(x<=np.array(last)[:,None]),live)
        print('Rows',start,'through',start+20,'verified',live.size,'geometry samples')


def crossing(t,s,level):
    # Median profile. Prefer the increasing crossing nearest the predicted
    # edge in case of a second peak from the chamfer.
    i=np.flatnonzero((s[:-1]<=level)&(level<s[1:]))
    if not i.size:
        raise ValueError('Contrast too low for a crossing')
    x=t[i]+(level-s[i])/(s[i+1]-s[i])
    return float(x[np.argmin(abs(x))])


def edges(im,info):
    assert info['rect']==[322,233,60,52] and info['factor']==18 and info['angle']==0
    assert im.size==(1080,936)
    # First bright-side pixel is centred at +0.5. At the narrowest part
    # these 7 pixels of metal cover exactly one half of the section.
    pixels=np.asarray(im,dtype=float)
    results=[]
    offset=np.arange(-7,7)
    for start,(first,last) in LINES:
        assert min(np.array(last)-first+1)>=14
        for direction,loc in ((1,first),(-1,last)):
            x=np.array(loc)[:,None]+direction*offset
            y=np.arange(start,start+21)[:,None]
            s=np.median(pixels[y,x]@measure.LUMA,axis=0)
            a,b=np.median(s[:3]),np.median(s[-3:])
            if b-a<15:
                raise ValueError('Check that the silhouette is bright on dark')
            positions=[crossing(offset+.5,s,a+t*(b-a)) for t in (.2,.5,.8)]
            width=positions[-1]-positions[0]
            slope=np.polyfit(np.arange(21.),loc,1)[0]
            results.append((start,'left' if direction>0 else 'right',a,b,*positions,width,slope))
    return results


def report(key,raw):
    if raw:
        im,q=measure.registered(archive.path_for(key,'0615-off','fan'))
    else:
        q=diagnostics.read()[key+'-0615-off-fan']
        im=measure.image_data(archive.HERE/q['file'])
    results=edges(im,q)
    print(key,'rows side dark satin x20 x50 x80 width slope')
    for start,side,*rest in results:
        print(start,side,*np.round(rest,2).tolist())
    print('Median horizontal width',round(float(np.median([r[-2] for r in results])),2),'px')


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('--verify',action='store_true',help='Use a clean Blender assembly to verify the clip outlines')
    args.add_argument('--raw',action='store_true',help='Read native scratch photographs instead of the saved plates')
    args.add_argument('cases',nargs='*')
    cfg=args.parse_args()
    if cfg.verify:
        verify()
    for trial in cfg.cases or ['almanac']:
        if trial not in ('almanac','held','no-vault'):
            args.error('Choose almanac, held or no-vault')
        report(trial,cfg.raw)
