"""Fitted grip, socket land and draw direction on two curved tubes."""
import bpy
import numpy as np
from .hardware import coordinates
from scenes.studies.reading_lamp import check as contract
from . import fit,study,trial
from .check import setup


def profile(part,steps):
    v=coordinates(part.data).reshape(-1,steps,3)
    r=np.linalg.norm(v[:,:,:2],axis=2)
    return v[:,0,2],r


def bushing(parts):
    grip=parts['stem.grip']
    shaft=parts['stem']
    collar0=parts['stem.collar.0']
    collar1=parts['stem.collar.1']
    bore0=coordinates(collar0.data)[:,2].max()+collar0.location.y
    bore1=coordinates(collar1.data)[:,2].min()+collar1.location.y
    z,r=profile(grip,384)
    u,s=profile(shaft,192)
    bore=r[-4:,0]
    # In the taper also test the two axial breaks, where a piecewise
    # pair of linear section segments may have its smallest clearance.
    x=np.r_[z[-4:],u[(u>z.min())&(u<z.max())]]
    openings=np.interp(x,z[-4:][::-1],bore[::-1])
    radial=openings*np.cos(np.pi/384)-np.interp(x,u,s[:,0])
    np.testing.assert_allclose([z.min(),z.max()],[bore0,bore1],atol=.0002)
    assert radial.min()>.030 and r.max()<=7.65001
    print('Flutes',round(float(z.min()),4),round(float(z.max()),4),
          'mm. Worst grip clearance',round(float(radial.min()),5),'mm')
    wall=parts['socket']
    ring=parts['socket.ring']
    h,rr=profile(wall,256)
    lo,hi,bore,od=fit.envelope(coordinates(ring.data))
    assert abs(lo-45.72)<.0001 and abs(hi-50.55)<.0001
    assert (np.diff(h)>=-1e-5).all()
    for height in (lo,hi):
        jj=np.abs(h-height)<.0001
        face=rr[jj,0]
        np.testing.assert_allclose(sorted(face),[11.72,11.895],atol=.0001)
        assert bore<face.max()<12.04
    clearance=bore*np.cos(np.pi/(56*24))-11.72
    assert clearance>.039
    print('Socket bore',round(float(bore),5),'mm radius, minimum straight land clearance',
          round(float(clearance),5),'mm. Axial contacts at both lips.')
    return clearance


def grain(parts):
    graph=bpy.context.evaluated_depsgraph_get()
    for key in ('stem.crank','neck'):
        p=parts[key]
        ev=p.evaluated_get(graph)
        m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=graph)
        try:
            path=ev.data.splines[0]
            count=len(path.points)
            n=len(m.vertices)//(count+2)
            uv=m.uv_layers['UVMap']
            start=len(m.vertices)-count*n
            verts=np.empty(len(m.loops),dtype='i')
            m.loops.foreach_get('vertex_index',verts)
            field=np.empty((len(m.loops),2),dtype='f')
            uv.data.foreach_get('uv',field.ravel())
            keep=verts>=start
            u,v=field[keep].T
            stations=(verts[keep]-start)//n
            sector=(verts[keep]-start)%n
            np.testing.assert_allclose(u,stations/(count-1),atol=.000002)
            wrap=np.minimum(np.abs(v-sector/n),np.abs((v-sector/n)-1))
            assert wrap.max()<.000002
            print(key,count,'stations x',n,'sides. UV map verified on',len(u),'corners')
            inputs=p.active_material.node_tree.nodes['Principled BSDF'].inputs
            tan=inputs['Tangent'].links[0].from_node
            assert tan.direction_type=='UV_MAP' and tan.uv_map=='UVMap'
            assert inputs['Anisotropic'].is_linked
            assert abs(inputs['Anisotropic Rotation'].default_value-.25)<.00001
        finally:
            ev.to_mesh_clear()


def arch_measurement(parts,style):
    """Measure the evaluated profile normal to each actual mounting axis.
    Local angular samples of both ferrules are round. The conservative
    inradius suffices to bound the complete tube at each seat.
    """
    from . import arch
    obj=parts['neck']
    if style:
        arch.make(parts,style)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    src=obj.evaluated_get(graph)
    m=src.to_mesh()
    try:
        xyz=coordinates(m).astype(float)
        tri=fit.triangles(m)
        ends=np.vstack((tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]))
        pts=np.array([p.co.xyz for p in src.data.splines[0].points])
        assert len(pts)==193
        rings=xyz[-193*64:].reshape(193,64,3)
        fit.near(rings.mean(1),pts)
        fit.near(np.linalg.norm(rings-pts[:,None],axis=2),4.59)
        a,b=np.diff(pts,axis=0)[:-1],np.diff(pts,axis=0)[1:]
        def magnitude(v):
            return np.linalg.norm(v,axis=1)
        k=2*magnitude(np.cross(a,b))/(magnitude(a)*magnitude(b)*magnitude(a+b))
        crest=pts[np.argmax(pts[:,1])]
        peak=1/k.max()
        assert np.all(np.diff(pts[:,0])<0)
        print(style or 'First',round(peak,3),'mm minimum circumradius, crest',
              np.round(crest+np.array(src.matrix_world.translation),3))
        if style:
            assert peak>15.25
        for key,index in (('neck.union',0),('socket.gland',-1)):
            seat=parts[key]
            mat=np.array(seat.matrix_world.inverted()@src.matrix_world)
            p=xyz@mat[:3,:3].T+mat[:3,3]
            collar=coordinates(seat.data)
            heights,counts=np.unique(collar[:,2],return_counts=True)
            n=counts[0]
            assert counts.min()==counts.max()
            radii=collar.reshape(-1,n,3)[:,0,0]
            exposed=heights.max()
            # Only include the inserted end at the socket. The opposite
            # straight length also passes behind the socket's datum plane.
            tube=p[-193*64:].reshape(193,64,3)
            end=tube[index]
            if style:
                fit.near(np.ptp(end[:,2]),0.)
            bound=32*64
            first=len(p)-193*64
            last=len(p)
            cut=first+bound if index==0 else last-bound
            zone=ends[(ends[:,0]>=first)&(ends[:,1]>=first)]
            zone=zone[np.all(zone<cut,axis=1) if index==0 else np.all(zone>=cut,axis=1)]
            local=p[zone][:,:,[0,2,1]]
            lip=fit.section(local,exposed)
            assert len(lip)>20
            probes=p[np.unique(zone)]
            inside=probes[probes[:,2]<=exposed]
            assert inside[:,2].min()>heights.min()
            test=[inside]
            for h in heights[heights>inside[:,2].min()]:
                test.append(fit.section(local,h)[:,[0,2,1]])
            q=np.vstack(test)
            clearance=np.interp(q[:,2],heights,radii)*np.cos(np.pi/n)-np.linalg.norm(q[:,:2],axis=1)
            print(key,'minimum seat cover',round(clearance.min(),4),
                  'mm, cap span',round(np.ptp(end[:,2]),6),'mm')
            if style:
                assert clearance.min()>.44
                assert np.max(np.abs(end.mean(0)[:2]))<.0005
    finally:
        src.to_mesh_clear()


def cover(parts,current):
    """Bound the entire collar end in the rear stationary bearing.

    The local flat end is a convex disc. Its radial and axial maxima
    therefore occur at a boundary vertex. Use the inscribed polygon
    radius of the outer turning at every break within that axial span.
    """
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    case=parts['pivot.cheek'].evaluated_get(graph)
    collar=parts['stem.gland'].evaluated_get(graph)
    contract.closed(case)
    tree=contract.bvh(case)
    assert not tree.overlap(tree)
    z,r=profile(case,288)
    fit.near([z.max(),r.max(),r[-1,0]],[-7.5,16.5,15.35])
    q=coordinates(collar.data).astype('d')
    top=q[q[:,2]==q[:,2].max()]
    C=np.asarray(case.matrix_world.inverted()@collar.matrix_world)
    end=(top@C[:3,:3].T)+C[:3,3]
    assert len(end)>=192
    fit.near([end[:,1].min(),end[:,1].max()],[-13,-13])
    lo,hi=end[:,2].min(),end[:,2].max()
    outside=np.linalg.norm(end[:,:2],axis=1).max()
    if not current:
        fit.near(lo-z.min(),-.80)
        print('Flat back. Collar cap extends past the back by',round(z.min()-lo,5),'mm')
        return
    assert z.min()<lo<hi<z.max()
    # The radial land before the quarter-round has constant Z. Starting
    # at its outer end leaves precisely one radius per axial station.
    shoulder=r[:,0]>13.60
    radii=r[shoulder].min(axis=1)
    breaks=z[shoulder]
    assert np.min(np.diff(breaks))>0 and breaks[0]<lo
    xs=np.r_[lo,breaks[(lo<breaks)&(breaks<hi)],hi]
    housing=np.interp(xs,breaks,radii)*np.cos(np.pi/288)
    bound=housing.min()-outside
    assert bound>.38
    print('Rounded back. Collar top axial span',np.round([lo,hi],5),
          'outer limit',round(outside,5),'least inscribed radius',round(housing.min(),5),
          'mm. Conservative margin',round(bound,5),'mm')


def run():
    m=setup()
    root=study.original.build(m)
    trial.apply(root,'mixed-sweep-silk-draw-reeds-saddle')
    bpy.context.view_layer.update()
    parts={p['partId']:p for p in root.children_recursive if p.get('partId')}
    assert min(fit.crank(parts,'Swept elbow'))>0
    graph=bpy.context.evaluated_depsgraph_get()
    for key in ('stem.gland','stem.grip','socket'):
        p=parts[key].evaluated_get(graph)
        contract.closed(p)
        tree=contract.bvh(p)
        assert not tree.overlap(tree)
        print(key,'closed and oriented, no self-overlap')
    bushing(parts)
    grain(parts)
    from . import sweep
    cover(parts,False)
    sweep.hood(parts)
    cover(parts,True)
    sweep.waist(parts)
    assert min(fit.crank(parts,'Tapered elbow'))>0
    for style in (None,'bow','loop'):
        arch_measurement(parts,style)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    run()
