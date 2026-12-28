"""Fresh, independent build before the host lighting. No renders or file writes."""
import argparse
import json
from itertools import product
from math import radians
import bpy
import numpy as np
from mathutils import Vector as V

from scenes.trial import lighting,reading,workshop as w
from scenes.studies.reading_lamp import check as contract
from scenes.studies.reading_lamp.examples.fitting import switch
from . import bowl,bulb,study,turn
from .gauge import HEAD,local

TOL=.0005


def close(got,want):
    np.testing.assert_allclose(got,want,rtol=0,atol=TOL)


def options(m,study=study):
    assert json.loads(json.dumps(study.DEFAULTS,allow_nan=False))==contract.DEFAULT
    assert study.DEFAULTS is not study.fitting.DEFAULTS
    assert study.resolve({'angleDeg':.75})=={**contract.DEFAULT,'angleDeg':.75}
    all_bad=[[],False,'',0,{'power':.1},{'tilt':3},{'angleDeg':12.1},
             {'reachMm':69.9},{'shade':'oval'},{'finish':'gold'}]
    all_bad.extend({k:v} for k,v in product(study.DEFAULTS,[None,True,{},'0',[],np.nan,np.inf,-np.inf]))
    def counts():
        return tuple(len(a) for a in (bpy.data.objects,bpy.data.materials,bpy.data.meshes))
    initial=counts()
    for test in all_bad:
        try:
            study.build(m,test)
        except ValueError:
            continue
        raise AssertionError(test)
    assert counts()==initial
    print(len(all_bad),'invalid settings rejected before construction')


def clearance(obj,top):
    """Conservative inner radius over all clipped triangles up to panel top."""
    mesh=obj.data
    mesh.calc_loop_triangles()
    ids=np.empty((len(mesh.loop_triangles),3),dtype='i')
    mesh.loop_triangles.foreach_get('vertices',ids.ravel())
    v=np.empty((len(mesh.vertices),3),dtype='f')
    mesh.vertices.foreach_get('co',v.ravel())
    q=v[ids].astype(float)
    q=q[q[:,:,2].min(axis=1)<=top]
    n=q[:,:,:2].mean(1)
    n/=np.linalg.norm(n,axis=1)[:,None]
    r=np.einsum('ijk,ik->ij',q[:,:,:2],n)
    h=q[:,:,2]
    under=h<=top
    cross=under!=np.roll(under,1,1)
    t=(top-h[cross])/(np.roll(h,1,1)[cross]-h[cross])
    edge=r[cross]+t*(np.roll(r,1,1)[cross]-r[cross])
    return float(min(r[under].min(),edge.min(initial=np.inf)))


def panel(parts,area):
    ref=parts['shade'].matrix_world.inverted()
    data=area.data
    close([data.size,data.size_y],[52,52])
    corners=np.array([ref@area.matrix_world@V((a*data.size/2,b*data.size_y/2,0))
                      for a,b in product([-1,1],repeat=2)])
    top=corners[:,2].max()
    radius=np.linalg.norm(corners[:,:2],axis=1).max()
    for key in ('shade','shade.liner'):
        if key not in parts:
            continue
        close(parts[key].matrix_world,parts['shade'].matrix_world)
        clear=clearance(parts[key],top)
        print(key,'radius at or below',round(float(top),4),'>=',round(clear,4),
              'panel corner',round(float(radius),4),'reserve >=',round(clear-radius,4),'mm')
        assert clear-radius>2.65
    for key in ('bulb','globe.neck','globe.envelope','globe.keeper'):
        if key in parts:
            gap=local(parts[key],area.matrix_world.inverted())[:,2].min()
            print(key,'minimum distance to panel plane',round(float(gap),4),'mm')
            assert gap>2


def contacts(parts):
    """Positive overlap in the bearing plane and zero axial separation."""
    a=parts['bulb'].matrix_world.inverted()
    n=parts['shade'].matrix_world.inverted()
    def zone(key,H,ref,expected):
        p=local(parts[key],ref)
        r=np.linalg.norm(p[np.abs(p[:,2]-H)<TOL,:2],axis=1)
        close([r.min(),r.max()],expected)
    zone('bulb',bulb.SEAT,a,(5.86,5.86))
    zone('globe.neck',bulb.SEAT,a,(13.43,13.43))
    zone('globe.envelope',bulb.SEAT,a,(10.32,10.84))
    zone('globe.keeper',bulb.SEAT,a,(12.965,13.39))
    zone('globe.envelope',-3.34,a,(12.45,12.775))
    zone('globe.keeper',-3.34,a,(12.525,12.965))
    zone('globe.neck',23.4,n,(7.67,7.67))
    zone('socket',23.4,n,(8.85,8.85))
    if 'shade.liner' in parts:
        zone('shade.liner',33.85,n,(10.16,14))
        zone('shade.liner',33.85-bowl.THICKNESS,n,(10.16,14))
        zone('socket.nut',33.85-bowl.THICKNESS,n,(10.02,13.50))
        zone('shade',33.85,n,(10.15,14.05))
    print('Emitter, glass, rim and socket seated. Rim bears on 0.250 mm of glass lip.')


def movement(s,root,area,parts,study=study):
    joint,=[o for o in root.children_recursive if o.get('jointId')=='arm']
    for k in HEAD:
        if k in parts:
            assert parts[k].parent==joint,k
    assert area.parent is None and root['angleDeg']==0
    neutral=area.matrix_world.copy()
    power=area.data.energy
    results=set()
    head={k:parts[k].matrix_world.copy() for k in HEAD if k in parts}
    for requested in (0,-12,-14,12,14,0):
        joint.rotation_euler.z=radians(requested)
        for _ in range(2):
            study.aim_light(root,area)
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        angle=max(-12,min(requested,12))
        pose=contract.rotation(angle)
        panel=area.evaluated_get(graph).matrix_world
        close(panel,pose@neutral)
        assert area.data.energy==power
        for key,base in head.items():
            close(parts[key].evaluated_get(graph).matrix_world,pose@base)
        direction=panel.to_3x3()@V((0,0,-1))
        ok,hit,normal,_,obj,_=s.ray_cast(graph,panel.translation,direction)
        assert ok and obj.name in {'Sheet','Sheet.001'} and normal.dot(direction)<0,(requested,obj)
        results.add(obj.name)
        print(requested,'clamped to',angle,'first hit',obj.name,[round(t,4) for t in hit])
    assert len(results)==2


def run(shape=None,study=study):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    m=w.materials()
    m['bulb']=w.emittance('Reading light',(1,.41,.105),0)
    options(m,study)
    with w.section('03 · Writing table'):
        reading.table(m)
        reading.cup(m)
        previous=contract.shader_state(m)
        root=study.build(m) if not shape else study.build(m,{'shade':shape})
        assert previous==contract.shader_state(m)
    with w.section('04 · Atlas'):
        reading.atlas(m)
    bpy.context.view_layer.update()
    p=turn.parts(root)
    assert len(p)==len([o for o in root.children_recursive if o.get('partId')])
    assert all(o.get('slotId') for o in p.values())
    assert root['componentId']=='nocturne.reading-lamp@1' and p['foot'].name=='Lamp foot'
    contract.optical(p,0)
    foot=contract.points(p['foot'])
    close(foot[:,1].min(),0)
    outside=np.linalg.norm((foot-np.asarray(contract.FOOT))[:,[0,2]],axis=1).max()
    gap=(reading.TEA-contract.FOOT).length-outside-53
    assert gap>22.7
    print('Foot to saucer gap',round(float(gap),4),'mm')
    for k in HEAD:
        if k in p:
            contract.closed(p[k])
    assert p['bulb'].active_material is not None
    for key,id_ in [('bulb','bulb'),('shade','lining')]:
        assert any(p[key].data.materials[t.material_index]==m[id_] for t in p[key].data.polygons)
    print(len(p),'unique parts. Controls and shared materials verified.')
    contacts(p)
    job=switch.job('on')
    lighting.build(m,{'rig':job,'width':1664})
    bpy.context.view_layer.update()
    area=s.objects['Reading lamp']
    panel(p,area)
    movement(s,root,area,p,study)
    for slot,gain in [('bulb',1),('lining',.118)]:
        actual=m[slot].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value
        close(actual,gain*job['reading']['emission'])
    assert area.data.energy==job['reading']['power']
    print('OK',shape or 'default',job['reading']['emission'],area.data.energy)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--shape',choices=('bell','dome','cone'))
    run(parser.parse_args().shape)
