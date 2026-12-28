"""Alternative to a single layered BSDF. A recessed silvered carrier
beneath a refracting blue face. All original exterior positions are kept.
"""
from math import tau
import numpy as np
from .engraving import Layer
from .hardware import mesh


def outer(material,approximate):
    g=Layer(material,'Blue glass · two interfaces')
    q=g.linear(g.h,1/3.21,1.60/3.21)
    field=g.noise(4.09,2.4,distortion=.24)
    crown=g.linear(g.mul(q,q),-1,1,True)
    depth=g.add(g.mul(crown,.56),g.mul(field,.75))
    # Approximate bulk colour as attenuation per crossing, twice for
    # a path from the exterior to the metal and back. No emissive cues.
    hue=g.mix(g.linear(depth,1,-.23,True),(.174,.336,.559,1),(.083,.153,.342,1))
    glass=g.node('BsdfGlass')
    g.wire(glass.inputs['Color'],hue)
    g.wire(glass.inputs['IOR'],1.51)
    g.wire(glass.inputs['Roughness'],g.mul(g.source('Coat Roughness'),.69))
    g.wire(glass.inputs['Normal'],g.source('Coat Normal'))
    shader=glass.outputs[0]
    if approximate:
        # Diagnostic only. Direct-light sampled shadow paths use a straight
        # tinted crossing. Camera and specular paths keep their refraction.
        shadow=g.node('LightPath').outputs['Is Shadow Ray']
        straight=g.node('BsdfTransparent',hue).outputs[0]
        shader=g.node('MixShader',shadow,shader,straight).outputs[0]
    g.wire(g.out.inputs['Surface'],shader)
    return g.material


def backing(material):
    # The previously generated engraved normal is now carried by the metal
    # instead of the diffuse/metal base at the glass surface.
    g=Layer(material,'Silver under cobalt')
    g.fixed('Base Color',(.734,.755,.776,1))
    g.fixed('Coat Weight',0)
    g.fixed('Metallic',1.)
    g.fixed('Roughness',.333)
    return g.material


def band(parts,approximate=False):
    """Keep the original shell closed. A second closed island lies behind
    the clear field, extending 0.12 mm under the edge of each solid land.
    Its air-facing side is the reflecting face of the recessed carrier.
    """
    wall=parts['shade']
    old=wall.data
    slots=list(old.materials)
    index,=[i for i,s in enumerate(slots) if 'Flinqué' in s.name or 'Glass return' in s.name]
    slots.append(backing(slots[index]))
    slots[index]=outer(slots[index],approximate)
    n=576
    assert len(old.vertices)%n==0 and len(old.vertices)==len(old.polygons)
    v=np.empty((len(old.vertices),3),dtype='f')
    old.vertices.foreach_get('co',v.ravel())
    ix=np.empty((len(old.polygons),4),dtype='i')
    old.polygons.foreach_get('vertices',ix.ravel())
    ids=np.empty(len(old.polygons),dtype='i')
    old.polygons.foreach_get('material_index',ids)
    z=np.linspace(-4.93,1.73,37)
    a=tau*np.arange(n)/n
    rays=np.array([np.cos(a),np.sin(a),np.zeros(n)]).T
    r=51-.25*z-.123+.062*(1-((z+1.6)/3.33)**2)
    wall_z=np.r_[z,z[::-1]]
    rr=np.r_[r,r[::-1]-.041]
    foil=np.concatenate([radius*rays+(0,0,h) for h,radius in zip(wall_z,rr)])
    inds=(len(v)+np.arange(len(foil))).reshape(-1,n)
    nxt=np.roll(inds,-1,axis=1)
    quads=np.stack([inds,nxt,np.roll(nxt,-1,axis=0),np.roll(inds,-1,axis=0)],axis=-1).reshape(-1,4)
    indices=np.r_[ids,np.full(len(quads),len(slots)-1,dtype='i')]
    mesh(wall,np.vstack([v,foil]).tolist(),np.vstack([ix,quads]).tolist(),slots,indices,37)
