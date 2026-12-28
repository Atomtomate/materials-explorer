"""Form and surface measurements in the original registered eye.

All errors refer to the smooth blank before optional hand working.
The visible-area weighting uses local projected area without occlusion.
"""
import bpy
import numpy as np
from scenes.studies.reading_lamp.examples.fitting import check
from . import turning,turn,dome,sheet,planish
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
    root=turning.experiment(check.setup(),version=version)
    shade=turn.parts(root)['shade']
    bpy.context.view_layer.update()
    calc=shade.evaluated_get(bpy.context.evaluated_depsgraph_get())
    eye,project=camera(calc)
    v=band(calc)
    front,back=sheet.sheets(model)
    np.testing.assert_allclose(v,front[1:-1],atol=.00001)
    _,h,_,theta=sheet.path(model)
    print('Inflection height',round(float(h[theta.argmin()]),4),'mm')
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
    inspect('arcgold','arc')
