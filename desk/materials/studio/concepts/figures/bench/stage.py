"""One dusk platform for every figure comparison. Metres, Z up, the figure faces -Y."""
from math import cos, pi, sin

import bpy

from . import person


def material(name, colour, roughness, metallic=0, bump=0, scale=8):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*colour, 1)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if bump:
        noise, relief = tree.nodes.new('ShaderNodeTexNoise'), tree.nodes.new('ShaderNodeBump')
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = scale, 9
        relief.inputs['Distance'].default_value = bump
        where = tree.nodes.new('ShaderNodeTexCoord')
        tree.links.new(where.outputs['Object'], noise.inputs['Vector'])
        tree.links.new(noise.outputs[0], relief.inputs['Height'])
        tree.links.new(relief.outputs[0], bsdf.inputs['Normal'])
        ramp = tree.nodes.new('ShaderNodeMapRange')
        ramp.inputs['To Min'].default_value, ramp.inputs['To Max'].default_value = roughness - .12, roughness + .14
        tree.links.new(noise.outputs[0], ramp.inputs[0])
        tree.links.new(ramp.outputs[0], bsdf.inputs['Roughness'])
    return mat


def area(name, at, to, size, watts, colour):
    lamp = bpy.data.lights.new(name, 'AREA')
    lamp.shape, lamp.size, lamp.energy, lamp.color = 'DISK', size, watts, colour
    obj = bpy.data.objects.new(name, lamp)
    obj.location = at
    person.aim(obj, to)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def box(name, size, at, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    obj = bpy.context.object
    obj.name, obj.scale = name, size
    bpy.ops.object.transform_apply(location=False, rotation=False)
    bevel = obj.modifiers.new('Edge', 'BEVEL')
    bevel.width, bevel.segments = .006, 2
    obj.data.materials.append(mat)
    return obj


def tube(points, radius, mat):
    data = bpy.data.curves.new('Iron', 'CURVE')
    data.dimensions, data.bevel_depth, data.bevel_resolution = '3D', radius, 6
    line = data.splines.new('POLY')
    line.points.add(len(points) - 1)
    for p, at in zip(line.points, points):
        p.co = (*at, 1)
        line.use_smooth = True
    obj = bpy.data.objects.new('Iron', data)
    data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def platform():
    """A stone platform with a receding iron arcade. Built here so that no asset is needed."""
    stone = material('Platform stone', (.145, .125, .105), .62, bump=.004, scale=6)
    iron = material('Painted iron', (.03, .035, .033), .42, bump=.001, scale=40)
    brick = material('Station wall', (.12, .065, .042), .8, bump=.01, scale=11)
    for x in range(-5, 6):
        for y in range(-3, 14):
            box('Slab', (.898, .598, .08), (x * .9 + (y % 2) * .45, y * .6, -.04), stone)
    box('Far platform', (60, 40, .1), (0, 28.2, -.06), stone)
    glow = bpy.data.materials.new('Lamp glass')
    glow.use_nodes = True
    shade = glow.node_tree.nodes['Principled BSDF']
    shade.inputs['Emission Color'].default_value = (1, .56, .2, 1)
    shade.inputs['Emission Strength'].default_value = 26
    feet = [(2.3 + .5 * i, 2.7 + 3.1 * i) for i in range(7)]
    for i, (x, y) in enumerate(feet):
        bpy.ops.mesh.primitive_cylinder_add(radius=.07, depth=3.2, location=(x, y, 1.6), vertices=48)
        bpy.context.object.data.materials.append(iron)
        bpy.ops.object.shade_smooth()
        box('Foot', (.24, .24, .3), (x, y, .15), iron)
        if i + 1 < len(feet):
            u, v = feet[i + 1]
            t = [k * pi / 24 for k in range(25)]
            tube([(x + (u - x) * (1 - cos(a)) / 2, y + (v - y) * (1 - cos(a)) / 2, 3.1 + .8 * sin(a)) for a in t], .04, iron)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.11, location=(x - .3, y, 2.62), segments=32, ring_count=16)
        bpy.context.object.data.materials.append(glow)
        bpy.ops.object.shade_smooth()
        tube([(x, y, 2.9), (x - .3, y, 2.9), (x - .3, y, 2.7)], .014, iron)
    box('Far hall', (6, 5, 3.4), (-3.4, 24, 1.7), brick)
    box('Hall roof', (6.6, 5.6, .16), (-3.4, 24, 3.48), iron)
    for i in range(3):
        box('Lit window', (.7, .05, 1.3), (-5.2 + 1.8 * i, 21.48, 1.7), glow)


def light(sun=(2.4, 3.2, 1.75)):
    """A low sun behind the shoulder, sky from the open side and one lamp by the camera."""
    lamp = bpy.data.lights.new('Low sun', 'SUN')
    lamp.energy, lamp.angle, lamp.color = 5.5, .035, (1, .6, .3)
    obj = bpy.data.objects.new('Low sun', lamp)
    obj.location = sun
    person.aim(obj, (0, 0, 0))
    bpy.context.scene.collection.objects.link(obj)
    area('Open sky', (-3.1, -2.2, 2.6), (0, 0, 1.25), 1.9, 92, (.74, .85, 1))
    area('Lamp by the camera', (1.7, -2.7, 1.9), (0, 0, 1.35), .7, 26, (1, .74, .48))
    world = bpy.data.worlds.new('Dusk')
    world.use_nodes = True
    tree = world.node_tree
    # A plain gradient, warm at the horizon. A captured sky would add an asset without changing the test.
    where, axis = tree.nodes.new('ShaderNodeTexCoord'), tree.nodes.new('ShaderNodeSeparateXYZ')
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    stops = ramp.color_ramp.elements
    stops[0].position, stops[0].color = 0, (1.0, .42, .15, 1)
    stops[1].position, stops[1].color = .55, (.09, .13, .22, 1)
    middle = stops.new(.16)
    middle.color = (.62, .3, .2, 1)
    tree.links.new(where.outputs['Generated'], axis.inputs[0])
    tree.links.new(axis.outputs[2], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], tree.nodes['Background'].inputs[0])
    tree.nodes['Background'].inputs[1].default_value = .55
    bpy.context.scene.world = world


def daylight():
    """A plain overcast yard, to judge figures without a period look."""
    box('Ground', (60, 60, .1), (0, 0, -.05), material('Concrete', (.3, .3, .29), .8, bump=.002, scale=5))
    area('Overcast', (-3, -4, 6), (0, 0, .8), 5, 900, (.93, .97, 1))
    world = bpy.data.worlds.new('Overcast')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .7, 1)
    world.node_tree.nodes['Background'].inputs[1].default_value = .8
    bpy.context.scene.world = world


def room():
    """A plaster wall and a dark floor, so that only the lamps shape the figure."""
    box('Wall', (12, .1, 6), (0, 2.8, 2), material('Plaster', (.23, .2, .17), .9, bump=.001, scale=3))
    box('Floor', (12, 12, .1), (0, 0, -.05), material('Floor', (.12, .1, .09), .7, bump=.0006, scale=12))


def window(face, full=False):
    """A plain room lit from one side: a large key, a weak fill, a small rim and a dim world.

    `face` is the point between the eyes. The key stands 40 degrees to one side of it.
    """
    x, y, z = face
    room()
    if full:
        area('Window', (x - 1.9, y - 1.8, z + .8), (0, 0, z - .35), 1.6, 130, (1, .96, .9))
    else:
        area('Window', (x - .95, y - 1.15, z + .55), face, .9, 40, (1, .95, .88))
    area('Fill', (x + 1.6, y - 1.7, z), face, 1.6, 9, (.74, .85, 1))
    area('Rim', (x + 1.1, y + 1.4, z + .65), face, .5, 32, (1, .86, .7))
    world = bpy.data.worlds.new('Room')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.5, .56, .66, 1)
    world.node_tree.nodes['Background'].inputs[1].default_value = .12
    bpy.context.scene.world = world


def camera(at, to, lens, aperture=4, focus=None):
    data = bpy.data.cameras.new('Camera')
    obj = bpy.data.objects.new('Camera', data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = at
    person.aim(obj, to)
    data.lens = lens
    data.dof.use_dof, data.dof.aperture_fstop = True, aperture
    data.dof.focus_distance = (person.Vector(focus or to) - obj.location).length
    bpy.context.scene.camera = obj
    return obj


def exposure(width, height, samples, seed=173, bounces=16):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.render.resolution_x, scene.render.resolution_y = width, height
    c = scene.cycles
    c.samples, c.seed, c.use_adaptive_sampling = samples, seed, False
    c.use_denoising, c.denoiser = True, 'OPENIMAGEDENOISE'
    # Hair and skin both need more depth than a hard-surface scene. Pale hair needs the most.
    c.max_bounces, c.transmission_bounces, c.transparent_max_bounces, c.glossy_bounces = bounces, bounces, 32, 8
    scene.render.hair_type = 'STRIP'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    return scene
