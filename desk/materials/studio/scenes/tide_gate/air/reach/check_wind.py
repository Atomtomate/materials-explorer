"""Dry checks of the opt-in material, boundary and host isolation.

Run from Studio with -m cycles_device scenes/tide_gate/air/reach/check_wind.py.
"""
import json
from hashlib import sha256
from pathlib import Path
import bpy
import cycles_device
import numpy as np
from scenes.tide_gate.air import module, wind
from pathcheck import values, transmission


LIMITS = ((-66,66),(3.5,104),(.13,12))
CIRCUITS = ('Star','Pilot','Cabin','Buoys','Beam','Near','Far','Watch')


def check(state, mood, enabled, test_density=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    cycles_device.configure(s)
    s['tideMood'] = mood
    for name in CIRCUITS:
        s['tide'+name] = enabled
    s.world = bpy.data.worlds.new('Protected')
    s.camera = bpy.data.objects.new('Protected',bpy.data.cameras.new('Protected'))
    s.collection.objects.link(s.camera)
    def guard():
        return (s.camera,s.world,s.render.engine,s.cycles.device,s.render.resolution_x,
                s.render.resolution_y,s.view_settings.look,s.view_settings.exposure,
                s.cycles.samples,s.cycles.volume_bounces,tuple(s.items()),s.render.filepath)
    before = guard()
    info = wind.build(s,state)
    assert guard()==before and len(bpy.data.lights)==0
    assert info['state']==state and info['mood']==mood and info['emitters']==0
    assert info['variant']==('original' if state=='control' else 'wind')
    json.dumps(info,allow_nan=False)
    assert len(s.collection.children)==1
    group = s.collection.children[0]
    assert group.name.startswith('T1') and len(group.objects)==len(info['banks'])
    if state=='control':
        assert info['banks']==[b._asdict() for b in module._banks(True,True)]
    for o,b in zip(tuple(group.objects),info['banks'],strict=True):
        assert o.name==o.data.name==o.active_material.name=='T1 · '+b['name']
        assert o.type=='MESH' and not o.data.validate()
        assert len(o.data.polygons)==6 and all(q.normal.dot(q.center)>0 for q in o.data.polygons)
        for v in o.data.vertices:
            p = o.location+v.co
            assert all(lo<=p[k]<=hi for k,(lo,hi) in enumerate(LIMITS))
        graph = o.active_material.node_tree
        assert all(q.is_valid for q in graph.links)
        out = next(n for n in graph.nodes if n.type=='OUTPUT_MATERIAL')
        assert not out.inputs['Surface'].is_linked
        total = out.inputs['Volume'].links[0].from_node
        assert total.type=='ADD_SHADER'
        scatter,loss = (a.links[0].from_node for a in total.inputs)
        assert scatter.type=='VOLUME_SCATTER' and loss.type=='VOLUME_ABSORPTION'
        assert scatter.phase=='HENYEY_GREENSTEIN'
        assert abs(scatter.inputs['Anisotropy'].default_value-b['g'])<1.e-6
        assert tuple(scatter.inputs['Color'].default_value)==tuple(loss.inputs['Color'].default_value)
        density = scatter.inputs['Density'].links[0].from_socket
        assert density==loss.inputs['Density'].links[0].from_socket
        assert abs(density.node.inputs[1].default_value-b.get('scale',b.get('extinction')))<1.e-6
        if test_density:
            p,r = np.array(b['centre']),np.array(b['radii'])
            # Face centres, deterministic interior samples and the region
            # just outside each face. Count tiny float residue at the edge.
            axes = np.vstack((np.eye(3),-np.eye(3)))
            rng = np.random.default_rng(128)
            local = np.vstack((axes,axes*1.001,rng.uniform(-.45,.45,(200,3))))
            sigma = values(s,o.active_material,p+r*local)
            assert sigma[:6].max()<1.e-8 and sigma[6:12].max()==0
            assert sigma[12:].max()>.0001
    return info['banks']


def main():
    directory = Path(__file__).parent
    lock = json.loads((directory/'lock.json').read_text(encoding='utf-8'))
    assert sha256(Path(module.__file__).read_bytes()).hexdigest()==lock['t1']
    for state in ('field','control'):
        ref = check(state,'day',True,True)
        if state=='field':
            gate_test(bpy.context.scene)
        for mood,enabled in (('day',False),('night',True),('night',False),('dawn',True)):
            assert check(state,mood,enabled)==ref
        print(state,len(ref),'closed passive banks checked in all three moods')
    print('Public baseline digest, host settings, lamp switches, bounds and edge density verified')


def gate_test(s):
    """Verify the smooth shaft patch against its analytic density formula."""
    spec = next(b for b in wind.WIND if b.name=='Gate beam patch')
    volume = s.objects['T1 · '+spec.name]
    port = np.array([14.86,62.76,7.77])
    target = np.array([20.3,49.,1.02])
    axis = (target-port)/np.linalg.norm(target-port)
    eye = np.array([0.,-3.4,1.64])
    midpoint = port+.55*(target-port)
    sightlines = dict(light=(port+1.56*.271*axis,midpoint),view=(eye,midpoint),
            near=(eye,(34.5,123.,10.5)),far=(eye,(68.4,194.,11.5)),gate=(eye,(21.5,65.,7.4)))
    measured = transmission(s,[volume],sightlines,.01)
    for label,(a,b) in sightlines.items():
        length = np.linalg.norm(b-a)
        n = int(np.ceil(length/.001))
        p = a+((np.arange(n)+.5)/n)[:,None]*(b-a)
        q = (p-spec.centre)/spec.radii
        edge = np.maximum(0.,1-(q*q).sum(axis=1))**2
        h = (q@np.array([.30,-1.,3.])-.85)/1.45
        shape = .15+.85*np.maximum(0.,1-h**2)
        expected = float((spec.scale*edge*shape).sum()*length/n)
        assert abs(measured[label]['tau']-expected)<1.e-6
        if label in ('near','far','gate'):
            assert expected==0
        else:
            assert expected>.01
        print('Gate patch',label,'tau',round(expected,6))


if __name__=='__main__':
    main()
