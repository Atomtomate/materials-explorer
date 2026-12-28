"""Read the direction of visible tool marks in native images of one die.

Project a grid of small patches onto the evaluated, unplanished convex
blank. Subtract the broad local reflection with a quadratic per patch.
This is a display measurement. Direction may include reflected edges,
pixels, glare, denoising and sampling as well as the actual brush.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import bpy
import numpy as np
from PIL import Image
from scenes.studies.reading_lamp.examples.fitting import check
from scenes.trial import workshop as w
from .parts import bow,dressed,turn
from .parts.mapping import camera


ROOT=Path(__file__).resolve().parent
RAW=ROOT.parents[4]/'.work/study-reading_lamp/reflector/plates'
GATES={'part':(1336,266,6,1608,1140),'flare':(1433,351,18,1440,1080)}
COVERS=('broadgold','pearl','pearlwipe','dressed','wipe','burnish','cross')
HEIGHTS=np.array([9.,12.,15.,18.,21.,24.])
ANGLES=np.arange(3.5,52.,4.)
STEP=.12
U,V=np.meshgrid(np.arange(-10,11)*STEP,np.arange(-10,11)*STEP)
BASIS=np.stack([np.ones_like(U),U,V,U*V,U**2,V**2],axis=2).reshape(-1,6)


def grid():
    lamp=dressed.experiment(check.setup(),version='dressed')
    bpy.context.view_layer.update()
    shade=turn.parts(lamp)['shade'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    eye,project=camera(shade)
    np.testing.assert_allclose(np.array(shade.matrix_world.translation),[440,230,-70],atol=.0002)
    points,_=bow.body(shade.data)
    rows,n,_=points.shape
    assert (rows,n)==(159,1728)
    np.testing.assert_allclose(points[0,0,1],0,atol=.00001)
    assert points[0,1,1]>0
    z=points[:,0,2]
    r=np.linalg.norm(points[:,:,:2],axis=2).mean(axis=1)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=2).mean(axis=1))]
    a0=np.arctan2(eye[1],eye[0])
    H,A=np.meshgrid(HEIGHTS,ANGLES,indexing='ij')
    H,A=H.reshape(-1,1,1),A.reshape(-1,1,1)
    mean_radius=np.interp(H,z,r)
    along=np.interp(H,z,s)+V
    row=np.interp(along,s,np.arange(rows))
    column=((a0+np.radians(A)+U/mean_radius)*n/(2*np.pi))%n
    i,j=np.floor(row).astype(int),np.floor(column).astype(int)
    assert np.min(i)>0 and np.max(i)<rows-1
    a,b=(row-i)[...,None],(column-j)[...,None]
    def ring(k):
        return points[k,j]*(1-b)+points[k,(j+1)%n]*b
    actual=ring(i)*(1-a)+ring(i+1)*a
    # Small changes in tangential spacing follow the local radius.
    du=np.linalg.norm(actual[:,1:-1,2:]-actual[:,1:-1,:-2],axis=3)
    dv=np.linalg.norm(actual[:,2:,1:-1]-actual[:,:-2,1:-1],axis=3)
    assert np.min(du)>.90*2*STEP and np.max(du)<1.10*2*STEP
    np.testing.assert_allclose(dv,2*STEP,atol=.001)
    offset=np.array([832.,w.HORIZON*936/w.HEIGHT])
    pixel=project(actual)*np.array([1.,-1.])+offset
    # Compare against the actual workshop camera at three corners.
    for index in [(0,0,0),(62,9,10),(-1,-1,-1)]:
        expected=np.array(w.project(shade.matrix_world@w.V(actual[index])))*[1664,936]
        np.testing.assert_allclose(pixel[index],expected,atol=.0001)
    return pixel,du,dv,A.ravel()


def analyse(y,du,dv):
    raw=y.reshape(len(y),-1)
    fit=np.linalg.lstsq(BASIS,raw.T,rcond=None)[0]
    detail=(raw-(BASIS@fit).T).reshape(y.shape)
    # The five-point derivative reduces angular bias on short waves.
    x=detail[:,2:-2,:]
    v=detail[:,:,2:-2]
    dx=(8*(x[:,:,3:-1]-x[:,:,1:-3])-(x[:,:,4:]-x[:,:,:-4]))/6
    dy=(8*(v[:,3:-1]-v[:,1:-3])-(v[:,4:]-v[:,:-4]))/6
    x=dx/np.broadcast_to(du,(len(y),19,19))[:,1:-1,1:-1]
    v=dy/np.broadcast_to(dv,(len(y),19,19))[:,1:-1,1:-1]
    def mean(a):
        return a.mean(axis=(1,2))
    uu,vv,uv=mean(x*x),mean(v*v),mean(x*v)
    angle=.5*np.degrees(np.arctan2(-2*uv,vv-uu))
    coherence=np.hypot(vv-uu,2*uv)/(vv+uu)
    return np.sqrt(mean(detail*detail)),angle,coherence


def selftest():
    angle=np.array([0.,15.,-20.,90.])[:,None,None]
    theta=np.radians(angle)
    signal=4*np.sin((V*np.cos(theta)-U*np.sin(theta))*2*np.pi/.92)
    y=203+51*U+8*V+1.4*V*U+signal
    rms,a,c=analyse(y,2*STEP,2*STEP)
    assert np.min(c)>.98 and np.min(rms)>2.58
    assert np.max(abs(a[:3]-angle[:3,0,0]))<.45
    assert abs(abs(a[3])-90)<.1


def sample(data,px):
    x,y=(px-.5).transpose(3,0,1,2)
    j,i=np.floor(x).astype(int),np.floor(y).astype(int)
    assert j.min()>=0 and i.min()>=0
    assert j.max()+1<data.shape[1] and i.max()+1<data.shape[0]
    a,b=x-j,y-i
    return (data[i,j]*(1-a)+data[i,j+1]*a)*(1-b)+(data[i+1,j]*(1-a)+data[i+1,j+1]*a)*b


def read(name,archive):
    assert re.fullmatch(r'[a-z0-9-]+-(part|flare)-[a-z]+',name)
    _,gate,version=name.rsplit('-',2)
    assert version in COVERS,'Only unplanished convex trials have this geometry'
    x0,y0,scale,width,height=GATES[gate]
    path=ROOT/'evidence'/(name+'.webp') if archive else RAW/(name+'.png')
    if not archive:
        record=json.loads(path.with_suffix('.json').read_text(encoding='utf-8'))
        assert record['pngSHA256']==sha256(path.read_bytes()).hexdigest()
        assert record['rect'][:2]==[x0,y0] and record['factor']==scale
        assert record['settings']['angleDeg']==0 and record['settings']['shade']=='bell'
    with Image.open(path) as im:
        assert im.size==(width,height)
        luma=np.array(im.convert('RGB'))@np.array([.2126,.7152,.0722])
    return luma,np.array([x0,y0]),scale


def report(args):
    selftest()
    pixel,du,dv,azimuth=grid()
    print('WebP' if args.saved else 'PNG','· 2.4 mm tiles · residual Y′ RMS, absolute angle (°), coherence')
    for name in args.names:
        data,origin,scale=read(name,args.saved)
        sample_y=sample(data,(pixel-origin)*scale)
        y,a,c=analyse(sample_y,du,dv)
        assert np.isfinite(y+a+c).all()
        for region,take in [('body',azimuth>0),('right',azimuth>=27.)]:
            def quant(x):
                return '/'.join(f'{v:.3f}' for v in np.percentile(x[take],[50,90]))
            print(name,region,int(take.sum()),'p50/p90',quant(y),quant(abs(a)),quant(c))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names',nargs='+')
    parser.add_argument('--saved',action='store_true')
    report(parser.parse_args())
