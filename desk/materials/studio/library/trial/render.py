"""Independent Cycles context shots for Station 3A. No generated backdrop is loaded.

Run from the Studio via composer/scene-trial.cjs. The editor camera and its
locked document stay attached to the assembly. A second camera frames the scene.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

from library.components.host_qa import bvh
from library.environments import rig
from library.scenes.worker import frame
from library.station import worker
from library.station.test_station import check_seats, check_optic

# Panel coordinates are millimetres. This viewpoint is wider than the master,
# uses the same optical axis and stays identical across all context shots.
SPAN = 286
DISTANCE = 500
TOLERANCE = .005


def record_panel(root, slate):
    graph = bpy.context.evaluated_depsgraph_get()
    signature = sha256()
    vertices = 0
    pieces = 0
    for part in sorted(root.children_recursive, key=lambda ob: ob.name):
        if part == slate or part.type not in {'MESH', 'CURVE', 'FONT'}:
            continue
        obj = part.evaluated_get(graph)
        mesh = obj.to_mesh()
        try:
            xyz = np.empty(len(mesh.vertices)*3, dtype=np.float32)
            mesh.vertices.foreach_get("co", xyz)
            assert np.isfinite(xyz).all() and not obj.hide_render, obj.name
            signature.update(obj.name.encode())
            signature.update(np.round(np.array(obj.matrix_world), 5).tobytes())
            signature.update(xyz.tobytes())
            signature.update('|'.join(s.material.name for s in obj.material_slots if s.material).encode())
            vertices += len(mesh.vertices)
            pieces += 1
        finally:
            obj.to_mesh_clear()
    assert vertices and pieces
    return {'meshDigest': signature.hexdigest(), 'pieces': pieces, 'vertices': vertices}


def contacts(root, support):
    """Probe the actual evaluated mesh pair at each authored seat."""
    graph = bpy.context.evaluated_depsgraph_get()
    plinth = [bvh(o.evaluated_get(graph)) for o in root.children_recursive
              if o.type == 'MESH' and o.parent.get("partId") == 'panel.plinth']
    seats = [bvh(bpy.data.objects[name].evaluated_get(graph)) for name in support['supports']]
    assert len(support['contacts']) >= 2 and plinth and seats
    checks = []
    for p in support['contacts']:
        plate = min(tree.find_nearest(p)[3] for tree in plinth)
        seat = min(tree.find_nearest(p)[3] for tree in seats)
        assert max(plate, seat) <= TOLERANCE, (p, plate, seat)
        checks.append({'pointMm': p, 'panelDistanceMm': round(plate, 6), 'seatDistanceMm': round(seat, 6)})
    return checks


def setup_camera(scene, job):
    frame(scene, job['camera'])
    original = scene.camera
    original.name = '01 · Source panel · locked orthographic view'
    original.hide_select = True
    assert original.data.ortho_scale == job['camera']['spanMm']
    lens = bpy.data.cameras.new('Context lens')
    lens.type = 'PERSP'
    lens.sensor_fit = 'HORIZONTAL'
    lens.sensor_width = 100
    lens.lens = lens.sensor_width * DISTANCE / SPAN
    lens.clip_start, lens.clip_end = 1, 30000
    lens.dof.use_dof = True
    lens.dof.focus_distance = DISTANCE - 5
    lens.dof.aperture_fstop = .1
    lens.dof.aperture_blades = 9
    camera = bpy.data.objects.new('02 · Setting · perspective view', lens)
    scene.collection.objects.link(camera)
    camera.location = (0, 0, DISTANCE)
    scene.camera = camera
    bpy.context.view_layer.update()
    return original, camera


def projection(scene, point):
    uv = world_to_camera_view(scene, scene.camera, Vector(point))
    assert 0 < uv.x < 1 and 0 < uv.y < 1 and uv.z > 0
    return [round(uv.x*scene.render.resolution_x, 3), round((1-uv.y)*scene.render.resolution_y, 3)]


def configure(scene, job):
    scene.render.engine = 'CYCLES'
    from cycles_device import configure as choose_device, select
    if job.get('checkOnly'):
        selection = select(job.get('backend'))
    else:
        selection = choose_device(scene, job.get('backend'))
    job['backend'] = selection['backend']
    scene.cycles.seed = job['seed']
    scene.cycles.use_animated_seed = False
    scene.cycles.samples = job['samples']
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.use_denoising = True
    scene.cycles.sample_clamp_indirect = 4
    scene.cycles.use_adaptive_sampling = False
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 8
    scene.render.resolution_percentage = 100
    scene.render.resolution_x, scene.render.resolution_y = job['width'], job['width']*2//3
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = 1.35
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = .001
    scene.unit_settings.length_unit = 'MILLIMETERS'
    scene.render.filepath = '//' + Path(job['output']).name
    return selection


def verify_packed():
    for image in bpy.data.images:
        if image.source == 'FILE' and image.users:
            assert image.packed_file, f'Missing texture {image.name}'
    for font in bpy.data.fonts:
        if font.filepath and font.filepath != '<builtin>' and font.users:
            assert font.packed_file, f'Missing font {font.name}'


def organize(scene, assembly, rig_objects, context):
    """Keep the bundled .blend practical for a person changing the set."""
    for label, objects in (
        ('01 · Station 3A', assembly),
        ('02 · Setting', context),
        ('03 · Light and air', rig_objects),
        ('04 · Cameras', set(scene.objects) - assembly - context - rig_objects),
    ):
        collection = bpy.data.collections.new(label)
        scene.collection.children.link(collection)
        for obj in sorted(objects, key=lambda o: o.name):
            collection.objects.link(obj)
            # Keep auxiliary links (for example the rail light receivers).
            if obj.name in scene.collection.objects:
                scene.collection.objects.unlink(obj)
    bpy.context.view_layer.update()


def render(job):
    from importlib import import_module
    values = job['values']
    host, dial, optic = worker.assemble(values, job['instances'])
    # Remove just the stock studio sweep from the contextual camera.
    slate, = [o for o in host.children if o.type == 'MESH' and
              o.active_material.get("nocturne_slot") == 'ground']
    slate.hide_render = True
    slate.hide_viewport = True
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    before = record_panel(host, slate)
    assembly = set(scene.objects)
    rig.build(values, job['camera']['centerMm'], job['camera']['spanMm'])
    base = set(scene.objects)
    assert job['setting'] in ('window', 'platform')
    builder = import_module('library.trial.window' if job['setting'] == 'window' else 'library.trial.railway')
    support = builder.build(values)
    added = set(scene.objects) - base
    assert added and all(bpy.data.objects[name] in added for name in support['supports'])
    configure(scene, job)
    original, camera = setup_camera(scene, job)
    organize(scene, assembly, base-assembly, added)
    after = record_panel(host, slate)
    assert before == after, 'Adding the setting changed panel geometry or material slots'
    for obj, instance in zip((host, dial, optic), job['instances']):
        expected = worker.matrix(instance['transform'])
        assert np.allclose(obj.matrix_world, expected, atol=.0001), obj.name
    check_seats(host, dial, optic)
    check_optic(optic)
    seating = contacts(host, support)
    origin_points = {key: list(obj.matrix_world.translation) for key, obj in [('gauge',dial),('lamp',optic)]}
    framed = {key:projection(scene, xyz) for key, xyz in origin_points.items()}
    for x in (-73.5, 73.5):
        for y in (-35, 35):
            projection(scene, (x, y, -8))
    # A handoff is a first-class, reopenable design even without a render.
    source = bpy.data.texts.new('Station 3A · design.json')
    source.write(job['document'])
    scene['design'] = source.name
    scene['setting'] = job['setting']
    scene['sourceCamera'] = original.name
    scene['masterSHA256'] = sha256(job['document'].encode()).hexdigest()
    scene['millimetresPerUnit'] = 1
    assert dial['reading'] == values['gauge.reading']
    result = {
        'blender': bpy.app.version_string, 'seed': scene.cycles.seed,
        'setting': job['setting'], 'summary': support['description'],
        'environment': values['environment.id'], 'lightingPower': values['light.power'],
        'reading': dial['reading'], 'lens': values['lamp.lens'], 'lampPower': values['lamp.power'],
        'sourceSHA256': scene['masterSHA256'], 'panel': before,
        'contacts': seating, 'supports': support['supports'],
        'mountsMm': origin_points, 'mountsPx': framed,
        'assemblyCamera': job['camera'],
        'contextCamera': {'spanAtMountMm': SPAN, 'projection': 'perspective',
                          'originMm': list(camera.location), 'targetMm': [0,0,0],
                          'focusDistanceMm': camera.data.dof.focus_distance,
                          'focalLengthMm': round(camera.data.lens, 4)},
        'width': scene.render.resolution_x, 'height': scene.render.resolution_y,
        'samples': scene.cycles.samples, 'objectsAdded': len(added),
    }
    if job.get('blend'):
        path = Path(job['blend']).resolve()
        bpy.context.preferences.filepaths.save_version = 0
        # Permanent output only contains native geometry and the project's stock.
        bpy.ops.file.pack_all()
        verify_packed()
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == 'VIEW_3D':
                    area.spaces.active.region_3d.view_perspective = 'CAMERA'
                    area.spaces.active.clip_end = 30000
        bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, check_existing=False)
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
        scene = bpy.context.scene
        # Re-evaluate the exact scene that will be rendered from the packed file.
        reloaded = bpy.data.collections['01 · Station 3A'].objects
        host, = [obj for obj in reloaded if obj.parent is None and obj.children]
        slate, = [o for o in host.children if o.type == 'MESH' and
                  o.active_material.get("nocturne_slot") == 'ground']
        assert record_panel(host, slate) == before
        assert contacts(host, support) == seating
        assert bpy.data.texts[scene['design']].as_string() == job['document']
        assert scene.camera.data.type == 'PERSP'
        assert bpy.data.objects[scene['sourceCamera']].data.ortho_scale == job['camera']['spanMm']
        verify_packed()
        result['blendReopened'] = True
        if not job.get('checkOnly'):
            from cycles_device import configure as choose_device
            choose_device(scene, job['backend'])
    if not job.get('checkOnly'):
        result['backend'] = job['backend']
        scene.render.filepath = str(Path(job['output']).resolve())
        bpy.ops.render.render(write_still=True)
    Path(job['report']).write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=True), flush=True)


if __name__ == '__main__':
    render(json.load(sys.stdin))
