"""Where can the dial's two ideal surfaces see the actual dawn panels?"""
import json
import subprocess
import bpy  # Load mathutils before importing the instrument frame.
import numpy as np
from scenes.studies.star_glass.study import AXIS,ZERO,EAST,CENTER
from scenes.trial.workshop import EYE
from .study import IOR


def unit(v):
    return v/np.linalg.norm(v,axis=-1,keepdims=True)


def refract(v,normal,ratio):
    # Vector points away from the face. Keep the positive normal root.
    tangential=(v-(v@normal)[...,None]*normal)*ratio
    power=1.-np.sum(tangential*tangential,axis=-1,keepdims=True)
    return tangential+normal*np.sqrt(np.maximum(0.,power)),power[...,0]>=0.


def hit(p,rays,light):
    centre=np.asarray(light['at'])
    normal=unit(centre-light['target'])
    up=(0,1,0) if abs(normal[1])<.99999 else (0,0,1)
    right=unit(np.cross(up,normal))
    vertical=np.cross(normal,right)
    d=rays@normal
    t=np.dot(centre-p,normal)/np.where(d>0,d,1.)
    offset=p+t[:,None]*rays-centre
    size=light['size']
    return (d>0)&(t>0)&(abs(offset@right)<size[0]/2)&(abs(offset@vertical)<size[1]/2)


def main():
    job="const M=require('./scenes/model'); console.log(JSON.stringify(M.resolve(M.create('06:15','off')).rig))"
    rig=json.loads(subprocess.check_output(['node','-e',job]))
    # 40° lies 14° east of the physical zero in this room.
    angle=np.radians(14.)
    radial=unit(np.cos(angle)*np.asarray(ZERO)+np.sin(angle)*np.asarray(EAST))
    axis=unit(np.asarray(AXIS))
    degrees=np.arange(-400,421)/10.
    normal=unit(radial+np.tan(np.radians(degrees))[:,None]*axis)
    for buried,h in ((False,5.4),(True,-5.4),(True,2.1)):
        outer=radial
        if h==2.1:
            incline=.183*np.pi/5.6*np.sin(np.pi*(h+1.4)/5.6)
            outer=unit(radial-incline*axis)
        p=np.asarray(CENTER)+166*radial+h*axis
        view=unit(np.asarray(EYE)-p)
        if buried:
            view,_=refract(view,outer,1/IOR)
        rays=2.*(normal@view)[:,None]*normal-view
        valid=np.ones(len(rays),dtype=bool)
        if buried:
            valid=rays@outer>0
            rays,escaped=refract(rays,outer,IOR)
            valid&=escaped
        print('Silver under the glass' if buried else 'Outer glaze','at',h,'mm')
        for panel in rig['panels']:
            mask=valid&hit(p,rays,panel)
            if np.any(mask):
                print(panel['name'],degrees[mask].min(),degrees[mask].max(),'degrees')
    print('Ideal directions only. Occlusion, beam spread, glass travel and luminance are excluded.')


if __name__=='__main__':
    main()

