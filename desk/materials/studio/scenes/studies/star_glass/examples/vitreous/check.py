"""Check the material interfaces and the reading on actual evaluated meshes."""
import argparse
from collections import Counter
import bpy
import numpy as np
from scenes.studies.star_glass import study, check_roll, check
from scenes.trial import workshop as w
from . import study as vitreous

def height(z,spec):
    span=spec.get('lip',0.)
    if not span:
        return check_roll.crown(z)
    p=6.54-span
    top=.366-.045*np.sin(np.clip((z-4.2)/(p-4.2),0,1)*np.pi/2)**2
    top-=.321*np.sin(np.clip((z-p)/span,0,1)*np.pi/2)**2
    return np.where(z<=4.2,check_roll.crown(z),top)


class Piece(check_roll.Piece):
    def __init__(self,obj,graph,spec):
        self.spec=spec
        super().__init__(obj,graph)

    def surface(self,mesh,matrix):
        if self.key.startswith('equator.'):
            self.roll=lambda z: height(z,self.spec)
            self.depth=166+self.roll(self.z)-self.r
        super().surface(mesh,matrix)


def profile(face,edges,spec):
    knots=np.r_[np.linspace(-1.4,4.2,15),np.linspace(4.2,6.6,17)[1:]]
    sector=(face.angle+30.5)/10
    front=(abs(face.depth)<check_roll.EPS)&(abs(sector-np.rint(sector))<.00001)
    rows=np.flatnonzero(front&(face.z>=-1.4002)&(face.z<=6.6002))
    stations=np.rint(sector[rows]).astype(int)%36
    rows=rows[np.lexsort((face.z[rows],stations))]
    np.testing.assert_array_equal(np.sort(stations),np.repeat(np.arange(36),len(knots)))
    check_roll.close(face.z[rows],np.tile(knots,36))
    check_roll.close(face.r[rows],np.tile(166+height(knots,spec),36))
    columns=rows.reshape(36,-1)
    assert np.all(np.isin(columns[:,:-1].astype(np.int64)*len(face.xyz)+columns[:,1:],edges))
    check_roll.close(face.r.max(),166.366)
    print('36 seams,',len(rows),'knots. Peak radius',face.r.max())


def interfaces(objects,spec):
    face=objects['equator.face']
    fused=spec.get('bond')=='fused'
    slots=list(face.data.materials)
    assert len(slots)==(1 if fused else 2)
    glass=slots[0]
    def output(material,socket):
        out=material.node_tree.nodes['Material Output']
        return out.inputs[socket].links[0].from_node
    air=output(glass,'Surface')
    assert air.type=='BSDF_GLASS'
    assert abs(air.inputs['IOR'].default_value-vitreous.IOR)<1e-5
    assert not air.inputs['Color'].is_linked
    np.testing.assert_allclose(air.inputs['Color'].default_value,(1,1,1,1))
    if not fused:
        boundary=output(slots[1],'Surface')
        if spec.get('bond')=='silver':
            assert boundary.type=='BSDF_PRINCIPLED' and boundary.inputs['Metallic'].default_value==1
        elif spec.get('bond')=='unity':
            assert boundary.type=='BSDF_REFRACTION'
        else:
            assert boundary.type=='BSDF_TRANSPARENT'
    for m in slots:
        vol=output(m,'Volume')
        assert vol.type=='VOLUME_ABSORPTION'
        rgb=np.asarray(vol.inputs['Color'].default_value)[:3]
        coeff=(1-rgb)*vol.inputs['Density'].default_value
        np.testing.assert_allclose(coeff,spec['k'],atol=1e-5)
    silver=output(objects['equator.silver'].data.materials[0],'Surface')
    if spec.get('ag'):
        from .silver import AG_N,AG_K
        materials=objects['equator.silver'].data.materials
        assert len(materials)==2
        for mat,medium in zip(materials,[vitreous.IOR,1.]):
            node=output(mat,'Surface')
            assert node.bl_idname=='ShaderNodeBsdfMetallic' and node.fresnel_type=='PHYSICAL_CONDUCTOR'
            assert node.distribution=='MULTI_GGX'
            assert all(node.inputs[s].is_linked for s in ('Roughness','Anisotropy','Tangent','Normal'))
            for field,value in (('IOR',AG_N),('Extinction',AG_K)):
                np.testing.assert_allclose(node.inputs[field].default_value,np.array(value)/medium,atol=.000001)
        print('Conductor in glass and air. IOR',tuple(silver.inputs['IOR'].default_value))
    else:
        assert silver.type=='BSDF_PRINCIPLED' and silver.inputs['Metallic'].default_value==1
    if spec.get('bright'):
        feed=objects['equator.silver'].data.attributes['Cut']
        amount=np.empty(len(feed.data),dtype='f')
        feed.data.foreach_get('value',amount)
        assert np.isfinite(amount).all() and amount.min()==0. and amount.max()==1.
    print('Air / glass',air.inputs['IOR'].default_value,'absorption per mm',coeff,'bond and metal present')
    return coeff


def verify_bond(glass,silver,objects,spec):
    n=vitreous.N*spec.get('step',1)
    fused=spec.get('bond')=='fused'
    sign=-1. if fused else 1.
    count=len(silver.xyz)-4*n
    offset=len(glass.xyz)-count
    front=silver.xyz[:count].reshape(-1,n,3)
    back=glass.xyz[offset:].reshape(-1,n,3)
    np.testing.assert_array_equal(front[[0,-1]],back[[0,-1]])
    gap=glass.r[offset:]-silver.r[:count]
    np.testing.assert_allclose(gap[n:-n],sign*vitreous.BOND,atol=.00010,rtol=0.)
    np.testing.assert_allclose(glass.z[offset:],silver.z[:count],atol=.00010,rtol=0.)
    assert np.min(np.diff(silver.z[:count].reshape(-1,n),axis=0))>.005
    def contact_triangles(indices):
        rows=np.sort(indices.astype(np.int64),axis=1)
        result=np.sort((rows[:,0]*count+rows[:,1])*count+rows[:,2])
        assert len(np.unique(result))==len(indices)
        return result
    glass_tri=glass.tri[np.all(glass.tri>=offset,axis=1)]-offset
    silver_tri=silver.tri[np.all(silver.tri<count,axis=1)]
    assert len(glass_tri)==2*(count-n)
    np.testing.assert_array_equal(contact_triangles(glass_tri),contact_triangles(silver_tri))
    # The fused trial has only a glass shader. The metal intercepts every
    # ray before the rear glass wall. Preceding trials use a buried slot.
    gmesh=objects['equator.face'].data
    slots=np.empty(len(gmesh.polygons),dtype='i')
    gmesh.polygons.foreach_get('material_index',slots)
    cols=np.empty(len(gmesh.loop_triangles),dtype='i')
    gmesh.loop_triangles.foreach_get('polygon_index',cols)
    if fused:
        assert not np.any(slots)
    else:
        np.testing.assert_array_equal(slots[cols],np.all(glass.tri>=offset,axis=1))
    if spec.get('ag'):
        substrate=objects['equator.silver'].data
        medium=np.empty(len(substrate.polygons),dtype='i')
        substrate.polygons.foreach_get('material_index',medium)
        np.testing.assert_array_equal(medium,~np.all(silver.tri<count,axis=1))
    print(len(glass_tri),'matching triangles.',n*2,'perimeter seats. Radial contact interval, microns',
          np.round(np.percentile(gap[n:-n],[0,50,100])*1000,3))
    # Query both closed boundaries across each 10 degree sector, using
    # developed coordinates that miss the diamond, numeral and graduations.
    g,s=glass.tree(),silver.tree()
    axis=np.asarray(study.AXIS)
    c=np.asarray(study.CENTER)
    sample=[]
    for i in range(36):
        for dx in (2.54,3.54,6.51):
            t=np.radians(study.START+10*i+dx)
            radial=np.cos(t)*np.asarray(study.ZERO)+np.sin(t)*np.asarray(study.EAST)
            for h in np.linspace(-7.74,7.36,193):
                v=c+h*axis
                skin=g.ray_cast(v+167*radial,-radial,2.)[0]
                back_hit=g.ray_cast(v+165.24*radial,radial,1.30)[0]
                substrate=s.ray_cast(v+167*radial,-radial,2.)[0]
                assert None not in (skin,back_hit,substrate)
                target=substrate if fused else back_hit
                sample.append((np.dot(skin-target,radial),np.dot(back_hit-substrate,radial)*sign))
    thickness,bond=np.asarray(sample).T
    assert thickness.min()>.295 and thickness.max()<.90
    assert bond.min()>.0002 and bond.max()<=vitreous.BOND+.00015
    print('Measured on',len(sample),'radial paths. Enamel in mm',np.round(np.percentile(thickness,[0,50,100]),5))
    # Only the seating lines should touch at the two shared perimeters.
    pairs=np.asarray(g.overlap(s),dtype=int)
    if len(pairs):
        ends=glass.z[glass.tri[pairs[:,0]]]
        assert np.all((ends.min(axis=1)<-7.9998)|(ends.max(axis=1)>7.6498))
        print(len(pairs),'contact pairs at the two seats. No intersecting faces inside.')
    return [float(thickness.min()),float(thickness.max())]


def check_cuts(silver,obj,spec):
    """Compare actual polished normals with five-point secants of the flutes."""
    if not spec.get('opposed') and spec.get('slope')!='physical':
        return
    n=vitreous.N*spec.get('step',1)
    count=round(6.51/spec['pitch'])
    rows=8*count+1
    r=silver.r.reshape(-1,n)
    z=silver.z.reshape(-1,n)
    # Start on the flat course between the two parting cuts and the figures.
    a=np.flatnonzero(abs(z[:,0]+.85)<.00015)
    assert len(a)==1
    a=a[0]
    ii=a+np.arange(count)[:,None]*8+np.arange(2,7)
    def derivative(v):
        return (v[ii-2]-8*v[ii-1]+8*v[ii+1]-v[ii+2])/12.
    grad=derivative(r)/derivative(z)
    mesh=obj.data
    vector=np.empty((len(mesh.loops),3),dtype='f')
    mesh.corner_normals.foreach_get('vector',vector.ravel())
    ring=vector[:(a+rows)*n*6:6].astype(float)@check_roll.FRAME
    ids=ii[...,None]*n+np.arange(n)
    radial=silver.v[ids,:2]/r[ii,...,None]
    actual=-ring[ids,2]/np.sum(ring[ids,:2]*radial,axis=-1)
    delta=np.abs(np.degrees(np.arctan(grad)-np.arctan(actual)))
    # Catch a derivative taken per sample instead of per flute.
    print('Slope residual in degrees on',delta.size,'flanks',np.round(np.percentile(delta,[50,99,100]),4))
    assert delta.max()<.55
    assert np.all(np.isfinite(silver.xyz))


def check_heads(objects,glass,parts):
    """Every sector under the base of every marker must share its counterpart."""
    from .seats import SEAT,STEPS
    def floors(v):
        r=166+height(v.z,glass.spec)
        ids=v.tri[np.all(abs((r-v.r)[v.tri]-SEAT)<.0002,axis=1)]
        return Counter(tuple(sorted(v.xyz[j].tobytes() for j in tri)) for tri in ids)
    metal=Counter()
    for i in range(0,360,10):
        key='equator.diamond'+str(i)
        assert abs(objects[key]['socketDepth']-SEAT)<1.e-6
        cap=floors(parts[key])
        assert len(cap)==4*STEPS
        metal.update(cap)
    assert len(metal)==36*4*STEPS
    assert metal==floors(glass)
    print('36 blind sockets at',SEAT,'mm.',len(metal),'matching triangles.')


def full(root,spec):
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    objects={o['pieceId']:o for o in root.children_recursive if 'pieceId' in o}
    coeff=interfaces(objects,spec)
    parts={k:Piece(o,graph,spec) for k,o in objects.items() if o['partId'] in ('equator','vernier')}
    glass,silver=(parts['equator.'+k] for k in ('face','silver'))
    profile(glass,glass.closed(),spec)
    silver.closed()
    print('Closed surfaces.',len(glass.tri),'glass,',len(silver.tri),'silver. Normal error',glass.errors.max())
    assert glass.errors.max()<.10
    depths=verify_bond(glass,silver,objects,spec)
    check_cuts(silver,objects['equator.silver'],spec)
    if spec.get('seats'):
        check_heads(objects,glass,parts)
    beds=Counter()
    for key in ['ticks']+['number'+str(i) for i in range(0,360,10)]:
        piece=parts['equator.'+key]
        piece.closed()
        beds.update(piece.beds)
    assert beds==glass.beds
    print(len(beds),'matched inlay floor polygons.')
    for i in range(0,360,10):
        pin=parts['equator.diamond'+str(i)]
        pin.closed()
        assert pin.depth.min()<0<pin.depth.max()
        assert parts['equator.number'+str(i)].errors.max()<.10
    if spec.get('register'):
        for index in (-2,11):
            mount=parts[f'vernier.bolt{index}.setting']
            mount.closed()
            assert len(mount.xyz)==192*23
    check_roll.moving(parts)
    marks=parts['equator.ticks']
    delta=(marks.angle.reshape(360,8)+26-np.arange(360)[:,None]+180)%360-180
    assert np.max(abs(delta.mean(axis=1)))<.001
    top=max(p.z.max() for k,p in parts.items() if k.startswith('vernier.'))
    bottom=min(glass.z.min(),silver.z.min())
    assert bottom-top>.3497
    print('360 divisions. Fixed plate to carriage at every turn',bottom-top,'mm along the axis.')
    print('Direct two-pass transmission at measured limits',np.exp(-2*np.outer(depths,coeff)).round(4))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',nargs='?',default=vitreous.SELECTED,
                        choices=[k for k in vitreous.TRIALS if k!='coat'])
    parser.add_argument('--section',action='store_true',help='Also check the destructive inspection cut')
    args=parser.parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m=w.materials()
    before=check.material_state(m)
    for invalid in ({'index':2.}, {'scale':'cobalt'}, {'readingDeg':50.1}, {'cut':'other'}):
        try:
            vitreous.build(m,invalid)
        except ValueError:
            continue
        raise AssertionError(invalid)
    with w.section('02 · Star glass'):
        if args.stage==vitreous.SELECTED:
            root=vitreous.build(m)
        else:
            root=vitreous.apply(study.build(m),args.stage)
    assert before==check.material_state(m)
    assert {k:root[k] for k in vitreous.DEFAULTS}==study.DEFAULTS
    objects=[o for o in root.children_recursive if o.type!='EMPTY']
    assert len(objects)==len(set(o['pieceId'] for o in objects))==574
    assert {root,*root.children_recursive}==set(bpy.data.collections['02 · Star glass'].objects)
    full(root,vitreous.TRIALS[args.stage])
    if args.section:
        from .section import show
        show(root)


if __name__=='__main__':
    main()

