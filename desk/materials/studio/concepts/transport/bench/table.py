"""An optical table built in millimetres. One Blender world unit is a metre."""
from math import cos, sin, pi, tau
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

MM = 0.001


def metres(v):
    return Vector(v) * MM


def marker(scene, co):
    xyz = world_to_camera_view(scene, scene.camera, metres(co))
    assert 0<xyz.x<1 and 0<xyz.y<1
    return [round(xyz.x,6),round(1-xyz.y,6)]


def link(name, data, at):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = metres(at)
    return obj


def point(obj, target):
    obj.rotation_euler = (metres(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()
    return obj


def camera(at, target, width=None, lens=54):
    scene = bpy.context.scene
    data = bpy.data.cameras.new('Fixed gate')
    data.clip_start, data.clip_end = .0002, 150
    if width:
        data.type, data.ortho_scale = 'ORTHO', width * MM
    data.lens = lens
    scene.camera = point(link('Gate', data, at), target)


def source(at, target, width, height, watts, color, name='Soft box', cone=None):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy, data.color = watts, color
    data.shape, data.size, data.size_y = 'RECTANGLE', width * MM, height * MM
    if cone is not None:
        data.spread = cone
    return point(link(name, data, at), target)


def geo(name, mat, at, vertices, faces, bevel=0, smooth=(), rotation=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([metres(v) for v in vertices], [], faces)
    mesh.materials.append(mat)
    mesh.update()
    obj = link(name, mesh, at)
    for i in smooth:
        mesh.polygons[i].use_smooth = True
    if rotation is not None:
        obj.rotation_euler = rotation
    if bevel:
        edge = obj.modifiers.new('Broken edge', 'BEVEL')
        edge.width, edge.segments = bevel * MM, 3
        edge.affect = 'EDGES'
        edge.limit_method = 'ANGLE'
        edge.harden_normals = True
        obj.modifiers.new('Plate normals', 'WEIGHTED_NORMAL')
    return obj


def box(mat, at, size, bevel=0, rotation=None):
    x, y, z = (s / 2 for s in size)
    v = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
         (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    f = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return geo('Rail', mat, at, v, f, bevel, rotation=rotation)


def circle(radius, n=96):
    return [(cos(i*tau/n)*radius, sin(i*tau/n)*radius) for i in range(n)]


def cutout(mat, at, section, depth, bevel=0, smooth=False, rotation=None):
    """Extrude a CCW profile in the x,z plane."""
    n = len(section)
    v = [(x,y,z) for y in (-depth/2,depth/2) for x,z in section]
    f = [tuple(range(n)), tuple(reversed(range(n,n*2)))]
    f.extend((i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n))
    return geo('Medallion', mat, at, v, f, bevel,
               range(2,len(f)) if smooth else (), rotation)


def disc(mat, at, radius, depth, bevel=0, rotation=None, n=96):
    return cutout(mat, at, circle(radius,n), depth, bevel, True, rotation)


def ring(mat, at, r, width, depth, bevel=0, rotation=None, n=128):
    v, f, smooth = [], [], []
    for radius,y in [(r,-depth/2),(r,depth/2),(r-width,depth/2),(r-width,-depth/2)]:
        v.extend((x,y,z) for x,z in circle(radius,n))
    for j in range(4):
        a,b = j*n,(j+1)%4*n
        for i in range(n):
            k = (i+1)%n
            if j%2 == 0:
                smooth.append(len(f))
            f.append((a+i,b+i,b+k,a+k))
    return geo('Turning', mat, at, v, f, bevel, smooth, rotation)


def bead(mat, at, radius, shape=(1,1,1), n=24):
    v = [(0,0,radius*shape[2])]
    f = []
    m = n//2
    for j in range(1,m):
        for x,y in circle(radius*sin(pi*j/m),n):
            v.append((x*shape[0],y*shape[1],radius*cos(pi*j/m)*shape[2]))
    v.append((0,0,-radius*shape[2]))
    for i in range(n):
        k = (i+1)%n
        f.append((0,i+1,k+1))
        for j in range(m-2):
            a = 1+j*n
            f.append((a+i,a+n+i,a+n+k,a+k))
        a = 1+(m-2)*n
        f.append((a+i,len(v)-1,a+k))
    return geo('Pearl', mat, at, v, f, smooth=range(len(f)))


def line(mat, coords, radius=.4, loop=False):
    data = bpy.data.curves.new('Engraving','CURVE')
    data.dimensions = '3D'
    data.bevel_depth, data.bevel_resolution = radius*MM, 2
    spline = data.splines.new('POLY')
    spline.points.add(len(coords)-1)
    for p,co in zip(spline.points,coords):
        p.co = (*metres(co),1)
    spline.use_cyclic_u = loop
    data.use_fill_caps = True
    data.materials.append(mat)
    return link('Chased line',data,(0,0,0))


def star(radius, tips=8, waist=.31, stretch=1, twist=0):
    def size(i):
        if i%2: return waist*radius
        return (.65 if i%4 and tips%4==0 else 1)*radius
    return [(size(i)*cos(i*pi/tips+twist),size(i)*stretch*sin(i*pi/tips+twist))
            for i in range(2*tips)]


def material(name):
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    g = mat.node_tree
    g.nodes.clear()
    out = g.nodes.new('ShaderNodeOutputMaterial')
    return mat,g,out


def finish(name, rgb, rough=.42, metal=0, glow=None, texture=0):
    mat,g,out = material(name)
    b = g.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*rgb,1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if glow:
        b.inputs['Emission Color'].default_value = (*glow[0],1)
        b.inputs['Emission Strength'].default_value = glow[1]
        mat.cycles.emission_sampling = 'FRONT_BACK'
    if texture:
        coord = g.nodes.new('ShaderNodeTexCoord')
        noise = g.nodes.new('ShaderNodeTexNoise')
        g.links.new(coord.outputs['Object'],noise.inputs['Vector'])
        noise.inputs['Scale'].default_value = 380
        noise.inputs['Detail'].default_value = 4
        bump = g.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .27
        bump.inputs['Distance'].default_value = texture*MM
        g.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        g.links.new(bump.outputs['Normal'],b.inputs['Normal'])
        levels = g.nodes.new('ShaderNodeMapRange')
        levels.inputs['To Min'].default_value = rough*.45
        levels.inputs['To Max'].default_value = rough*1.55
        g.links.new(noise.outputs['Fac'],levels.inputs['Value'])
        g.links.new(levels.outputs[0],b.inputs['Roughness'])
    g.links.new(b.outputs[0],out.inputs['Surface'])
    return mat


def lightbox(rgb):
    mat,g,out = material('Luminous chart')
    b = g.nodes.new('ShaderNodeEmission')
    b.inputs[0].default_value = (*rgb,1)
    b.inputs[1].default_value = 1
    g.links.new(b.outputs[0],out.inputs['Surface'])
    mat.cycles.emission_sampling = 'NONE'
    return mat


class Case:
    def __init__(self):
        self.brass = finish('Warm brass',(.59,.29,.097),.28,.94,texture=.008)
        self.gold = finish('Gilt',(.95,.62,.23),.23,.87,texture=.004)
        self.ink = finish('Midnight enamel',(.009,.028,.043),.3,.28,texture=.016)
        self.oil = finish('Blackening',(.004,.006,.009),.5,.4)
        self.ceramic = finish('Celadon',(.019,.115,.122),.32,.19,texture=.022)
        self.paper = finish('Ivory inlay',(.77,.646,.44),.4,texture=.03)
        self.nickel = finish('Palladium',(.53,.592,.603),.26,.9,texture=.007)


def ticks(mat, center, r, count=72, size=3, width=.42, major=6, phase=0):
    x,y,z = center
    for i in range(count):
        a = i*tau/count+phase
        k = 1 if i%major==0 else .44
        q = r-size*k/2
        box(mat, (x+cos(a)*q,y,z+sin(a)*q), (size*k,.24,width*(.5+k)),
            rotation=(0,-a,0))


def bolt(p,x,y,z,angle=.5,r=2.1):
    disc(p.oil,(x,y+.6,z),r*1.21,.85,.23,n=32)
    disc(p.brass,(x,y,z),r,.91,.26,n=32)
    box(p.oil,(x,y-.45,z),(1.57*r,.096,r*.215),rotation=(0,angle,0))
