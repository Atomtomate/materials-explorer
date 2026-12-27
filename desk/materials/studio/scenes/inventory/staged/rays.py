"""Trace only actual Atelier surfaces, using the packed perspective camera."""
from base64 import b64encode
import bpy
import numpy as np
from scenes.inventory import picking


def volume_only(part):
    if part.type != 'MESH' or len(part.material_slots) != 1:
        return False
    mat = part.material_slots[0].material
    if not mat or not mat.node_tree:
        return False
    return any(node.type == 'OUTPUT_MATERIAL' and node.is_active_output
               and node.inputs['Volume'].is_linked and not node.inputs['Surface'].is_linked
               for node in mat.node_tree.nodes)


def trace(scene, fixed):
    width, height = picking.WIDTH, picking.HEIGHT
    camera = scene.camera
    assert camera.data.type == 'PERSP'
    assert scene.render.resolution_x == width*2 and scene.render.resolution_y == height*2
    graph = bpy.context.evaluated_depsgraph_get()
    projection = np.asarray(camera.calc_matrix_camera(graph, x=width*2, y=height*2))
    matrix = projection @ np.asarray(camera.matrix_world.inverted())

    # Preserve the bounds of the volume containers but never select their box
    # faces. Only the in-memory copy is touched, and the flags are restored.
    volumes = {o: o.visible_camera for o in scene.objects if volume_only(o)}
    try:
        for obj in volumes:
            obj.visible_camera = False
        tree, owners, labels = picking.geometry(scene, graph, matrix, {})
    finally:
        for obj, flag in volumes.items():
            obj.visible_camera = flag
    assert len(labels) == len(scene.objects)
    assert sum(o.type in {'MESH', 'CURVE'} for o in scene.objects) == fixed['pieces'] + 1

    # Match the inventory's half-resolution pixel centres, including the
    # camera shift. The number of lights and the set of volumes differ here.
    inv = np.asarray(camera.matrix_world.to_3x3()) @ np.linalg.inv(projection)[:3]
    y, x = np.indices((height, width))
    u, v = (x + .5) * 2 / width - 1, 1 - (y + .5) * 2 / height
    rays = inv[:, 3] + u[..., None] * inv[:, 0] + v[..., None] * inv[:, 1]
    near, far = camera.data.clip_start, camera.data.clip_end
    eye = np.asarray(camera.matrix_world.translation)
    grid = np.zeros((height, width), dtype=np.uint16)
    for y, row in enumerate(rays):
        origins = eye + row * near
        limits = np.linalg.norm(row, axis=1) * (far - near)
        for x, direction in enumerate(row.tolist()):
            index = tree.ray_cast(origins[x].tolist(), direction, float(limits[x]))[2]
            if index is not None:
                grid[y, x] = owners[index]

    # Exclude only the known volume boxes from the independent traversal.
    hidden = {obj: obj.hide_get() for obj in volumes}
    compared = 0
    try:
        for obj in volumes:
            obj.hide_set(True)
        graph = bpy.context.evaluated_depsgraph_get()
        samples = {(y, x) for y in range(4, height, 31) for x in range(6, width, 37)}
        # A narrow opening at the top of the west arch sees the world rather
        # than a mesh. Verify every miss instead of assigning a nearby wall.
        samples.update(zip(*np.nonzero(grid == 0)))
        for y, x in sorted(samples):
            hit = scene.ray_cast(graph, eye.tolist(), rays[y, x].tolist())[4]
            name = labels[grid[y, x] - 1][0] if grid[y, x] else None
            assert name == (hit.name if hit else None), (x, y, name, hit)
            compared += 1
    finally:
        for obj, flag in hidden.items():
            obj.hide_set(flag)
    # Use the same row encoder, decoder, sample rule and public functions as
    # the standard map. No original aliases or revised object tags are loaded.
    return dict(module=picking.module(labels, grid, fixed, False),
                grid=b64encode(grid.astype('<u2').tobytes()).decode('ascii'),
                compared=compared, volumes=sorted(o.name for o in volumes))
