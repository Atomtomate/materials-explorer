"""Passive glass finishes for the second study. No scene changes on import."""
from math import cos, radians

from . import module as glass


def bsdf(mat):
    return next(node for node in mat.node_tree.nodes if node.type == 'BSDF_GLASS')


def faces(scene, info, index=1.23, rear=0.):
    """Treat the exterior and cavity sides of the front window, 50° half angle."""
    mesh = scene.objects['Glass · Hollow crown'].data
    front = bsdf(mesh.materials[1])
    thickness = 550 / (4*index)
    front.inputs['Thin Film IOR'].default_value = index
    front.inputs['Thin Film Thickness'].default_value = thickness
    if rear:
        inner = glass._glass('Satin return')
        # A soft transition avoids a ring around the polished face. This only
        # shades the opposite interior surface behind the jewel and scale.
        nodes = inner.node_tree.nodes
        coord = nodes.new('ShaderNodeTexCoord')
        split = nodes.new('ShaderNodeSeparateXYZ')
        fade = nodes.new('ShaderNodeMapRange')
        fade.interpolation_type = 'SMOOTHERSTEP'
        fade.clamp = True
        fade.inputs[1].default_value = glass.INNER*cos(radians(47.5))
        fade.inputs[2].default_value = glass.INNER*cos(radians(25))
        fade.inputs[3].default_value = .018
        fade.inputs[4].default_value = rear
        coord.location,split.location,fade.location = (-1250,0),(-1050,0),(-850,0)
        links = inner.node_tree.links
        links.new(coord.outputs['Object'],split.inputs[0])
        links.new(split.outputs['Y'],fade.inputs[0])
        links.new(fade.outputs[0],bsdf(inner).inputs['Roughness'])
        mesh.materials.append(inner)
    for p in mesh.polygons:
        if p.center.length > .39:
            continue
        if p.center.y < -glass.INNER*cos(radians(50)):
            p.material_index = 1
        elif rear and p.center.y > 0:
            p.material_index = len(mesh.materials)-1
    mesh.update()
    info.update(film_ior=index,film_nm=thickness,innerCapDeg=50,rearRoughness=rear)
    return info


# Two shallow bevels in each 45° sector. Tool settings in millimetres, row
# and column in 2.5° increments. The feet of drops always take precedence.
BEVELS = ((23,14,((2.05,2.05),(.45,.45))),
          (26,2,((1.85,.50),(1.95,.60))))


def bevels(scene,info,rough=.12):
    """Polish the small return faces. The geometry is fixed in object space."""
    if info.get('startPolarDeg') != 55:
        raise ValueError('These bevels fit the 55 degree shoulder')
    mesh = scene.objects['Glass · Hollow crown'].data
    seats = {(i+di,(j+dj)%144) for i,j in glass.DEW for di in (0,1) for dj in (0,1)}
    bevel = glass._glass('Rose bevel',rough=rough)
    mesh.materials.append(bevel)
    heads, changed = set(),set()
    for sector in range(8):
        for row,col,depths in BEVELS:
            coords = [(row+di,col+18*sector+dj,depths[di][dj]) for di in (0,1) for dj in (0,1)]
            if any((i,j) in seats for i,j,d in coords):
                continue
            face = []
            for i,j,mm in coords:
                k = 1+(i-1)*144+j
                vec = glass._axis(i*glass.PITCH,j*glass.PITCH)
                mesh.vertices[k].co = vec*(glass.OUTER-mm*.001)
                face.append(k)
            heads.add(frozenset(face))
            changed.update(face)
    for p in mesh.polygons:
        if changed.intersection(p.vertices):
            p.use_smooth = False
            if frozenset(p.vertices) in heads:
                p.material_index = len(mesh.materials)-1
    mesh.update()
    info.update(bevelPairs=len(heads)//2, bevels=len(heads), bevelRoughness=rough)
    return info
