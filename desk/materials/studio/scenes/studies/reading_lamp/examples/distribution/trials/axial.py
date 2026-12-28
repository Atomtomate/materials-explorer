"""One post-lighting, source-only power control for a private Dressed scene."""
from hashlib import sha256
from math import fsum
import bpy
import numpy as np
from scenes.studies.reading_lamp.examples.reflector import hostcheck, verify
from scenes.studies.reading_lamp.examples.reflector.parts import pilot, turn

CHOICE = 'axial'


def areas(obj, reference):
    """Measure this mesh without ever assigning its lateral faces to the source."""
    mesh = obj.to_mesh()
    try:
        mesh.calc_loop_triangles()
        a = verify.array
        xyz = a(mesh.vertices, 'co', 'f', 3).astype('d').reshape(-1, 3)
        idx = a(mesh.polygons, 'material_index', 'i')
        assert sha256(idx.astype('<i4').tobytes()).hexdigest() == reference['indicesSHA256']
        assert np.count_nonzero(idx == 0) == 289
        ring = np.isclose(np.hypot(*xyz[:, :2].T), 8.971, atol=1e-5, rtol=0)
        low, high = (ring & np.isclose(xyz[:, 2], z, atol=1e-5, rtol=0) for z in (-3.57, -.25))
        assert low.sum() == high.sum() == 288
        strip = [p.index for p in mesh.polygons if p.loop_total == 4 and
                 low[list(p.vertices)].sum() == high[list(p.vertices)].sum() == 2]
        assert len(strip) == 288 and np.all(idx[strip] == 1)
        lateral_indices = idx.copy()
        lateral_indices[strip] = 0
        assert sha256(lateral_indices.astype('<i4').tobytes()).hexdigest() == reference['newIndicesSHA256']
        cap, = (p.index for p in mesh.polygons if p.loop_total == 288 and idx[p.index] == 0)
        triangles = a(mesh.loop_triangles, 'vertices', 'i', 3).reshape(-1, 3)
        faces = a(mesh.loop_triangles, 'polygon_index', 'i')
        u, v, w = xyz[triangles].transpose(1, 0, 2)
        area = np.bincount(faces, weights=np.linalg.norm(np.cross(v-u, w-u), axis=1)/2)
        original = fsum(area[idx == 0])
        result = dict(cap=float(area[cap]), bevel=float(original-area[cap]), original=original,
                      side=fsum(area[strip]), total=fsum(area[lateral_indices == 0]))
        assert result == reference['areaMm2'], result
        return result
    finally:
        obj.to_mesh_clear()


def strength(material):
    output = material.node_tree.nodes['Material Output']
    link, = output.inputs['Surface'].links
    bs = link.from_node
    assert bs.type == 'BSDF_PRINCIPLED'
    socket = bs.inputs['Emission Strength']
    assert not socket.is_linked and not material.node_tree.animation_data
    return socket


def apply(scene, root, before, reference):
    parts = turn.parts(root)
    assert len(parts) == 75
    bulb = parts['bulb']
    assert bulb.data.users == 1 and bulb.material_slots[0].link == 'DATA'
    original = bulb.data.materials[0]
    assert original == bulb.active_material and strength(original).default_value == 18
    assert original.cycles.emission_sampling == 'NONE'
    graph = bpy.context.evaluated_depsgraph_get()
    measured = areas(bulb.evaluated_get(graph), reference)
    factor = measured['total'] / measured['original']
    target = 18 * factor

    # Lighting already ran. Clone only the bulb surface. Do not write to the
    # host's material, room model, lining, opal, lamp panel or drivers.
    source = original.copy()
    assert source.node_tree != original.node_tree
    bulb.data.materials[0] = source
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    assert hostcheck.shader(source, graph) == before[4]['bulb'][0]
    strength(source).default_value = target
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    assert source.users == 1 and strength(original).default_value == 18
    assert source.cycles.emission_sampling == original.cycles.emission_sampling
    core = bulb.evaluated_get(graph)
    actual = strength(core.material_slots[0].material).default_value
    assert actual == float(np.float32(target))
    assert areas(core, reference) == measured
    lateral = measured['total'] * 18
    axial = measured['original'] * actual
    error = axial/lateral - 1
    assert abs(error) < 6e-8

    # The unmodified production audit insists on 18. It has already passed
    # on Dressed. Re-evaluate the exact parts, shaders, lamp and ray here.
    assert pilot.rig.snapshot(scene) == before[0]
    assert pilot.rig.central_ray(scene) == before[2]
    assert before[1]['values'] == {'bulb': 18, 'shade': 2.124}
    assert scene.objects['Reading lamp'].data.energy == before[1]['panel'] == 515000
    shaders = {}
    for key, part in parts.items():
        assert verify.fingerprint(part, graph) == before[3][key], key
        shaders[key] = [hostcheck.shader(slot.material, graph) for slot in part.material_slots]
    assert sum(map(len, shaders.values())) == 138
    assert {k: len(v) for k, v in shaders.items()} == {k: len(v) for k, v in before[4].items()}
    assert [(k, i) for k, slots in shaders.items() for i, h in enumerate(slots)
            if h != before[4][k][i]] == [('bulb', 0)]
    audit = dict(areaMm2=measured, factor=factor, requested=target, actual=actual,
                 lateralProxy=lateral, axialProxy=axial, relativeError=error,
                 sourceBefore=before[4]['bulb'][0], sourceAfter=shaders['bulb'][0])
    return shaders, audit
