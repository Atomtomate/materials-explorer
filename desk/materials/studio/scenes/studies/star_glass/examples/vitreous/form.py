"""Form the polished upper return without moving a single graduation."""
import numpy as np
from math import pi
from scenes.studies.star_glass.study import AXIS,CENTER
from scenes.studies.star_glass.lettering import rise,slope


def land(z,width):
    """Radial displacement and dr/dz for a two-radius grinding pass."""
    if not width:
        return rise(z),slope(z)
    z=np.asarray(z)
    # First remove 45 µm in a broad roll. The second pass rounds the
    # last 321 µm in the unlettered margin. Tangents agree at both ends.
    end=6.54
    shoulder=end-width
    w1=shoulder-4.2
    a=np.clip((z-4.2)/w1,0.,1.)
    b=np.clip((z-shoulder)/width,0.,1.)
    h=.366-.0225*(1-np.cos(pi*a))-.1605*(1-np.cos(pi*b))
    grad=-.0225*pi*np.sin(pi*a)/w1-.1605*pi*np.sin(pi*b)/width
    return np.where(z<=4.2,rise(z),h),np.where(z<=4.2,slope(z),grad)


def contour(vertices,idx,normals,width):
    # Derive the new section from the original vertex coordinates. Roll
    # both the opening and the fill by exactly the same radial displacement.
    offsets=vertices-np.array(CENTER)
    height=offsets@AXIS
    radial=offsets-np.outer(height,AXIS)
    r=np.linalg.norm(radial,axis=1)
    radial=radial/r[:,None]
    h,dh=land(height,width)
    move=(r>165.86)&(height>4.2)&(height<6.6)
    vertices[move]+=radial[move]*(h[move]-rise(height[move]))[:,None]
    top=move[idx] & ((normals*radial[idx]).sum(axis=1)>.91)
    ids=idx[top]
    outward=radial[ids]-np.outer(dh[ids],AXIS)
    normals[top]=outward/np.linalg.norm(outward,axis=1)[:,None]


def numbers(objects,width):
    for key,obj in objects.items():
        if not key.startswith('equator.number'):
            continue
        mesh=obj.data
        vertices=np.empty((len(mesh.vertices),3),dtype='f')
        idx=np.empty(len(mesh.loops),dtype='i')
        normal=np.empty((len(idx),3),dtype='f')
        mesh.vertices.foreach_get('co',vertices.ravel())
        mesh.loops.foreach_get('vertex_index',idx)
        mesh.corner_normals.foreach_get('vector',normal.ravel())
        contour(vertices,idx,normal,width)
        mesh.vertices.foreach_set('co',vertices.ravel())
        mesh.update()
        mesh.normals_split_custom_set(normal)
        mesh.update()

