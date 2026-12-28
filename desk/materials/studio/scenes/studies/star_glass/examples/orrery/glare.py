"""At the registered 2× and 6× angles, how much contrast survives across 70°?

The small mask is only a measuring tool. It is never composited into an image.
Run --trace in the prepared Blender environment to write the scratch coordinates.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from . import rays, measure

PROBES=measure.SCRATCH/'engraved.json'


def trace():
    import bpy
    from scenes.trial import workshop
    from scenes.studies.star_glass import check
    from . import study
    from .check import externals
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with workshop.section('02 · Star glass'):
        study.held.build(workshop.materials())
    bpy.context.view_layer.update()
    pieces=check.snapshot(bpy.data.collections['02 · Star glass'])
    print('EXTERIOR',externals(pieces),flush=True)
    result={}
    for number in (40,60,70,80):
        glyph=pieces[f'equator.number{number}']
        xyz=glyph.xyz
        faces=glyph.faces
        tri=xyz[faces]
        a,b,c=tri.transpose(1,0,2)
        normals=np.cross(b-a,c-a)
        visible=(normals*(rays.EYE-a)).sum(axis=1)>0
        # The moulded ivory facets face towards the eye on this side of the
        # instrument. The small displacement inside the clear coating is omitted.
        xy=np.array([rays.project(p) for p in xyz])
        result[str(number)]=xy[faces[visible]].round(5).tolist()
        print(number,len(result[str(number)]),xy.min(0).round(2),xy.max(0).round(2))
    PROBES.parent.mkdir(exist_ok=True,parents=True)
    PROBES.write_text(json.dumps(result,separators=(',',':')),encoding='utf-8')


def coverage(triangles,rect,factor):
    xy=(np.asarray(triangles)-rect[:2])*factor
    a,b=np.floor(xy.min(axis=(0,1))).astype(int)-4
    c,d=np.ceil(xy.max(axis=(0,1))).astype(int)+4
    samples=5
    x=np.arange(a*samples,c*samples)/samples+.5/samples
    y=np.arange(b*samples,d*samples)/samples+.5/samples
    mask=np.zeros((len(y),len(x)),dtype=bool)
    for tri in xy:
        left,right=np.searchsorted(x,[min(tri[:,0]),max(tri[:,0])])
        top,bottom=np.searchsorted(y,[min(tri[:,1]),max(tri[:,1])])
        if left==right or top==bottom:
            continue
        tx,ty=x[None,left:right],y[top:bottom,None]
        tests=[(q[0]-p[0])*(ty-p[1])-(q[1]-p[1])*(tx-p[0]) for p,q in zip(tri,np.roll(tri,-1,axis=0))]
        mask[top:bottom,left:right]|=np.all(np.array(tests)>=0,axis=0)|np.all(np.array(tests)<=0,axis=0)
    return mask.reshape(d-b,samples,c-a,samples).mean(axis=(1,3)),(a,b,c,d)


def check(data,record):
    assert record['angle']==0
    trace=json.loads(PROBES.read_text(encoding='utf-8'))
    result={}
    for label,tri in trace.items():
        fraction,(a,b,c,d)=coverage(tri,record['rect'],record['factor'])
        if min(a,b)<0 or c>data.width or d>data.height:
            continue
        y=np.asarray(data.crop((a,b,c,d)),dtype=float)@measure.LUMA
        ink=y[fraction>.72]
        field=y[fraction==0]
        if len(ink)>3:
            result[label]={'interior':len(ink),'median':round(float(np.median(ink)),1),
                           'field':round(float(np.median(field)),1),
                           'gap':round(float(np.median(ink)-np.median(field)),1),
                           'field95':round(float(np.percentile(field,95)),1)}
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trace',action='store_true')
    parser.add_argument('paths',nargs='*',type=Path)
    args=parser.parse_args()
    if args.trace:
        trace()
    if not args.trace and not args.paths:
        parser.error('Provide a scratch frame or --trace')
    for path in args.paths:
        data,record=measure.registered(path)
        print(path.name,json.dumps(check(data,record)))


if __name__=='__main__':
    main()
