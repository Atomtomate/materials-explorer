"""An optional larger compass rose. Use in place of module or prism, once.

The rear table stays at its original coordinates and radiance. Each other
material has the same area-integrated outward RGB emission as in prism.
"""
from math import atan2, cos, floor, pi, sin, sqrt

from . import module, prism

# Horizontal, vertical, diagonal and valley radii of the front belt, in mm.
RADII = (149.,146.,124.,57.)


def _area(mesh):
    mesh.calc_loop_triangles()
    a = [0.]*len(mesh.materials)
    for tri in mesh.loop_triangles:
        a[tri.material_index] += tri.area
    return a


def _enlarge(mesh, radii):
    # A continuous piecewise linear transform between the sixteen rays of
    # the outline keeps the ridge intersections and straight cuts aligned.
    x,z,d,v = radii
    scale = (x/135.,v/50.,d/100.,v/50.,z/135.,v/50.,d/100.,v/50.)*2
    step = pi/8
    for vert in mesh.vertices:
        p = vert.co
        if p.y>=0 or p.x==p.z==0:
            continue
        i = floor(atan2(p.z,p.x)/step)%16
        a,b = i*step,(i+1)*step
        r = scale[i]*(p.x*sin(b)-p.z*cos(b))/sin(step)
        s = scale[(i+1)%16]*(p.z*cos(a)-p.x*sin(a))/sin(step)
        p.x,p.z = r*cos(a)+s*cos(b),r*sin(a)+s*sin(b)
    mesh.update()


def _contacts(mesh, radii):
    # Shift two end pearls and the four diagonal clevises, including their
    # cable starts. Keep both axial sockets and the four high anchors fixed.
    x,_,d,_ = radii
    for vert in mesh.vertices:
        p = vert.co
        if abs(p.x)>.1:
            p.x += (.001 if p.x>0 else -.001)*(x-135.)
        elif abs(p.x)>.05:
            shift = .001*(d/sqrt(2)-70.7)
            p.x += shift if p.x>0 else -shift
            p.z += shift if p.z>0 else -shift
        else:
            continue
        p.y -= .0022
    mesh.update()


def _apply(group, radii=RADII, equal=True):
    gem = group.objects[module.PREFIX+'Wind rose'].data
    before = _area(gem)
    _enlarge(gem,radii)
    _contacts(group.objects[module.PREFIX+'Tensioners'].data,radii)
    after = _area(gem)
    ratios = {}
    for i,mat in enumerate(gem.materials):
        name = mat.name.removeprefix(module.PREFIX)
        gain = before[i]/after[i] if equal else 1.
        if name!='Table':
            socket = mat.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
            socket.default_value *= gain
        ratios[name] = gain
    x,z,d,v = radii
    return dict(cut='kite',radius=.001*max(radii),frontValleyMm=v,
                horizontalMm=x,verticalMm=z,diagonalMm=d,radianceScale=ratios)


def _balance(group, active):
    """Split the back into equal areas. Shift one eighth of the east half's output."""
    if not active:
        return dict(west=0.,east=0.)
    mesh = group.objects[module.PREFIX+'Wind rose'].data
    east = mesh.materials.find(module.PREFIX+'Table')
    if east<0:
        raise ValueError('Missing planar reverse')
    west = len(mesh.materials)
    m = mesh.materials[east].copy()
    m.name = module.PREFIX+'Table west'
    mesh.materials.append(m)
    for face in mesh.polygons:
        if face.material_index==east and face.center.x<0:
            face.material_index = west
    for i,ratio in ((west,1.125),(east,.875)):
        bsdf = mesh.materials[i].node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Emission Strength'].default_value = module.REAR_GAIN*ratio
    mesh.update()
    return dict(west=module.REAR_GAIN*1.125,east=module.REAR_GAIN*.875)


def build(scene, state="field", *, balance=False):
    """Read the same switches as prism. Add no lights, modifiers or compositor."""
    result = prism.build(scene,state)
    group = scene.collection.children[result['collection']]
    result.update(_apply(group))
    if balance:
        result['tableHalves'] = _balance(group,result['active'])
    return result
