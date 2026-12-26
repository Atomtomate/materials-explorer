"""Build a validated, resolved instrument scene. One local Cycles job per stdin line."""
import json
import os
import sys
from math import radians
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import bpy
from mathutils import Euler, Matrix, Vector
import studio
from library.components import gauge
from library.materials import stock
from library.scenes import hosts

HOSTS = {h['id']: h for h in json.loads((HERE / 'hosts.json').read_text('utf-8'))['hosts']}


def matrix(transform):
    xyz = tuple(map(radians, transform['rotationDeg']))
    return Matrix.LocRotScale(Vector(transform['translationMm']), Euler(xyz,'XYZ'),
                              Vector((transform['scale'],)*3))


def assemble(values, instances, report=lambda *_: None):
    """The host socket and component mount are coincident by construction in v1."""
    kind = values['scene.host']
    record = HOSTS[kind]
    parent, child = instances
    if not (parent['id'] == 'host' and parent['component'] == record['component']
            and child['id'] == 'gauge' and child['component'] == gauge.SPEC['id']
            and child['parent'] == parent['id'] and child['socket'] == 'instrument'
            and child['frame'] == record['sockets'][0]['frame'] == 'mount.back'):
        raise ValueError('The instrument requires a compatible mount and host')
    base = studio.start('new')
    m = stock.build(values)
    for instance in (parent, child):
        for slot, binding in instance['bindings'].items():
            mat = m[slot]
            if (mat['nocturne_material'], mat['nocturne_version']) != (binding['id'], binding['version']):
                raise ValueError(f'Unexpected surface binding on {slot}')
    report(12,'Building '+record['name'])
    host = hosts.build(kind, m, base)
    host['componentId'] = parent['component']
    host.matrix_basis = matrix(parent['transform'])
    report(21,'Mounting the instrument')
    instrument = gauge.build(values, m)
    instrument['instanceId'] = child['id']
    instrument.parent = host
    instrument.matrix_basis = matrix(child['transform'])
    bpy.context.view_layer.update()
    return host, instrument


def frame(scene, camera):
    data = bpy.data.cameras.new('Orthographic lens')
    data.type = 'ORTHO'
    data.ortho_scale = camera['spanMm']
    data.clip_start, data.clip_end = 1, 2000
    obj = bpy.data.objects.new('Orthographic lens',data)
    bpy.context.scene.collection.objects.link(obj)
    tilt, yaw, roll = (radians(camera[key]) for key in ('tiltDeg','yawDeg','rollDeg'))
    rotation = Euler((-tilt,yaw,0),'XYZ').to_matrix() @ Matrix.Rotation(roll,3,'Z')
    obj.rotation_euler = rotation.to_euler()
    obj.location = Vector(camera['centerMm']) + rotation @ Vector((0,0,580))
    scene.camera = obj


def expose(scene, job):
    scene.render.engine = 'CYCLES'
    if os.getenv('CABINET_CUDA'):
        cp = bpy.context.preferences.addons['cycles'].preferences
        cp.compute_device_type = 'CUDA'
        cp.refresh_devices()
        for dev in cp.devices:
            dev.use = dev.type == 'CUDA'
        if not any(d.use for d in cp.devices):
            raise RuntimeError('No CUDA device is available. Unset CABINET_CUDA for CPU rendering.')
        scene.cycles.device = 'GPU'
    scene.cycles.seed = job['seed']
    scene.cycles.use_animated_seed = False
    scene.cycles.samples = job['samples']
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.use_denoising = True
    scene.cycles.sample_clamp_indirect = 4
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 8
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = job['width']
    scene.render.resolution_y = job['width']//2
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = os.path.abspath(job['output'])
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = 1.35
    frame(scene,job['camera'])
    bpy.ops.render.render(write_still=True)


def render(job):
    from library.environments import rig
    def report(progress, stage):
        print('NOCTURNE '+json.dumps(dict(id=job['id'],progress=progress,stage=stage)),flush=True)
    values = job['values']
    report(5,'Mixing the finishes')
    assemble(values, job['instances'], report)
    report(30,'Setting lights')
    # A detail view only moves the camera. It never shrinks the lighting rig.
    full = HOSTS[values['scene.host']]['full']
    rig.build(values,full['centerMm'],full['spanMm'])
    report(35,'Rendering with Cycles')
    expose(bpy.context.scene,job)
    report(100,'Rendered')


if __name__ == '__main__':
    actual = '.'.join(map(str,bpy.app.version))
    if len(sys.argv) != 2 or sys.argv[1] != actual:
        sys.exit(f'BLENDER_VERSION: Loaded bpy {actual}. Check the recorded renderer version.')
    for line in sys.stdin.buffer:
        if line.strip():
            render(json.loads(line))
