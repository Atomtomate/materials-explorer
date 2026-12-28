"""Ensure the saved comparison, the fresh drop-in and a second invocation agree.

A dry run on the bench. No Cycles render, no scene file, no room edits.
"""
from argparse import Namespace
import hashlib
import bpy
import numpy as np
from scenes.studies.reading_lamp import check as contract
from . import study,trial,render


def data_digest(obj):
    """Include UV, material assignment, smoothing and evaluated vertices."""
    m=obj.to_mesh()
    try:
        h=hashlib.sha256()
        def field(items,key,dtype,n=1):
            x=np.empty(len(items)*n,dtype=dtype)
            items.foreach_get(key,x)
            h.update(x.tobytes())
        field(m.vertices,'co','f',3)
        field(m.loops,'vertex_index','i')
        field(m.polygons,'loop_total','i')
        field(m.polygons,'material_index','i')
        field(m.polygons,'use_smooth',bool)
        field(m.edges,'use_edge_sharp',bool)
        for uv in m.uv_layers:
            field(uv.data,'uv','f',2)
        return h.hexdigest()
    finally:
        obj.to_mesh_clear()


def appearance(m):
    """Compare shader values independent of Blender's automatic .001 suffix."""
    def value(v):
        return tuple(v) if hasattr(v,'__len__') and not isinstance(v,str) else v
    def node(n):
        flags=tuple((f,getattr(n,f)) for f in ('operation','use_clamp','blend_type',
              'uv_map','axis','direction_type','distribution','fresnel_type','invert',
              'noise_dimensions','normalize') if hasattr(n,f))
        fields=tuple((x.identifier,value(x.default_value))
                     for x in n.inputs if hasattr(x,'default_value'))
        return (n.name,n.type,fields,flags)
    t=m.node_tree
    nodes=tuple(node(n) for n in t.nodes)
    wires=tuple(sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)
                        for l in t.links))
    drivers=[]
    if t.animation_data:
        for f in t.animation_data.drivers:
            for v in f.driver.variables:
                target=v.targets[0]
                drivers.append((f.data_path,f.driver.type,v.type,target.id.as_pointer(),target.data_path))
    return hashlib.sha256(repr((nodes,wires,drivers,m.cycles.emission_sampling)).encode()).hexdigest()


def stamp(root):
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    memo={}
    parts={}
    for p in root.children_recursive:
        if 'partId' not in p:
            continue
        ev=p.evaluated_get(deps)
        stock=[]
        for slot in p.material_slots:
            mat=slot.material
            if mat not in memo:
                memo[mat]=appearance(mat)
            stock.append(memo[mat])
        pose=tuple(tuple(r) for r in ev.matrix_world)
        parts[p['partId']]=p['slotId'],pose,data_digest(ev),stock
    assert len(parts)==72
    return parts


def equal(left,right):
    assert set(left)==set(right)
    different=[]
    for part in left:
        for k,key in enumerate(('slot','pose','evaluated geometry','shading')):
            if left[part][k]!=right[part][k]:
                different.append((part,key))
    assert not different,different


def check():
    stage=render.Stage()
    opts=Namespace(settings=study.DEFAULTS,samples=28,threads=1)
    def enter(tag):
        scene,root=stage.prepare('hem',512,opts)
        trial.apply(root,tag)
        print('Bench test',tag,flush=True)
        return root
    r=enter('release')
    initial=stamp(r)
    p={o['partId']:o for o in r.children_recursive if o.get('partId')}
    m={'bulb':p['bulb'].active_material}
    coat,=[s.material for s in p['shade'].material_slots if 'Cream vitreous' in s.material.name]
    m['lining']=coat.node_tree.animation_data.drivers[0].driver.variables[0].targets[0].id
    baseline=contract.shader_state(m)
    for control in ('proposal','foilfit','glassfit','revised'):
        enter(control)
        assert contract.shader_state(m)==baseline
    equal(initial,stamp(enter('release')))
    recorded=stamp(enter('revised'))
    print('Previous trials restore all 72 original part records')
    guard=bpy.data.materials.new('Lamp · unattached calibration')
    pools=(bpy.data.meshes,bpy.data.curves,bpy.data.materials)
    existing={b for pool in pools for b in pool}
    fresh=study.build(m)
    equal(recorded,stamp(fresh))
    assert contract.shader_state(m)==baseline
    assert guard in set(bpy.data.materials) and not guard.users
    leftovers=[o.name for ids in pools for o in ids if o not in existing and not o.users]
    assert not leftovers,leftovers
    print('Default drop-in reproduces the saved fitting after the trial sequence')
    assert all(p.parent==fresh or p.parent.parent==fresh for p in fresh.children_recursive if p.get('partId'))
    second=study.build(m,dict(study.DEFAULTS))
    equal(recorded,stamp(second))
    equal(recorded,stamp(fresh))
    assert contract.shader_state(m)==baseline
    print('Repeat with complete settings, part poses, evaluated geometry, shader graphs, shared bindings and orphan guards passed')

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    check()
