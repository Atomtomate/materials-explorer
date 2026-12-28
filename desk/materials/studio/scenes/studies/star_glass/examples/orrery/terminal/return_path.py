"""Find a second image of the last light through an actual shoulder facet.

Read a 17 x 70 pixel gate after the change was noticed in the raw residual.
Test all subrays in that box, including unchanged areas. Only one route is
tested. No estimate of radiance and no change to any saved geometry.
"""
from argparse import ArgumentParser

import bpy
import numpy as np
from mathutils import Vector

from scenes.trial import workshop
from .. import archive, diagnostics, facets, measure, rays, lightpath as lp, speculum as op
from . import study

REGION=np.s_[648:718,1328:1345]


def image(label,period,native):
    if native:
        im,q=measure.registered(archive.path_for(label,period,'pair'))
    else:
        library=archive.read_saved()['frames'] if label=='almanac' else diagnostics.read()
        q=library[label+'-'+period+'-pair']
        im=measure.image_data(archive.HERE/q['file'])
    assert q['angle']==0 and q['factor']==6 and q['rect']==[288,147,226,205]
    return np.asarray(im,dtype=float)[REGION]@measure.LUMA


def projections(side,wall):
    y,x,j,i=np.mgrid[648:718,1328:1345,:side,:side]
    u=((x+(i+.5)/side)/6+288)*1672./1664.-836
    v=300.-((y+(j+.5)/side)/6+147)*1672./1664.
    shape=x.shape
    d=op.unit(np.stack([u.ravel(),v.ravel(),np.full(x.size,-1750.)],axis=-1))
    first,d1=wall.refract(np.broadcast_to(rays.EYE,d.shape),d,1./rays.INDEX)
    q,n,face,ok=wall.cast(first,d1)
    assert ok.all()
    # Restrict the exit query to the observed inner facet. The critical
    # angle is tested on its actual normal, without coating or roughness.
    use=np.flatnonzero(face==39417)
    cos=np.abs(lp.dot(d1[use],n[use]))
    assert (np.sqrt(1.-cos*cos)*rays.INDEX>1.).all()
    dx=lp.bounce(d1[use],n[use])
    p,normal,exitface,ok=wall.cast(q[use],dx)
    assert ok.all()
    normal=np.where((lp.dot(normal,dx)>0)[:,None],normal,-normal)
    tangent=(dx-lp.times(lp.dot(normal,dx),normal))*rays.INDEX
    z=1.-lp.dot(tangent,tangent)
    valid=(z>0)&(exitface==39425)
    dr=tangent+lp.times(np.sqrt(np.clip(z,0.,None)),normal)
    inc=np.rad2deg(np.arccos(cos[valid]))
    print('Traced',x.size,'rays, selected cut',sum(valid))
    print('Incidence in degrees',np.round([inc.min(),inc.max()],3),
          'critical',round(float(np.rad2deg(np.arcsin(1./rays.INDEX))),3))
    return shape,use[valid],d[use[valid]],p[valid],dr[valid]


def sight(scene,graph,pos,d):
    hit=scene.ray_cast(graph,Vector(pos+.0009*d),Vector(d),distance=1600.)
    return hit[4].get('pieceId','') if hit[0] else ''


def objects_seen(world,graph,parts,paths):
    shape,index,front,exit,dr=paths
    marked=np.zeros(np.prod(shape),np.int8)
    view=[]
    for j in range(len(dr)):
        name=sight(world,graph,exit[j],dr[j])
        if name not in study.MOVED:
            continue
        assert sight(world,graph,rays.EYE,front[j])=='globe.shell'
        assert name in ('stars.link11.12','stars.tip11'),name
        if name=='stars.tip11':
            view.append(j)
        marked[index[j]]=1 if name=='stars.link11.12' else 2
    if view:
        ball=facets.Surface(parts['stars.tip11'],graph)
        p,d=ball.refract(exit[view],dr[view],1./1.485)
        for tag,num in [('stars.cloud11',3),('stars.node11',4)]:
            obj=facets.Surface(parts[tag],graph)
            mask=np.array([obj.bvh.ray_cast(a,b)[0] is not None for a,b in zip(p,d)])
            marked[index[view][mask]]=num
    counts=[(marked>i).reshape(shape).sum(axis=(2,3)) for i in range(4)]
    counts[0]-=counts[1]
    return counts


def report(signed,field):
    # The one-pixel tolerance is explicit. No brightness is predicted.
    high=signed>10
    near=np.pad(field.astype(bool),1)
    wide=np.logical_or.reduce([near[i:i+70,j:j+17] for i in range(3) for j in range(3)])
    print('Changes over 10 / directly hit / within one pixel',
          high.sum(),np.sum(high&(field>0)),np.sum(high&wide))
    # These regression limits were chosen after inspection. Optical
    # roughness, finite sampling and the filter can move the response.
    assert high.any() and np.sum(high&wide)>=.90*high.sum()
    assert np.mean(signed[field>0]>0)>.9
    print('Predicted pixels / correct sign / wrong sign',
          (field>0).sum(),np.sum((field>0)&(signed>0)),np.sum((field>0)&(signed<0)))


def main(res,native):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with workshop.section('02 · Star glass'):
        root=study.fixed.build(workshop.materials())
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    parts={o.get('pieceId'):o for o in root.children_recursive if 'pieceId' in o}
    shell=facets.Surface(parts['globe.shell'],graph)
    paths=projections(res,shell)
    old=objects_seen(bpy.context.scene,graph,parts,paths)
    study.refit(root,-15)
    bpy.context.view_layer.update()
    new=objects_seen(bpy.context.scene,graph,parts,paths)
    for name,run in [('original',old),('inclined',new)]:
        for tag,values in zip(('link','glass','mantle','core'),run):
            print(name,tag,'rays',np.sum(values),'pixels',np.sum(values>0))
    assert old[0].any() and not old[1].any()
    assert not new[0].any() and new[2].any() and not new[3].any()
    for period in ('0615-off','0000-on'):
        before=image('almanac',period,native)
        after=image('terminal',period,native)
        levels=np.rint([[q[22,10],q[50,5]] for q in (before,after)]).astype(int)
        reference=[[48,116],[97,72]] if period=='0615-off' else [[17,46],[79,28]]
        np.testing.assert_allclose(levels,reference,atol=0. if native else 4.,rtol=0.)
        print('Marked levels before and after',levels.tolist())
        delta=after-before
        print(period,'native' if native else 'WebP','difference at (1338,670), (1333,698)',
              np.round([delta[22,10],delta[50,5]],2))
        print('Darker in inclined version')
        report(-delta,old[0])
        print('Brighter in inclined version')
        report(delta,new[1])


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('--raw',action='store_true',help='Use native frames instead of the archive')
    args.add_argument('--grid',type=int,default=11,choices=(7,11,19))
    cfg=args.parse_args()
    main(cfg.grid,cfg.raw)
