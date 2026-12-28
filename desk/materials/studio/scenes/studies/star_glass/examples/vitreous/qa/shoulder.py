"""Try a lapped return on the real enamel piece. Keep the outside diameter and both seats."""
import numpy as np
from scenes.studies.star_glass.study import AXIS,ZERO,EAST,CENTER
from ..form import land


def profile(z,width,ease):
    # A straight polishing pass between two continuous changes of tangent.
    # Integrate the raised-cosine speed over both eased ends of the pass.
    p=6.54-width
    a=np.clip((z-4.2)/(p-4.2),0.,1.)
    t=np.clip((z-p)/width,0.,1.)
    lead=t<ease
    tail=t>1.-ease
    u=np.clip(np.minimum(t,1.-t)/ease,0.,1.)
    h=ease*.5*(u-np.sin(np.pi*u)/np.pi)
    portion=np.where(lead,h,np.where(tail,1.-ease-h,t-.5*ease))
    level=.366-.0225*(1.-np.cos(np.pi*a))-.321*portion/(1.-ease)
    change=-.0225*np.pi*np.sin(np.pi*a)/(p-4.2)
    change-=.321*.5*(1.-np.cos(np.pi*u))/(width*(1.-ease))
    return level,change


def regrind(objects,grind):
    for k,obj in objects.items():
        if not (k=='equator.face' or k.startswith('equator.number')):
            continue
        mesh=obj.data
        xyz=np.empty((len(mesh.vertices),3),dtype='f')
        idx=np.empty(len(mesh.loops),dtype='i')
        normal=np.empty((len(idx),3),dtype='f')
        mesh.vertices.foreach_get('co',xyz.ravel())
        mesh.loops.foreach_get('vertex_index',idx)
        mesh.corner_normals.foreach_get('vector',normal.ravel())
        v=xyz-np.asarray(CENTER)
        z=v@AXIS
        radial=v-np.outer(z,AXIS)
        r=np.linalg.norm(radial,axis=1)
        radial/=r[:,None]
        h0,m0=land(z,.805)
        h,m=profile(z,*grind)
        mask=(r>165.86)&(z>4.2)&(z<6.54)
        xyz[mask]+=radial[mask]*(h[mask]-h0[mask])[:,None]
        outside=mask[idx]&((normal*radial[idx]).sum(axis=1)>.75)
        u=idx[outside]
        q=radial[u]-np.outer(m[u],AXIS)
        normal[outside]=q/np.linalg.norm(q,axis=1)[:,None]
        mesh.vertices.foreach_set('co',xyz.ravel())
        mesh.update()
        mesh.normals_split_custom_set(normal)
        mesh.update()
