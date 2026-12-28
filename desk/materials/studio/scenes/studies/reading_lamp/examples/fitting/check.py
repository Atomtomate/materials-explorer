"""Stand-alone geometry, alignment and control checks for the revised lamp."""
import argparse
from unittest.mock import patch
import bpy
import numpy as np
from library.components.host_qa import bvh
from .hardware import coordinates
from scenes.studies.reading_lamp import check as contract
from scenes.studies.reading_lamp import check_detail
from scenes.trial import workshop as w
from . import fit,study
from .hardware import SLEEVES
from mathutils import Vector


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return dict(bulb=w.emittance('Reading light',(1,.41,.105),0),
                lining=w.emittance('Milk glass',(1,.46,.106),0))


def shoulder_check(parts,graph):
    """Test depth, solid shank, stop planes and the small step into the plate."""
    for sign,side in ((1,'left'),(-1,'right')):
        key='pivot.'+side
        lug=parts[key].evaluated_get(graph)
        washer=parts[key+'.bolt.seat'].evaluated_get(graph)
        x=coordinates(lug.data).astype(float)
        local=lug.matrix_world.inverted() @ washer.matrix_world
        center=np.array(local.translation)
        r=np.linalg.norm(x[:,:2]-center[:2],axis=1)
        t=np.deg2rad(17*sign)
        gap=x[:,:2] @ (np.array((np.cos(t),np.sin(t)))*sign)
        np.testing.assert_allclose(gap.max(),0,atol=.0002)
        assert np.count_nonzero(np.abs(gap)<.0002)>15
        f=coordinates(washer.data).astype(float)
        a=np.linalg.norm(f[:,:2],axis=1)
        np.testing.assert_allclose([r.min(),center[2],a.min(),a.max()],
                                   [1.055,11.50,.94,1.795],atol=.0001)
        # Sample only the annular bearing, away from its corner radii.
        axial=np.array(local.to_3x3()@Vector((0,0,1)))
        np.testing.assert_allclose(axial,[0,0,1],atol=.0001)
        land=(r>1.099)&(r<1.102)
        assert land.any()
        plane=x[land,2].min()
        shank=f[a>1.6,2].min()+center[2]
        np.testing.assert_allclose([plane,shank],[11.16,11.16],atol=.0001)
        # Contact at the base of the plate, no open gap or unintended
        # volume crossing the cylinder above this plane.
        radius=np.linalg.norm(x[:,:2],axis=1)
        plate=coordinates(parts['pivot.plate'].evaluated_get(graph).data)
        base=plate[:,2].min()
        bound=np.linalg.norm(plate[:,:2],axis=1).max()
        assert radius[x[:,2]>base+.001].min()>bound
        assert np.any((np.abs(x[:,2]-base)<.001)&(radius<bound-.35))
        assert radius.min()>10.52 and x[:,2].min()>6.90
        print(side,'stop contact, shoulder at',round(plane,4),
              'radial shank clearance 0.040 mm, seat clearance 0.055 mm')


def selected_die():
    kind,=set(study.CHOICE.split('-'))&{'die','middle','proud'}
    return kind


def chasing(parts,kind):
    """Verify every perimeter point, exposed facet and each contact with
    the actual divided cone. Count punched dots and lifted lozenges separately.
    """
    metal=parts['shade.chasing']
    glass=parts['shade']
    assert metal.matrix_world==glass.matrix_world
    tree,xyz,faces=check_detail.geometry(metal.data)
    shell,skirt,_=check_detail.geometry(glass.data)
    islands=check_detail.islands(metal.data,xyz,faces)
    assert len(islands)==96 and not tree.overlap(tree)
    z=xyz[:,2]
    r=np.linalg.norm(xyz[:,:2],axis=1)
    rise=r-51+.25*z-.255*(1-((z+1.6)/3.21)**2)
    burial=[]
    outer=[]
    for (x,y,h),radial,offset in zip(xyz,r,rise):
        direction=Vector((x/radial,y/radial,0))
        d=shell.ray_cast(Vector((x,y,h))+direction,-direction,2)[3]
        assert d is not None
        if offset<0:
            burial.append(1-d)
        else:
            outer.append(d-1)
    rolled=len(xyz)==2336*24
    assert len(burial)==(5856 if rolled else 1728) and min(burial)>.04 and max(burial)<.056
    peak={'die':.226,'middle':.268,'proud':.310}[kind]
    assert min(outer)>.027 and peak-.001<max(outer)<peak+.004
    stamps=rise.reshape(24,-1)
    columns=[896,1038,1180,2334] if rolled else [128,149,170,411]
    np.testing.assert_allclose(stamps[:,columns],
            np.tile([peak,.179,.179,.074 if rolled else .062],(24,1)),atol=.00002)
    print('96 closed gilt pieces,',len(burial),'seated vertices, using evaluated radial depth')
    print('Burial mm',round(min(burial),5),round(max(burial),5),
          'exposed mm',round(min(outer),5),round(max(outer),5))
    # A roll on the outer face must not pinch the return underneath it.
    # Test the 25 actual stations across its meridian against the inside.
    sections=skirt.reshape(-1,576,3)
    i,=np.nonzero(np.isclose(sections[:,0,2],2.35))[0]
    j,=np.nonzero(np.isclose(sections[:,0,2],1.84))[0]
    outside=sections[i:i+25,0][:,[0,2]]
    np.testing.assert_allclose(outside[[0,-1],1],[2.35,4],atol=.0001)
    inside=sections[j-28:j+2,0][:,[0,2]]
    u=inside[1:]-inside[:-1]
    w=outside[:,None,:]-inside[:-1]
    t=np.clip((w*u).sum(-1)/(u*u).sum(-1),0,1)
    clearance=np.linalg.norm(w-u*t[:,:,None],axis=-1).min(-1)
    print('Swage, shortest section distance to return mm',round(clearance.min(),5),
          round(clearance.max(),5))
    assert clearance.min()>.6


def poise_check(parts):
    from .poise import MARKS
    shaft=parts['balance.rod']
    bar,xyz,_=check_detail.geometry(shaft.data)
    tr=shaft.matrix_world.inverted()
    front=tr.to_3x3()@Vector((0,0,1))
    front.z=0
    front.normalize()
    def radius(h):
        x=front*5+Vector((0,0,h))
        return 5-bar.ray_cast(x,-front,2)[3]
    lock=parts['balance.lock']
    shoulder=(tr@lock.matrix_world).translation.z
    marks=[]
    for k in MARKS:
        z=k-22
        depth=radius(z+.38)-radius(z)
        assert abs(depth-.088)<.0002,(k,depth)
        marks.append(round(depth,5))
    np.testing.assert_allclose(shoulder,76,atol=.0002)
    np.testing.assert_allclose(coordinates(lock.data)[:,2].min(),-22,atol=.0002)
    assert 3.499<np.linalg.norm(xyz[xyz[:,2]>=47,:2],axis=1).max()<3.50005
    print('Seven centred V cuts at 70–82 mm, depth',marks)


def press_check(parts,graph):
    x=parts['switch.bezel']
    y=parts['foot.inset']
    t=y.matrix_world.inverted() @ x.matrix_world
    assert abs(t.translation.z-19.5)<.0002
    def radii(id):
        return np.linalg.norm(coordinates(parts[id].data)[:,:2],axis=1)
    radius=np.linalg.norm(t.translation.xy)
    bezel=radii('switch.bezel')
    r0=radius-bezel.max()-radii('foot.inset').max()
    r1=radii('foot.fillet').min()-radius-bezel.max()
    assert min(r0,r1)>.145 and bezel.min()-radii('switch.button').max()>.125,(r0,r1)
    assert not bvh(y.evaluated_get(graph)).overlap(bvh(x.evaluated_get(graph)))
    for i in range(4):
        eye=f'foot.eye.{i}'
        cup=f'foot.screw.{i}.seat'
        t=parts[eye].matrix_world.inverted() @ parts[cup].matrix_world
        contract.near(t.translation.z+coordinates(parts[cup].data)[:,2].min(),0)
        contract.near(radii(eye).min()-radii(cup).max(),.025)
    if 'skirt' in study.CHOICE.split('-'):
        wire=coordinates(parts['foot.line'].data).reshape(-1,384,3)
        f=coordinates(parts['foot'].data).reshape(-1,384,3)
        np.testing.assert_allclose(wire[-2:,0,2],[7.18,6.45],atol=.00001)
        radius=np.linalg.norm(wire[-1,:,:2],axis=1)
        np.testing.assert_allclose(radius,49.72,atol=.00001)
        z=f[:,0,2]
        r=np.linalg.norm(f[:,:,:2],axis=2)
        zone=(z>=6.45)&(z<=7.18)
        edges=np.interp([6.45,7.18],z,r[:,0])
        assert edges.max()<49.71 and np.max(r[zone]-radius)<.00001
        seat=z[(np.abs(r[:,0]-radius[0])<.00001)&zone]
        np.testing.assert_allclose([seat.min(),seat.max()],[6.64,6.99],atol=.00001)
        print('Skirt strip in contact across 0.35 mm, with both edges clear')
    print('Inset to bezel',round(float(r0),5),'bezel to fillet',round(float(r1),5),
          'mm minimum radial margins. Four screw seats on the deck.')


def plated_field(parts):
    """Make sure the chosen blue is actually the one feeding Cycles."""
    sheet=parts['shade']
    choice=set(study.CHOICE.split('-'))
    brass,=[m for m in sheet.data.materials if 'Worked sheet' in m.name]
    principal=brass.node_tree.nodes['Material Output'].inputs['Surface'].links[0].from_node
    assert principal.type=='BSDF_PRINCIPLED'
    metal=principal.inputs
    for socket in ('Normal','Coat Normal','Base Color','Metallic','Anisotropic',
                   'Roughness','Coat Roughness','Coat Weight'):
        assert metal[socket].is_linked,socket
    t=metal['Tangent'].links[0].from_node
    assert (t.direction_type,t.axis)==('RADIAL','Z')
    rotation=metal['Anisotropic Rotation']
    assert not rotation.is_linked and abs(rotation.default_value-.25)<.00001
    assert not metal['Coat Tint'].is_linked
    np.testing.assert_allclose(metal['Coat Tint'].default_value[:3],(.991,.889,.671),atol=.00001)
    assert abs(metal['Coat IOR'].default_value-1.49)<.00001
    assert metal['Normal'].links[0].from_node!=metal['Coat Normal'].links[0].from_node
    print('Sheet, radial tangent, independent microfacet normals and 1.49 amber coat')
    reflective=[m for m in sheet.data.materials if 'Silver under cobalt' in m.name]
    volumetric=bool(choice & {'bath','flint'})
    if volumetric or choice & {'path','foil'}:
        foil,=reflective
        out=foil.node_tree.nodes['Material Output']
        support=out.inputs['Surface'].links[0].from_node
        assert support.type=='BSDF_PRINCIPLED'
        assert support.inputs['Metallic'].default_value==1
        assert support.inputs['Normal'].links[0].from_node.type=='BUMP'
    else:
        assert not reflective
    if volumetric:
        body,=[m for m in sheet.data.materials if 'clear surface and body' in m.name]
        out=body.node_tree.nodes['Material Output']
        glass=out.inputs['Surface'].links[0].from_node
        assert glass.type=='BSDF_GLASS'
        assert not glass.inputs['Color'].is_linked
        np.testing.assert_allclose(glass.inputs['Color'].default_value[:3],(1,1,1))
        assert glass.inputs['Normal'].is_linked and glass.inputs['Roughness'].is_linked
        medium=out.inputs['Volume'].links[0].from_node
        assert medium.type=='VOLUME_ABSORPTION'
        coeff=medium.inputs['Density'].default_value*(1-np.array(medium.inputs['Color'].default_value[:3]))
        assert coeff[0]>coeff[1]>coeff[2]>0
        print('Refracting neutral interface, RGB absorption per mm',np.round(coeff,5))
    for k in ('pivot.screw','pivot.left.bolt','pivot.right.bolt'):
        mat=parts[k].active_material
        bs=mat.node_tree.nodes['Principled BSDF']
        assert bs.inputs['Normal'].is_linked
        assert bs.inputs['Roughness'].is_linked
    print('Backing count',len(reflective),'steel normals and roughness connected')


def foil_check(kind):
    from . import laminate
    from mathutils.bvhtree import BVHTree
    root=study.build(setup())
    parts={p['partId']:p for p in root.children_recursive if p.get('partId')}
    if kind!=selected_die():
        from . import die
        die.strikes(parts,kind)
    original=parts['shade'].data
    if not any('Silver under cobalt' in s.name for s in original.materials):
        laminate.band(parts)
    bpy.context.view_layer.update()
    obj=parts['shade'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    contract.closed(obj)
    shell,xyz,tris=check_detail.geometry(obj.data)
    assert not shell.overlap(shell)
    split=len(xyz)-74*576
    ids=tris[tris[:,0]>=split]-split
    assert ids.min()==0 and ids.max()==len(xyz)-split-1
    foil=BVHTree.FromPolygons(xyz[split:].tolist(),ids.tolist(),all_triangles=True)
    stamps,_,_=check_detail.geometry(parts['shade.chasing'].data)
    assert not foil.overlap(stamps)
    layer=xyz[split:].reshape(74,576,3)
    body=xyz[:split].reshape(-1,576,3)
    ray=Vector((-1,0,0))
    separation=[]
    for r,_,h in layer[:37,0]:
        separation.append(1-shell.ray_cast((r+1,0,h),ray,2)[3])
    assert min(separation)>.090 and max(separation)<.34
    print('Closed carrier. No self-crossing or stamp intersections.')
    print('Radial separation at 37 stations',round(min(separation),5),
          round(max(separation),5),'mm')
    contract.closed(parts['shade.chasing'].evaluated_get(bpy.context.evaluated_depsgraph_get()))
    chasing(parts,kind)


def audit():
    m=setup()
    old=contract.shader_state(m)
    root=study.build(m)
    bpy.context.view_layer.update()
    assert old==contract.shader_state(m)
    graph=bpy.context.evaluated_depsgraph_get()
    parts={p['partId']:p for p in root.children_recursive if p.get('partId')}
    assert len(parts)==72
    for part in ('foot','foot.stars','pivot.index','pivot.zero','switch.button',
                 'pivot.ends','pivot.scale','stem.gland','stem.grip','socket',
                 'pivot.left','pivot.right','pivot.left.bolt.seat','pivot.right.bolt.seat',
                 'foot.inset','foot.screw.0.seat','balance.rod','shade','shade.chasing',*SLEEVES):
        item=parts[part].evaluated_get(graph)
        contract.closed(item)
        tree=bvh(item)
        assert not tree.overlap(tree),part
        print('Closed without self-overlap',part)
    contract.verify_reflector(m,parts,18)
    plated_field(parts)
    shoulder_check(parts,graph)
    contract.small_caps(parts)
    chasing(parts,selected_die())
    poise_check(parts)
    press_check(parts,graph)
    from . import bearings,balance
    bearings.grain(parts)
    bearings.bushing(parts)
    if 'hood' in study.CHOICE.split('-'):
        bearings.cover(parts,True)
    if {'domed','fluted'} & set(study.CHOICE.split('-')):
        balance.inspect(parts,'fluted' in study.CHOICE.split('-'))
    a=parts['shade']
    assert m['lining'] in list(a.data.materials) and parts['bulb'].active_material==m['bulb']
    raw=list(a.data.materials).index(m['lining'])
    seats=[p.center.length for p in a.data.polygons if p.material_index==raw]
    assert len(seats)>500
    print(len(seats),'faces on the original lining contact')
    foot=coordinates(parts['foot'].data).reshape(-1,384,3)[:,0]
    assert np.all(np.diff(foot[:,2])>-.0002) and foot[:,0].max()<=52.00001
    print('Pedestal profile',len(foot),'stations.')
    for name in ('pivot.zero','pivot.index','foot.stars','switch.button'):
        xyz=coordinates(parts[name].data)
        print(name,'axial extents',np.round([xyz[:,2].min(),xyz[:,2].max()],5))
    assert min(fit.crank(parts,'Revised'))>0
    count,tri=0,0
    for p in parts.values():
        e=p.evaluated_get(graph)
        data=e.to_mesh()
        count+=len(data.vertices)
        tri+=len(data.loop_triangles)
        e.to_mesh_clear()
    print('REVISED',len(parts),'pieces',count,'vertices',tri,'triangles')


def matrix():
    """Check all nine body / finish combinations with asymmetric poses.

    Each uses a fresh file. The shader comparison omits the two animated
    dimmer targets because Blender assigns them new addresses at load.
    Verify their bindings separately at three actual emission levels.
    """
    from . import replay
    shapes={}
    finishes={}
    identifiers=None
    die=None
    for i,form in enumerate(('bell','dome','cone')):
        for j,finish in enumerate(('brass','ink','jade')):
            reach=(70,75.625,82)[(2*i+j)%3]
            angle=(-12,3.25,12)[(i+j)%3]
            settings=dict(shade=form,finish=finish,angleDeg=angle,reachMm=reach)
            original=settings.copy()
            m=setup()
            reference=contract.shader_state(m)
            root=study.build(m,settings)
            bpy.context.view_layer.update()
            assert settings==original=={k:root[k] for k in study.DEFAULTS}
            assert contract.shader_state(m)==reference
            parts={p['partId']:p for p in root.children_recursive if p.get('partId')}
            assert len(parts)==72
            keys={k:o['slotId'] for k,o in parts.items()}
            if identifiers is None:
                identifiers=keys
            assert identifiers==keys
            contract.optical(parts,angle)
            graph=bpy.context.evaluated_depsgraph_get()
            sheet=parts['shade'].evaluated_get(graph)
            body=replay.data_digest(sheet)
            assert shapes.setdefault(form,body)==body
            surface=tuple(replay.appearance(slot.material) for slot in parts['shade'].material_slots
                          if not slot.material.node_tree.animation_data)
            assert finishes.setdefault(finish,surface)==surface
            stamp=replay.data_digest(parts['shade.chasing'].evaluated_get(graph))
            if die is None:
                die=stamp
            assert die==stamp
            if j==0:
                contract.closed(sheet)
                tree=bvh(sheet)
                assert not tree.overlap(tree)
                chasing(parts,selected_die())
            contract.verify_reflector(m,parts,18)
            print(form,finish,reach,angle,body[:10],len(surface),'static materials')
    assert len(set(shapes.values()))==len(set(finishes.values()))==3
    print('Nine combinations, three distinct shapes and finishes, one invariant die')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract',action='store_true',help='Rerun the previous lamp tests against this builder')
    parser.add_argument('--matrix',action='store_true',help='Check all three finishes on all three shade bodies')
    parser.add_argument('--foil',action='store_true',help='Check the alternative underlay')
    dies=parser.add_mutually_exclusive_group()
    for key,height in [('die',.226),('middle',.268),('proud',.310)]:
        dies.add_argument('--'+key,action='store_const',const=key,dest='stamp',
                          help=f'Check the {height:.3f} mm strike')
    args=parser.parse_args()
    if not __debug__:
        raise RuntimeError('Assertions required')
    if args.foil or args.stamp:
        foil_check(args.stamp or selected_die())
    elif args.matrix:
        matrix()
    elif args.contract:
        # Inject the new subject into the isolated test fixture only. Room
        # construction and the previous study remain untouched on disk and in memory.
        with patch.object(contract,'study',study):
            contract.main()
    else:
        audit()
if __name__=='__main__':
    main()
