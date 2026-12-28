"""Print a small set of matched dawn crops into a private work directory."""
import argparse
import json
from math import cos, sin, tau, radians
from pathlib import Path
import time
from hashlib import sha256

import bpy
import cycles_device
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

from concepts.transport.bench.run import compositor, prepare
from . import module as glass


CASES = ('control', 'field', 'cut', 'film', 'angle-bare', 'angle-field',
         'edge-dry', 'edge-wet')
C = Vector(glass.CENTRE)
ROT = Matrix.Rotation(glass.ROTATION, 3, 'Z')
EYE = Vector((0, -3.4, 1.64))


def local(x, y, z):
    return C + ROT @ Vector((x, y, z))


def link(scene, name, data):
    obj = bpy.data.objects.new('Probe · ' + name, data)
    scene.collection.objects.link(obj)
    return obj


def polygon(scene, name, verts, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([local(*p) for p in verts], [], faces)
    mesh.materials.append(mat)
    mesh.update()
    return link(scene, name, mesh)


def material(name, kind, color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    out = tree.nodes.new('ShaderNodeOutputMaterial')
    node = tree.nodes.new('ShaderNode' + kind)
    node.inputs['Color'].default_value = (*color, 1)
    socket = 'Volume' if kind == 'VolumeScatter' else 'Surface'
    tree.links.new(node.outputs[0], out.inputs[socket])
    return mat, node


def card(scene):
    """Flat removable photometric target. All marks use constant radiance."""
    ink = material('Midnight', 'Emission', (.009, .021, .049))[0]
    bright = material('Ice', 'Emission', (1.32, 2.45, 3.65))[0]
    warm = material('Saffron', 'Emission', (2.5, 1.24, .38))[0]
    disc = [(.168*cos(t*tau/192), .0005, .168*sin(t*tau/192)) for t in range(192)]
    polygon(scene, 'Card', disc, [list(range(192))], ink)
    tips = [(.135 if k % 2 == 0 else .046) for k in range(16)]
    star = [(r*cos(k*tau/16), 0, r*sin(k*tau/16)) for k, r in enumerate(tips)]
    polygon(scene, 'Eight points', star, [list(range(16))], bright)
    # Ring and graduated ticks keep the line pairs inspectable at grazing views.
    points, faces = [], []
    def sector(t, u, r, s):
        faces.append(tuple(range(len(points), len(points)+4)))
        points.extend((v*cos(a), 0, v*sin(a)) for a, v in ((t,r),(t,s),(u,s),(u,r)))
    for k in range(192):
        sector(k*tau/192, (k+1)*tau/192, .161, .164)
    for k in range(80):
        a = k*tau/80
        b = .012 if k % 5 == 0 else .006
        sector(a-b, a+b, .142 if k % 5 == 0 else .151, .157)
    polygon(scene, 'Graduations', points, faces, warm)
    marks, faces = [], []
    for x, w in [(-.022, .006), (-.009, .0045), (.001, .003), (.009, .002), (.015, .0015)]:
        faces.append(tuple(range(len(marks), len(marks)+4)))
        marks.extend([(x,-.0005,-.016), (x+w,-.0005,-.016),
                      (x+w,-.0005,.016), (x,-.0005,.016)])
    polygon(scene, 'Bars', marks, faces, ink)


def dawn(scene):
    """Blue sky fill, low sun, two silhouette cards and a bounded fog bank."""
    sun = bpy.data.lights.new('Dawn', 'SUN')
    sun.energy, sun.angle, sun.color = 4.8, radians(.65), (1, .68, .385)
    a, e = radians(25), radians(8.2)
    direction = Vector((sin(a)*cos(e), cos(a)*cos(e), sin(e)))
    link(scene, 'Sun', sun).rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()
    world = scene.world
    world.use_nodes = True
    tree = world.node_tree
    tree.nodes.clear()
    sky = tree.nodes.new('ShaderNodeBackground')
    out = tree.nodes.new('ShaderNodeOutputWorld')
    tree.links.new(sky.outputs[0], out.inputs[0])
    coords = tree.nodes.new('ShaderNodeTexCoord')
    split = tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(coords.outputs['Generated'], split.inputs[0])
    mapping = tree.nodes.new('ShaderNodeMapRange')
    mapping.inputs[1].default_value, mapping.inputs[2].default_value = .35, -.35
    tree.links.new(split.outputs[2], mapping.inputs[0])
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    tree.links.new(mapping.outputs[0], ramp.inputs[0])
    colors = ramp.color_ramp.elements
    colors[0].color, colors[1].color = (.17,.30,.56,1), (.014,.032,.072,1)
    for z, color in [(-.24, (.19,.39,.86)), (-.086, (1.55,1.18,1)),
                     (-.022, (2.7,1.94,1.1)), (.01, (.13,.21,.33)), (.11, (.015,.055,.091))]:
        colors.new((z+.35)/.7).color = (*color, 1)
    tree.links.new(ramp.outputs[0], sky.inputs[0])

    for v, high, color in [(11, .43, (.125,.23,.39)), (8, .03, (.02,.071,.135))]:
        ridge = []
        for j in range(481):
            u = (j-240)*.075
            h = high + .27*sin(2*u + v) + .09*cos(6*u) + .024*cos(24*u+v) + .06*sin(13*u+v)
            ridge.extend([(u, v, -3), (u, v, h)])
        faces = [(j,j+2,j+3,j+1) for j in range(0,len(ridge)-2,2)]
        polygon(scene, 'Distant ridge', ridge, faces, material('Basalt', 'BsdfDiffuse', color)[0])
    fog, scatter = material('Sea mist', 'VolumeScatter', (.82,.91,1))
    scatter.inputs['Anisotropy'].default_value = .46
    tree = fog.node_tree
    p = tree.nodes.new('ShaderNodeTexCoord')
    height = tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(p.outputs['Generated'], height.inputs[0])
    noise = tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 2.7
    noise.inputs['Detail'].default_value = 3.0
    tree.links.new(p.outputs['Object'], noise.inputs[0])
    def op(name, x, y):
        m = tree.nodes.new('ShaderNodeMath')
        m.operation = name
        for i, v in enumerate([x,y]):
            if isinstance(v, (int,float)):
                m.inputs[i].default_value = v
            else:
                tree.links.new(v, m.inputs[i])
        return m.outputs[0]
    falloff = op('MAXIMUM', op('SUBTRACT', .93, height.outputs[2]), 0)
    density = op('MULTIPLY', falloff, op('MULTIPLY', 1.05, noise.outputs[0]))
    tree.links.new(density, scatter.inputs['Density'])
    verts = [(u,v,z) for z in (-1.5,.65) for u,v in ((-15,4),(15,4),(15,7),(-15,7))]
    faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    polygon(scene, 'Sea mist', verts, faces, fog)
    # Reflection reference on the camera side of the rig. This and the flat
    # target are dawn-only calibration sources, never part of the drop-in.
    strip = material('Reflected window', 'Emission', (16,12,8))[0]
    polygon(scene, 'Strip', [(.53,-3.9,-.85),(1.27,-3.9,-.85),
                             (1.27,-3.9,1.45),(.53,-3.9,1.45)], [(0,1,2,3)], strip)
    # A divided window and a cool return flag describe the change in normal
    # on the cuts. Both sit outside the camera gate and remain fixed.
    blue = material('Sky return', 'Emission', (3,6,11))[0]
    for x, y, z, width, length, mat in (
            (2.8, .91, .16, .43, 2.45, strip), (2.8, 1.49, .16, .18, 2.45, strip),
            (-2.8, .01, .66, .52, 2.65, blue), (-2.8, .68, .66, .11, 2.65, blue)):
        polygon(scene, 'Side reflection', [(x,y,z),(x,y+width,z),
                (x,y+width,z+length),(x,y,z+length)], [(0,1,2,3)], mat)


def camera(scene, angle, edge):
    # Reproduce a square border of the supplied 32 mm frame using the same
    # projection rays. The orbital check rotates that whole frustum about C.
    turn = Matrix.Rotation(radians(angle), 3, 'Z')
    cam = bpy.data.cameras.new('Crop')
    obj = link(scene, 'Eye', cam)
    obj.location = C + turn @ (EYE - C)
    heading = Vector((0,15,1.8608)) - EYE
    obj.rotation_euler = (turn @ heading).to_track_quat('-Z','Y').to_euler()
    scene.camera = obj
    cam.lens, cam.sensor_fit = 32, 'HORIZONTAL'
    cam.sensor_width = 36 * (.080 if edge else .295)
    bpy.context.view_layer.update()
    centre = local(.268,-.095,-.272) if edge else C
    axis = obj.matrix_world.inverted() @ centre
    factor = 1 if edge else 1 / (1 - (glass.OUTER / axis.z)**2)
    cam.shift_x = -axis.x * cam.lens / (axis.z * cam.sensor_width) * factor
    cam.shift_y = -axis.y * cam.lens / (axis.z * cam.sensor_width) * factor
    bpy.context.view_layer.update()
    def project(p):
        u, v, _ = world_to_camera_view(scene, obj, p)
        return [round(u,7), round(1-v,7)]
    beads = []
    for (i,j), (r,h) in glass.DEW.items():
        normal = glass._axis((i+.5)*glass.PITCH, (j+.5)*glass.PITCH)
        beads.append(project(C + ROT @ (normal * (glass.OUTER + h*.0005))))
    return dict(angle=angle, eye=list(obj.location), sensor=cam.sensor_width,
                shift=[cam.shift_x,cam.shift_y], centre=project(C), beads=beads)


def make(dest, tag, width, samples, seed, pinned):
    scene = prepare(width, samples)
    device = cycles_device.configure(scene, pinned['backend'] if pinned else None)
    if pinned and device != pinned:
        raise RuntimeError('Use one device for the comparison')
    scene['tideMood'] = 'dawn'
    scene.render.resolution_y = width
    scene.cycles.seed = seed
    scene.cycles.volume_bounces = 2
    scene.cycles.volume_step_rate = 2
    scene.cycles.sample_clamp_indirect = 0
    dawn(scene)
    card(scene)
    camera_data = camera(scene, 35 if tag.startswith('angle') else 0, tag.startswith('edge'))
    if tag in ('control','field'):
        shell = glass.build(scene, tag)
    else:
        shell = glass._build(scene, tag, facets=True,
                             film=0 if tag in ('cut','angle-bare') else glass.THICKNESS,
                             wet=tag in ('angle-bare','angle-field','edge-wet'))
    compositor(scene, dest, tag)
    scene.render.filepath = str(dest/(tag+'.png'))
    t0 = time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Cancelled')
    files = [dest/(tag+ext) for ext in ('.png','.exr')]
    sources = [Path(__file__), Path(glass.__file__)]
    receipt = dict(case=tag, device=device, version=bpy.app.version_string,
                   width=width, seed=seed, samples=samples, camera=camera_data, shell=shell,
                   seconds_including_queue=round(time.monotonic()-t0,2),
                   hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files + sources})
    (dest/(tag+'.json')).write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print('Printed', tag, receipt['seconds_including_queue'], flush=True)
    return device


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dest', type=Path)
    parser.add_argument('tags', nargs='+', choices=(*CASES, 'all'))
    parser.add_argument('--width',type=int,default=544)
    parser.add_argument('--samples',type=int,default=32)
    parser.add_argument('--seed',type=int,default=173)
    args = parser.parse_args()
    args.dest.mkdir(parents=True, exist_ok=True)
    pinned = None
    for case in (CASES if args.tags == ['all'] else args.tags):
        pinned = make(args.dest, case, args.width, args.samples, args.seed, pinned)
