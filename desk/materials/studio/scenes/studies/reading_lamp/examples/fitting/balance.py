"""Measure both ends of the sliding grip, and the original wire interference."""
import bpy
import numpy as np
from scenes.studies.reading_lamp import check as contract
from . import bearings,check,drum,study,trial
from .hardware import coordinates


def inspect(parts,fluted):
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    for name in ('balance.weight','balance.line.0','balance.line.1'):
        piece=parts[name].evaluated_get(graph)
        contract.closed(piece)
        tree=contract.bvh(piece)
        assert not tree.overlap(tree)
    z,r=bearings.profile(parts['balance.weight'],384)
    d=np.linalg.norm(coordinates(parts['balance.rod'].data)[:,:2],axis=1)
    margin=r.min()*np.cos(np.pi/384)-d[-288:].max()
    assert .039<margin<.041
    assert np.abs(np.max(r)-16.744)<.001
    v=r[np.argmin(np.abs(z))]
    depth=np.ptp(v)
    np.testing.assert_allclose(depth,.233 if fluted else 0.,atol=.00002)
    if fluted:
        np.testing.assert_allclose(np.repeat(v.max(),24),v[::16],atol=.00002)
    print('Fluted' if fluted else 'Plain','bores clear by',round(margin,5),
          'mm. Depth',round(float(depth),5),'mm')
    for index,where in enumerate((-3.9,3.9)):
        body=(np.abs(z-where)<.35)
        assert np.all(np.diff(z[body])>0)
        wire,s=bearings.profile(parts[f'balance.line.{index}'],384)
        # Match both polygon grids. Include all axial changes on either
        # edge before testing the full piecewise-linear radial clearance.
        a,b=wire[-6:][::-1],s[-6:,0][::-1]
        x=np.r_[a,z[(z>=min(a))&(z<=max(a))]]
        on_ring=np.interp(x,a,b)
        below=np.interp(x,z[body],r[body,0])
        clearance=on_ring-below
        assert np.min(clearance)>-.000015
        land=x[np.abs(clearance)<.000015]
        np.testing.assert_allclose([min(land),max(land)],[where-.135,where+.135],atol=.000015)
        np.testing.assert_allclose(r[body],r[body,0,None]+np.zeros((1,384)),atol=.00001)
        print('Wire',index,'continuous bearing',round(float(np.ptp(land)),5),'mm')


def bulk(part,skip=0):
    """Signed tetrahedra on local vertices, excluding the nested silver
    that occupies the same notional wall. All coordinates are in mm.
    """
    from mathutils import Vector
    from . import fit
    v=coordinates(part.data).astype('d')
    indices=fit.triangles(part.data)
    if skip:
        keep=len(v)-skip
        assert np.all((indices<keep).any(axis=1)==(indices<keep).all(axis=1))
        indices=indices[indices[:,0]<keep]
    a,b,c=v[indices].transpose(1,0,2)
    d=np.einsum('ij,ij->i',np.cross(a,b),c)/6
    volume=d.sum()
    assert volume>0
    centroid=(d[:,None]*(a+b+c)).sum(axis=0)/(4*volume)
    world=np.array(part.matrix_world@Vector(centroid))
    return float(volume),world


def leverage(parts):
    """Geometric sensitivity only. Suppose the bell stock and one slider
    were homogeneous and equally dense. Other hardware is deliberately
    omitted, so these two moments alone do not describe the complete lamp.
    """
    from scenes.studies.reading_lamp.study import PIVOT,ROD
    bell=parts['shade']
    nested=any('Silver under cobalt' in m.name for m in bell.data.materials)
    A,a=bulk(bell,74*576 if nested else 0)
    B,b=bulk(parts['balance.weight'])
    print('Bell and slider, uniform volumes in cubic mm',round(A,2),round(B,2))
    print('Centres relative to spindle at 76, mm',np.round(a-PIVOT,3),np.round(b-PIVOT,3))
    assert np.linalg.norm((b-PIVOT)-np.array(ROD)*76)<.002
    print('Pose, projected bell arm, then slider arm and opposing % for 70,76,82 mm')
    for angle in (-12,0,12):
        t=np.deg2rad(angle)
        normal=np.array([np.cos(t),-np.sin(t),0])
        x=(a-PIVOT)@normal
        positions=(b-PIVOT)+np.array([-6.,0.,6.])[:,None]*np.array(ROD)
        y=positions@normal
        fraction=B*y/(-A*x)
        assert x<0 and np.all(y>0)
        np.testing.assert_allclose(fraction[2]/fraction[0],82/70,atol=.00001)
        print(angle,round(x,3),np.round(y,3),np.round(fraction*100,2))


def report():
    root=study.build(check.setup())
    bpy.context.view_layer.update()
    parts={p['partId']:p for p in root.children_recursive if p.get('partId')}
    leverage(parts)


def run():
    root=study.original.build(check.setup())
    trial.apply(root,'mixed-poise-silk')
    parts={p['partId']:p for p in root.children_recursive if p.get('partId')}
    p=parts['balance.weight']
    z,r=bearings.profile(p,288)
    for i,where in enumerate((-3.9,3.9)):
        h,w=bearings.profile(parts[f'balance.line.{i}'],192)
        interference=np.interp(where,z[:-2],r[:-2,0])-w.min()
        assert abs(interference-.04)<.00002
        print('Old radial engagement',round(interference,5),'mm')
    for fluted in (False,True):
        drum.turn(parts,fluted)
        inspect(parts,fluted)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    run()
    report()
