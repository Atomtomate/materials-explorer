"""Blender contract test. No renders. Run from Studio via -m cycles_device."""
import json
from math import isclose, atan2
import bmesh
import bpy
import cycles_device
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from . import module as t
from .clock import mean_ns, prompt, response, stored


def aperture(s, width=1920):
    """Conservative sightline test through a dry sphere of inner radius .382 m."""
    origin = Matrix.Rotation(-t.YAW, 3, 'Z') @ (Vector((0,-3.4,1.64))-Vector(t.CENTRE))
    rotation = Matrix.Rotation(-t.YAW, 3, 'Z') @ Vector((0,18.4,.2208)).to_track_quat('-Z','Y').to_matrix()
    centre = rotation.transposed() @ -origin
    px = 32*width/36
    height = width*9//16
    cx = round(width/2-px*centre.x/centre.z)
    cy = round(height/2+px*centre.y/centre.z)
    meshes = {}
    for obj in s.objects:
        meshes[obj.name] = BVHTree.FromPolygons([v.co for v in obj.data.vertices],
                                                [list(p.vertices) for p in obj.data.polygons])
    hit = total = 0
    gem = []
    half = int(width*.16)
    for j in range(cy-half, cy+half):
        for i in range(cx-half, cx+half):
            ray = (rotation @ Vector((i+.5-width/2, height/2-j-.5, -px))).normalized()
            if origin.cross(ray).length > .382:
                continue
            assert abs(j-cy)<half-1 and abs(i-cx)<half-1
            assert 0 <= j < height and 0 <= i < width
            total += 1
            for name, mesh in meshes.items():
                if mesh.ray_cast(origin,ray)[0] is not None:
                    if name.startswith(t.PREFIX+'Wind rose'):
                        gem.append((i,j))
                    hit += 1
                    break
    bounds = [max(xs)-min(xs)+1 for xs in zip(*gem)]
    return dict(width=width,height=height,sphere=total,occupied=hit,
                freeFraction=round(1-hit/total,6),starPixels=bounds)


def emission(obj):
    strengths = []
    for m in obj.data.materials:
        for node in m.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED':
                socket = node.inputs['Emission Strength']
                assert not socket.is_linked
                strengths.append(socket.default_value)
            assert node.type in ('BSDF_PRINCIPLED', 'BSDF_DIFFUSE', 'OUTPUT_MATERIAL',
                                 'NEW_GEOMETRY', 'MIX_RGB')
    return max(strengths, default=0)


def snapshot(s):
    return (s.camera, s.world, s.compositing_node_group, s.render.engine, s.render.resolution_x,
            s.render.resolution_y, s.view_settings.view_transform, s.view_settings.exposure,
            s.cycles.samples, s.cycles.device, tuple(s.items()))


def exercise():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cycles_device.configure(bpy.context.scene)
    shape = None
    for mood, switch, state, expect in [
        ('day', True, 'field', False), ('dawn', True, 'field', True),
        ('night', True, 'field', True), ('night', False, 'field', False),
        ('dawn', False, 'field', False), ('dawn', True, 'control', False),
        ('day', False, 'control', False), ('night', True, 'control', False)
    ]:
        s = bpy.data.scenes.new('Test')
        s['tideMood'], s['tideStar'] = mood, switch
        baseline = snapshot(s)
        result = json.loads(json.dumps(t.build(s, state)))
        assert baseline == snapshot(s)
        assert result['active'] is expect
        assert len(s.objects) == result['objects'] == 5
        assert len(s.collection.children) == 1
        check = []
        for obj in s.objects:
            assert obj.type == 'MESH' and obj.name.startswith(t.PREFIX)
            assert all(m.name.startswith(t.PREFIX) for m in obj.data.materials)
            assert all(isclose(a, b, abs_tol=1e-6) for a, b in zip(obj.location, (-.98,-.25,2.025)))
            assert isclose(obj.rotation_euler.z, atan2(.98,3.15), abs_tol=1e-6)
            lit = obj.name.startswith(t.PREFIX+'Wind rose') and expect
            assert (emission(obj) > 0) == lit
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            assert all(e.is_contiguous for e in bm.edges)
            assert min(f.calc_area() for f in bm.faces) > 1e-12
            assert bm.calc_volume(signed=True) > 0
            limit = .36
            if obj.name.startswith(t.PREFIX+'Polar'):
                limit = .373
                for sign in (-1, 1):
                    assert any(v.co.x == v.co.y == 0 and abs(v.co.z-sign*limit)<1e-7 for v in bm.verts)
            if obj.name.startswith(t.PREFIX+'Wind rose'):
                limit = .1351
                assert len([v for v in bm.verts if v.co.length > .134]) == 8
                for face in bm.faces:
                    if obj.data.materials[face.material_index].name.startswith(t.PREFIX+'Table'):
                        assert face.normal.y > .99999
            assert max(v.co.length for v in bm.verts) < limit+1e-7
            check.append(tuple(tuple(v.co) for v in bm.verts))
            bm.free()
        if shape is None:
            shape = check
            info = aperture(s)
            print('Signal sightlines', json.dumps(info))
            assert info['freeFraction'] > .6
        assert shape == check
        print(mood, state, switch, 'emission', result['active'])
    assert len(bpy.data.lights) == 0
    assert round(mean_ns()) == 1149
    assert prompt(0) == stored(0) == 1 and prompt(.001) < 1e-250
    assert 0 < stored(60) < stored(5) < stored(.001) < 1
    assert response('rest') == (0,0) and response('pump') == (1,1)
    assert response('cut')[0] < 1e-250 and response('minute')[1] > .06
    print('Signal geometry, switches and time curves passed.')


if __name__ == '__main__':
    exercise()
