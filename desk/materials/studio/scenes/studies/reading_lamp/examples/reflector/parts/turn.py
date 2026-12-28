"""Solid meridians, stored as height, radius and stock to the next ring."""
from math import hypot, tau
import bpy
import numpy as np
from scenes.studies.reading_lamp.examples.fitting.hardware import mesh


def branch(parent,key,slot,label):
    obj=bpy.data.objects.new(label,bpy.data.meshes.new(key))
    for section in parent.users_collection:
        section.objects.link(obj)
    obj.parent=parent.parent
    obj.rotation_mode='QUATERNION'
    obj.rotation_quaternion=parent.rotation_quaternion.copy()
    obj.location=parent.location.copy()
    obj['partId']=key
    obj['slotId']=slot
    return obj


def profile(obj,rows,stock,count=256,*,hollow=False,shift=None,sharp=38):
    """Sweep a path through complete circles or through one shared pole.
    Follow the outside from mouth to crown. A hollow path closes on itself.
    Shift translates each ring before spinning about a parallel axis.
    """
    t=tau*np.arange(count)/count
    unit=np.column_stack([np.cos(t),np.sin(t),np.zeros(count)])
    offsets=[]
    p=[]
    patches=[]
    materials=[]
    ix=0
    for j,(h,r,_) in enumerate(rows):
        assert r>=0
        ring=unit*r if r>0 else np.zeros((1,3))
        ring[:,2]=h
        if shift is not None:
            ring+=np.asarray(shift(j),dtype=float)
        p.append(ring)
        offsets.append(np.arange(ix,ix+len(ring)))
        ix+=len(ring)
    for j in range(len(rows) if hollow else len(rows)-1):
        a,b=offsets[j],offsets[(j+1)%len(rows)]
        if len(a)==1:
            assert len(b)>1
            q=np.stack((np.repeat(a,count),np.roll(b,-1),b),axis=1)
        elif len(b)==1:
            q=np.stack((a,np.roll(a,-1),np.repeat(b,count)),axis=1)
        else:
            q=np.stack((a,np.roll(a,-1),np.roll(b,-1),b),axis=1)
        patches.extend(q.tolist())
        materials.extend([rows[j][2]]*count)
    if not hollow:
        if len(offsets[0])>1:
            patches.append(offsets[0][::-1].tolist())
            materials.append(rows[0][2])
        if len(offsets[-1])>1:
            patches.append(offsets[-1].tolist())
            materials.append(rows[-1][2])
    return mesh(obj,np.vstack(p).tolist(),patches,stock,materials,sharp)


def section(vertices,steps):
    """Cubic Bezier stations in the r,h plane, including their first derivative."""
    a,b,c,d=np.asarray(vertices,dtype=float)
    for i in range(steps+1):
        t=i/steps
        s=1-t
        r,h=(s**3*a+3*s*s*t*b+3*s*t*t*c+t**3*d)
        dr,dh=(s*s*(b-a)+2*s*t*(c-b)+t*t*(d-c))
        length=hypot(dr,dh)
        yield r,h,dr/length,dh/length


def parts(root):
    return {o['partId']:o for o in root.children_recursive if o.get('partId')}
