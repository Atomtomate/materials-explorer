"""Paired density, surface and transmission checks in a fresh Blender process."""
import hashlib
from math import asin, degrees

import re
import bpy
import numpy as np
from library.components.test_gauge import coordinates, transformed
from scenes.trial import instrument, workshop as w
from . import study, optics
from .render import TRIALS
from .check import material_state

C = np.array(instrument.CENTER)



def support_sphere(xyz, width=1280):
    """Measure the upper half of the projected sphere, avoiding the ground foot.

    For a 2D screen direction u, the ideal projected support k on the unit
    focal plane obeys k*d - u·centreXY = radius*sqrt(1+k²). Compare with the
    support of the real mesh vertices in the very same room projection.
    """
    t = np.linspace(0,np.pi,1441)
    dirs = np.array([np.cos(t),np.sin(t)])
    offset = C - np.array(w.EYE)
    v = xyz - np.array(w.EYE)
    image = v[:,:2] / -v[:,2:]
    d,r = -offset[2],107.
    a = offset[:2] @ dirs
    ideal = (a*d+r*np.sqrt(d*d+a*a-r*r))/(d*d-r*r)
    # Prune interior points, retaining the silhouettes of all upper cuts.
    image = image[np.linalg.norm(image-offset[:2]/d,axis=1)>.078]
    edge = np.concatenate([(image @ group).max(axis=0) for group in np.array_split(dirs,40,axis=1)])
    return np.max(np.abs(ideal-edge)) * w.FOCAL * width / w.WIDTH


def support_ring(xyz, normal, radius):
    """Worst inward deviation of a lathed outer edge from its design circle."""
    n = np.asarray(normal,dtype=float)
    n /= np.linalg.norm(n)
    x = np.cross(n,[1.,0.,0.])
    x /= np.linalg.norm(x)
    ring = (xyz-C) @ np.stack((x,np.cross(n,x))).T
    v = ring[np.abs(np.linalg.norm(ring,axis=1)-radius)<.001]
    phases = np.sort(np.arctan2(v[:,1],v[:,0]))
    gap = np.diff(np.append(phases,phases[0]+2*np.pi)).max()
    return radius*(1-np.cos(gap*.5))


def paths(shell, key):
    """Check actual material output links on both sides of the wall."""
    if key in ('checkpoint','density','metal'):
        return
    for i, mat in enumerate(shell.data.materials):
        out = mat.node_tree.nodes['Material Output']
        vol = out.inputs['Volume'].links[0].from_node
        assert vol.type=='VOLUME_ABSORPTION'
        np.testing.assert_allclose(vol.inputs['Density'].default_value,optics.DENSITY,atol=.000001)
        np.testing.assert_allclose(vol.inputs['Color'].default_value,optics.TINT,atol=.000001)
        if i<3:
            glass = out.inputs['Surface'].links[0].from_node
            assert glass.type=='BSDF_GLASS'
            assert (glass.inputs['Thin Film Thickness'].default_value>0) == (i==0 and key!='refraction')
            np.testing.assert_allclose(glass.inputs['IOR'].default_value,optics.INDEX,atol=.000001)


def snapshot(m, key):
    before = material_state(m)
    with w.section('02 · Star glass'):
        study._assemble(m,None,detail=key in ('fired','rolled','glaze','finished'),**TRIALS[key])
    assert before == material_state(m)
    group = bpy.data.collections['02 · Star glass']
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    ids, geom, bindings, counts = {}, {}, {}, {}
    edges = {}
    for obj in group.objects:
        if obj.type=='EMPTY':
            continue
        label = obj['pieceId']
        ids[label] = obj['slotId'],obj['partId']
        bindings[label] = tuple(re.sub(r'\.\d{3}$','',s.material.name) for s in obj.material_slots)
        e = obj.evaluated_get(graph)
        mesh = e.to_mesh()
        try:
            xyz = transformed(coordinates(mesh).astype(float),e.matrix_world)
            tri = np.empty((len(mesh.loop_triangles),3),dtype='i')
            mesh.loop_triangles.foreach_get('vertices',tri.ravel())
            counts[label] = len(tri)
            geom[label] = hashlib.sha256(xyz.tobytes()+tri.tobytes()).digest()
            if label=='globe.shell':
                paths(obj,key)
                edges['projected glass, px'] = support_sphere(xyz)
                a,b = np.split(xyz,2)
                wall = np.linalg.norm(a-b,axis=1)
                np.testing.assert_allclose((a-C)*(102/107),b-C,atol=.00015)
                print(key,'corresponding wall samples in mm',wall.min(),wall.max())
            elif label=='equator.face':
                edges['dial chord, mm'] = support_ring(xyz,study.AXIS,166)
            elif label=='bearing.bush1':
                edges['bush chord, mm'] = support_ring(xyz,study.ARBOR,9.5)
            elif label=='bearing.cheek':
                edges['cheek chord, mm'] = support_ring(xyz-153*np.array(study.ARBOR),study.FACE,21.6)
        finally:
            e.to_mesh_clear()
    assert len(ids)==len(group.objects)-2==573
    print(key,len(ids),sum(counts.values()),'triangles',counts['globe.shell'],'glass triangles')
    bpy.data.batch_remove(ids=[*group.objects,group])
    return ids,geom,bindings,counts,edges


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = w.materials()
    data = {k:snapshot(m,k) for k in TRIALS}
    base,dense = data['checkpoint'],data['density']
    assert base[2]==dense[2], 'different finish on a density control'
    for k,item in data.items():
        assert base[0]==item[0], k
        if k in ('rolled','glaze','finished'):
            delta = {n for n in dense[0] if data['fired'][1][n]!=item[1][n]}
            print('Rolling changes',len(delta),'pieces')
            assert delta == {'equator.face','equator.recess'} | {
                'equator.'+tag+str(i) for tag in ('diamond','number') for i in range(0,360,10)} | (
                {'vernier.register','vernier.number0','vernier.number5','vernier.number10'}
                if k=='finished' else set())
            pins = {f'equator.diamond{i}' for i in range(0,360,10)}
            polish = {n for n in dense[0] if data['rolled'][1][n]!=item[1][n]}
            assert polish==(pins | {'vernier.register','vernier.number0','vernier.number5','vernier.number10'}
                            if k=='finished' else set()), polish
            changed = {n for n in dense[0] if data['fired'][2][n]!=item[2][n]}
            expected = {'equator.face','equator.recess','equator.wire','equator.top-wire',
                        'vernier.foot','vernier.carriage'}
            if k=='finished':
                expected |= pins | {'vernier.register'} | {f'equator.number{i}' for i in range(0,360,10)}
            assert changed==(set() if k=='rolled' else expected), changed
        elif k=='fired':
            delta = {n for n in dense[0] if dense[1][n]!=item[1][n]}
            print('Finishing changes',len(delta),'pieces')
            assert all(n.startswith(('equator.','vernier.','bearing.jaw','stars.')) for n in delta)
            assert len([n for n in delta if not n.startswith('stars.')])==47
        elif k!='checkpoint':
            assert item[1]==dense[1] and item[3]==dense[3], k
    changed = {k for k in dense[0] if dense[1][k]!=base[1][k]}
    assert not any(k.startswith('stars.') for k in changed)
    assert 'globe.shell' in changed and len(changed)>400
    print(len(changed),'resampled pieces')
    for edge,a in base[4].items():
        b = dense[4][edge]
        print(edge, 'old',a,'new',b)
        assert b<a
    for a,b in [('density','refraction'),('coating','opal'),('density','metal'),('opal','combined')]:
        changes = {k for k in dense[0] if data[a][2][k]!=data[b][2][k]}
        slots = {dense[0][k][0] for k in changes}
        print(a,b,len(changes),'changed bindings',sorted(slots))
        if b=='refraction':
            assert changes=={'globe.shell'}
        elif b=='opal':
            assert changes and all(k.startswith('stars.') or k=='globe.shell' for k in changes)
        elif b in ('metal','combined'):
            assert slots=={'gold','satin','brass','steel','gilt','bronze'}
    print('Normal incidence F0',((optics.INDEX-1)/(optics.INDEX+1))**2,
          'critical angle',degrees(asin(1/optics.INDEX)))
    for mm in [5,10,20]:
        print(mm,'mm homogeneous transmission',np.exp(-mm*(1-np.array(optics.TINT[:3]))*optics.DENSITY))


if __name__ == '__main__':
    main()
