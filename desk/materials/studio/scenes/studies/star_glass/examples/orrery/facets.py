"""Do the actual triangles preserve the light paths predicted for a pressed foil?

A dry measurement. Use panel --trace first. Follow the same pixels through
the smooth faces of the evaluated model. Compare a change to the foil alone
to a second pass which also substitutes all four shell and two bead faces.
Direct path classification excludes roughness and panel power. --room
checks for obstruction along the returning paths in both air spaces. These
are comparisons of angular footprints, never an estimator of radiance.
"""
from argparse import ArgumentParser

import numpy as np

from . import archive, lightpath as lp, measure, reflection, returns, rays, witness
from . import speculum as op

VIEW=dict(angle=0,frame='0615-off',view='fan',factor=18,rect=[322,233,60,52])
PLANE=next(g for g in reflection.get_panels() if g['name']=='Vault')


class Surface:
    """World coordinates, loop triangle indices and split shading normals."""
    def __init__(self,original,graph):
        from mathutils.bvhtree import BVHTree
        from library.components.test_gauge import coordinates,transformed
        obj=original.evaluated_get(graph)
        mesh=obj.to_mesh()
        try:
            mesh.calc_loop_triangles()
            matrix=obj.matrix_world
            coords=transformed(coordinates(mesh).astype(float),matrix)
            triangles=np.array([tuple(t.vertices) for t in mesh.loop_triangles])
            loops=np.array([tuple(t.loops) for t in mesh.loop_triangles])
            self.polygon=np.array([t.polygon_index for t in mesh.loop_triangles])
            normals=np.empty((len(mesh.loops),3),np.float32)
            mesh.corner_normals.foreach_get('vector',normals.ravel())
            transform=np.array(matrix.to_3x3().inverted().transposed(),dtype=float)
            self.n=op.unit(normals.astype(float)@transform.T)[loops]
            self.p=coords[triangles]
            self.bvh=BVHTree.FromPolygons(coords.tolist(),triangles.tolist(),all_triangles=True)
            print(original['pieceId'],len(triangles),'triangles')
        finally:
            obj.to_mesh_clear()

    def cast(self,origin,direction):
        """First hit and its interpolated normal. Offset the query inside the medium."""
        tri=np.zeros(len(direction),dtype=int)
        t=np.zeros(len(direction))
        for i,(p,d) in enumerate(zip(origin+.0004*direction,direction)):
            _,_,j,r=self.bvh.ray_cast(p,d)
            if j is not None:
                tri[i]=j
                t[i]=r+.0004
        a,b,c=np.swapaxes(self.p[tri],0,1)
        u=b-a
        v=c-a
        # Recompute the intersection in double precision for barycentric interpolation.
        normal=np.cross(u,v)
        live=t>0
        dt=np.divide(lp.dot(normal,a-origin),lp.dot(normal,direction),
                     out=np.zeros_like(t),where=live)
        pos=origin+lp.times(dt,direction)
        e=pos-a
        area=lp.dot(normal,normal)
        h=lp.dot(np.cross(e,v),normal)/area
        k=lp.dot(np.cross(u,e),normal)/area
        weights=np.stack([1.-h-k,h,k],axis=-1)
        smooth=op.unit(np.einsum('ijk,ij->ik',self.n[tri],weights))
        assert np.min(weights[live])>-.06
        assert np.max(np.abs(t[live]-dt[live]))<.01
        return pos,smooth,self.polygon[tri],live

    def refract(self,p,d,eta,final=False):
        point,n,_,use=self.cast(p,d)
        assert np.all(use)
        n=np.where((lp.dot(n,d)>0)[:,None],n,-n)
        tangent=(d-lp.times(lp.dot(n,d),n))*eta
        sq=1.-lp.dot(tangent,tangent)
        if final:
            # Paths through the cut shoulder can reflect internally.
            return point,tangent+lp.times(np.sqrt(np.clip(sq,0.,None)),n),sq>0
        assert np.all(sq>0)
        return point,tangent+lp.times(np.sqrt(sq),n)


def eye(x,y):
    i=((x+.5)/18+VIEW['rect'][0])*1672./1664.-836
    j=300.-((y+.5)/18+VIEW['rect'][1])*1672./1664.
    return np.broadcast_to(rays.EYE,(len(x),3)),op.unit(np.stack([i,j,np.full_like(i,-1750)],axis=-1))


def evaluate(v,foil,ball=None,shell=None,paths=None):
    """Trace in room coordinates. Use the same clear field in each pass."""
    x,y=v['x'],v['y']
    if shell:
        p,d=eye(x,y)
        p,d=shell.refract(p,d,1./rays.INDEX)
        p,d=shell.refract(p,d,rays.INDEX)
        p,d=ball.refract(p,d,1./op.INDEX)
    else:
        p,d,_=returns.beam(0,VIEW,x,y)
        p,d=returns.toward(p,d,op.BALL,1./op.INDEX)
        p+=rays.A

    f,n,face,good=foil.cast(p,d)
    live=good&(face<288*25*2)&(face%2==0)
    d=lp.bounce(d,n)
    centre=rays.A+op.CORE@lp.AXES
    hit=lp.near_source(f,d,centre)<lp.HOT
    # Short-circuit the missed rays before tracing the backward direction.
    a,b=f[live],d[live]
    if shell:
        a,b=ball.refract(a,b,op.INDEX)
        inside=a
        a,b=shell.refract(a,b,1./rays.INDEX)
        middle=a
        enter=(a-rays.O)@rays.Z>102*np.cos(np.deg2rad(42))
        a,b,passes=shell.refract(a,b,rays.INDEX,final=True)
        smooth=enter&((a-rays.O)@rays.Z>107*np.cos(np.deg2rad(42)))
        print('Beyond clear patch',int(np.sum(~smooth)),'total reflection there',
              int(np.sum(~passes&~smooth)),'in clear patch',int(np.sum(~passes&smooth)))
    else:
        a,b,tir=lp.through(a-rays.A,b,op.BALL,op.INDEX)
        assert not tir.any()
        a,b,tir=lp.through(a+rays.A-rays.O,b,102.,1./rays.INDEX)
        assert not tir.any()
        a,b,tir=lp.through(a,b,107.,rays.INDEX)
        assert not tir.any()
        a+=rays.O
        passes=np.ones(len(a),bool)
    panel=np.zeros_like(live)
    panel[live]=passes&reflection.panel(a-rays.O,b,PLANE)
    if shell:
        print('Panel through cut area',int(np.sum(panel[live]&~smooth)))
        if paths is not None:
            assert live.all()
            paths.update(inside=inside,middle=middle,exit=a,direction=b,smooth=smooth)
    return dict(front=live,nominal=panel,hot=hit&live)


def report(v,actual):
    print('Active front',int(actual['front'].sum()),'of',len(v['x']))
    for k in ('nominal','hot'):
        a,b=v[k],actual[k]
        agree=(a&b).sum()/(a|b).sum()
        print(k,int(a.sum()),'ideal',int(b.sum()),'mesh',int((a&b).sum()),
              'in common. Intersection/union',round(float(agree),5))
        if k=='nominal':
            print('Above centre',int(np.sum(b&v['above'])))
    for name,(x,y,_) in witness.locations().items():
        zone=(np.abs(v['x']-x)<=2)&(np.abs(v['y']-y)<=2)
        assert zone.sum()==25
        print(name,'core',int(np.sum(zone&actual['hot'])),'panel',int(np.sum(zone&actual['nominal'])))


def blockers(v,actual,paths,scene,graph):
    """Stop possible Vault rays on either side of the glass, in air."""
    from . import panel
    from collections import Counter
    light,=(o for o in scene.objects if o.type=='LIGHT' and o.name=='Vault')
    plane=np.array(light.matrix_world)
    centre=plane[:3,3]
    normal=plane[:3,2]
    check=actual['nominal']
    inside=paths['inside'][check]
    middle=paths['middle'][check]
    rim=paths['exit'][check]
    d=paths['direction'][check]
    distance=((centre-rim)@normal)/(d@normal)
    hit=rim+lp.times(distance,d)
    u,vv,zz=((hit-centre)@plane[:3,:3]).T
    assert np.max(np.abs(u))<=light.data.size/2+.001 and np.max(np.abs(vv))<=light.data.size_y/2+.001
    a,m=panel.trace_hits(scene,graph,inside,middle)
    b,n=panel.trace_hits(scene,graph,rim,hit)
    free=check.copy()
    free[check]=(a=='')&(b=='')
    # Another real area light can lie along the very same direction.
    # This geometric check does not assign flux or assume that a light
    # surface has the opacity of a piece of apparatus.
    sky,=(o for o in scene.objects if o.type=='LIGHT' and o.name=='Desk sky')
    frame=np.array(sky.matrix_world)
    travel=((frame[:3,3]-rim)@frame[:3,2])/(d@frame[:3,2])
    to_sky=rim+lp.times(travel,d)
    u,vv,zz=((to_sky-frame[:3,3])@frame[:3,:3]).T
    common=free[check]&(travel>0)&(np.abs(u)<sky.data.size/2)&(np.abs(vv)<sky.data.size_y/2)
    near=common&(travel<distance)
    print('Clear Vault rays',free.sum(),'also through sky plane rectangle',common.sum(),
          'sky nearer',near.sum())
    print('Sky / Vault distance range, mm',np.round([travel[common].min(),travel[common].max(),
                                                    distance[common].min(),distance[common].max()],2))
    nearby=free.copy()
    nearby[check]=near
    for name,(x,y,_) in witness.locations().items():
        patch=(np.abs(v['x']-x)<=2)&(np.abs(v['y']-y)<=2)
        print(name,'also crossing Desk sky before Vault',int((patch&nearby).sum()))
    print('Meshes checked',m,n,'inside and outside')
    print('First ten inside hits',Counter(a).most_common(10))
    print('First ten outside hits',Counter(b).most_common(10))
    print('Reach Vault',int(np.sum(free)),'above',int(np.sum(free&v['above'])),
          'outside smooth area',int(np.sum(free&~paths['smooth'])))
    for name,(x,y,_) in witness.locations().items():
        patch=(np.abs(v['x']-x)<=2)&(np.abs(v['y']-y)<=2)
        print(name,'total free',int(np.sum(patch&free)),
              'inside',Counter(a[patch[check]]),'outside',Counter(b[patch[check]]))
        # The four 5 x 5 patches were fixed before this detailed trace.
        assert (free[patch]==(name in ('panel','both'))).all()
        assert (actual['hot'][patch]==(name in ('core','both'))).all()
    from . import spread
    ordered=np.array([v['y'][(v['x']==x)&free].min() for x in spread.COLUMNS])
    print('First actual panel ray on each test column',ordered.tolist())
    on=ordered-spread.FIRST
    print('Mesh edge minus smooth edge range and median',int(on.min()),int(on.max()),float(np.median(on)))
    assert not (free&v['above']).any()
    assert np.sum(free&~actual['hot'])>np.sum(actual['hot'])
    photo=archive.path_for('almanac','0615-off','fan')
    if photo.with_suffix('.json').is_file():
        frame,rec=measure.registered(photo)
        assert v['mesh']==rec['fixed']['geometrySHA256']
        panel.summarise(dict(x=v['x'],y=v['y'],vault=free,hot=actual['hot'],
                             nominal=check,above=v['above']),frame)
    off=archive.path_for('no-vault','0615-off','fan')
    if off.with_suffix('.json').is_file() and photo.with_suffix('.json').is_file():
        other,test=measure.registered(off)
        assert test['referenceSHA256']==rec['rgbSHA256']
        print('Negative control')
        panel.summarise(dict(x=v['x'],y=v['y'],vault=free,hot=actual['hot'],
                             nominal=check,above=v['above']),other)
        delta=(np.asarray(frame)[v['y'],v['x']].astype(float)-np.asarray(other)[v['y'],v['x']])@measure.LUMA
        for label,region in (('panel',free&~actual['hot']),('upper core',v['above']&actual['hot']),
                             ('lower core',actual['hot']&~v['above']),('lower other',~v['above']&~free&~actual['hot'])):
            print(label,'paired change p10,50,90',np.round(np.percentile(delta[region],[10,50,90]),2))
    return free


def compare(full=False):
    from . import well
    import bpy
    if full:
        from . import render
        scene,job=render.prepare('almanac','0615-off',28)
        held=archive.read_saved()['frames']['almanac-0615-off-pair']
        assert job['fixed']['geometrySHA256']==held['mesh']
    else:
        well.guard()
    graph=bpy.context.evaluated_depsgraph_get()
    parts={o.get('pieceId'):o for o in bpy.context.scene.objects}
    foil,ball,shell=[Surface(parts[key],graph) for key in ('stars.foil0','stars.binary0','globe.shell')]
    with np.load(measure.SCRATCH/'vault-fan.npz') as v:
        assert v['mesh']==archive.read_saved()['frames']['almanac-0615-off-pair']['mesh']
        print('Actual foil and analytic glass')
        report(v,evaluate(v,foil))
        print('Actual foil, inner ball and outer wall')
        paths={}
        actual=evaluate(v,foil,ball,shell,paths)
        report(v,actual)
        if full:
            blockers(v,actual,paths,scene,graph)


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('--room',action='store_true',help='Use full room geometry to test the returning paths')
    compare(args.parse_args().room)
