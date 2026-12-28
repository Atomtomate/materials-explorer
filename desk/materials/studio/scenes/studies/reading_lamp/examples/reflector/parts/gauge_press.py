"""Form and surface measurements in the original registered eye.

All errors refer to the smooth blank before optional hand working.
The visible-area weighting uses local projected area without occlusion.
"""
import bpy
import numpy as np
from scenes.studies.reading_lamp.examples.fitting import check
from . import camber,press,turn,dome,edge as sheet,planish
from .mapping import camera,centre,delta,measures,norm,unit,map_stretch


def band(shade):
    p=dome.coordinates(shade.data)
    j,=np.nonzero((abs(p[:,2]-4)<.00001)&(p[:,0]>48)&(abs(p[:,1])<.00001))[0]
    start=j+dome.STEPS
    end=start+(sheet.N-1)*3*dome.STEPS
    return p[start:end].reshape(sheet.N-1,3*dome.STEPS,3).astype(float)


def mid(model):
    s,h,r,_=sheet.path(model,sheet.N*2)
    a=np.linspace(0,np.pi*2,6*dome.STEPS,endpoint=False)[1::2]
    reach=np.sin(s[1::2]/s[-1]*np.pi)**2
    radius=r[1::2,None]+reach[:,None]*(.038*np.cos(3*a+.29)+.019*np.sin(7*a+.45))
    return np.stack((radius*np.cos(a),radius*np.sin(a),
                     np.broadcast_to(h[1::2,None],radius.shape)),axis=-1)


def inspect(version,model):
    root=press.experiment(check.setup(),version=version)
    shade=turn.parts(root)['shade']
    bpy.context.view_layer.update()
    calc=shade.evaluated_get(bpy.context.evaluated_depsgraph_get())
    eye,project=camera(calc)
    v=band(calc)
    front,back=sheet.sheets(model)
    np.testing.assert_allclose(v,front[1:-1],atol=.00001)
    _,h,_,theta=sheet.path(model)
    print('Angles from axis', np.round(np.degrees(theta[[0,-1]]),3))
    assert np.min(np.diff(theta))>0.
    # Check the measured bead between two concentric chains. Use the
    # actual short chords on the reverse face, including its lower lead.
    blank=dome.coordinates(calc.data)
    j,=np.nonzero((abs(blank[:,2]-4)<.00001)&(blank[:,0]>48)&(abs(blank[:,1])<.00001))[0]
    start=j-24*dome.STEPS
    end=j+(1+(sheet.N-1)*3+7+41+23)*dome.STEPS
    outer=blank[start:j+1:dome.STEPS][:,[0,2]].astype(float)
    inside=blank[end-25*dome.STEPS:end+1:dome.STEPS][:,[0,2]].astype(float)
    assert abs(outer[0,1]-2.35)<.00001 and abs(inside[-1,1]-1.84)<.00001
    u=np.diff(inside,axis=0)
    w=outer[:,None,:]-inside[:-1]
    t=np.clip((w*u).sum(-1)/(u*u).sum(-1),0,1)
    clearance=np.linalg.norm(w-u*t[:,:,None],axis=-1).min(-1)
    print('Bead wall section limits',np.round([clearance.min(),clearance.max()],6))
    assert clearance.min()>.78
    assert clearance.max()<.81
    # Chord spacing across the pressure bead is measured separately.
    bead,rev=sheet.land(theta[0])
    np.testing.assert_allclose(bead[:,0,:][:,[0,2]],outer,atol=.00001)
    slope=np.diff(outer,axis=0)
    lengths=np.linalg.norm(slope,axis=1)
    k=np.diff(np.unwrap(np.arctan2(-slope[:,0],slope[:,1])))*2/(lengths[:-1]+lengths[1:])
    print('Smallest bead bending radius',round(float(1./np.max(abs(k))),6),'mm')
    exact=mid(model)[1:-1]
    across,rise=delta(v)
    area=np.cross(across,rise)
    n=unit(area)
    cos=np.sum(n*unit(eye-exact),axis=-1)
    mask=cos>0
    weight=cos*norm(area)/norm(eye-exact)**2
    err=[]
    for a,b in [(v[:-1],v[1:]),(v[1:],v[:-1])]:
        offset=.5*(a+np.roll(b,-1,axis=1))-exact
        err.append(abs((offset*n).sum(axis=2)))
    e=np.maximum(*err)
    shift=norm(project(exact+n*e[...,None])-project(exact))
    def report(key,p):
        print(key,measures(p[mask],weight[mask]))
    report('Chord error (mm)',e)
    for k in (6,18):
        report(f'Projected {k}x (pixels)',shift*k)
    map_stretch(v,mask,weight)
    # Copy the same unaltered shoulder into the struck variant.
    del calc
    print(planish.apply(shade))
    bpy.context.view_layer.update()
    q=band(shade.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    close=norm(q-back[1:-1])
    print('Corresponding points on formed metal and inner stock',np.round([close.min(),close.max()],6))
    assert close.min()>.75
    normal=unit(np.cross(*delta(q)))
    angle=np.degrees(np.arccos(np.clip(np.sum(normal*n,axis=-1),-1,1)))
    report('Change in normal after planishing (degrees)',angle)


if __name__=='__main__':
    import sys
    for name in sys.argv[1:] or ['broad']:
        assert name in camber.CASES
        inspect(name+'gold',name)
