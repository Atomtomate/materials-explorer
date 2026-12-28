"""Short analytic guide to stretching and reversals of fixed room lights.

The rectangular emitters are taken from the saved stage fixture. This
is a pure reflection test through the actual camera. Ignore occlusion,
weights, sampled environment and lacquer. Compare with a raster plate.
"""
import json
from pathlib import Path
import numpy as np
from . import drawn,meridian

EYE=np.array([0.,310.,1200.])
CENTER=np.array([440.,230.,-70.])
AXIS=np.array([.28,.95,-.14])
AXIS/=np.linalg.norm(AXIS)
Z=np.array([0.,0.,1.])
v=np.cross(Z,AXIS)
K=np.cross(v,np.eye(3)).T
TURN=np.eye(3)+K+K@K/(1+Z@AXIS)
LOCAL=(EYE-CENTER)@TURN


def normalized(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)


def fixtures(path):
    record=json.loads(Path(path).read_text())
    assert record['rect']==[1336,266,268,190]
    lights=record['fixture']['lights']
    for name,(u,kind,p,w,h,rgb) in lights.items():
        if kind!='AREA' or p<=0:
            continue
        T=np.asarray(u)
        yield name,((T[:3,3]-CENTER)@TURN,T[:3,:3].T@TURN,w,h)


def window(ray,p,fixture):
    c,R,w,h=fixture
    r=ray@R.T
    start=(p-c)@R.T
    den=r[:,:,2]
    tau=np.divide(-start[:,:,2],den,out=np.zeros_like(den),where=den>1e-8)
    xy=(start+tau[:,:,None]*r)[:,:,:2]
    gap=1-np.max(abs(xy/(np.array([w,h])*.5)),axis=2)
    return np.where(tau>0,gap,-1)


def project(data):
    h,r,m=data
    rows=len(h)
    a=np.linspace(-78,78,625)*np.pi/180+np.arctan2(LOCAL[1],LOCAL[0])
    def lathe(z,r):
        return np.stack((r[:,None]*np.cos(a),r[:,None]*np.sin(a),np.broadcast_to(z[:,None],(rows,len(a)))),axis=-1)
    p=lathe(h,r)
    n=normalized(lathe(-m,np.ones(rows)))
    v=normalized(p-LOCAL)
    den=np.sum(v*n,axis=2)
    ray=v-2*den[:,:,None]*n
    pos=p@TURN.T+CENTER
    scale=1750/(1200-pos[:,:,2])
    x=6*((836+pos[:,:,0]*scale)*(1664/1672)-1336)
    y=6*((300+(310-pos[:,:,1])*scale)*(936/940.5)-266)
    return (ray,p,x,y,den)


def trace(data,names=('Rim.001','Vault','Desk sky'),size=85):
    fixture=Path('.work/study-reading_lamp/reflector/plates/dawn-part-cut.json')
    lights=dict(fixtures(fixture))
    h,r,m=data
    # Uniform height here for a compact screen profile.
    z=np.linspace(4.01,34.49,size)
    t=np.interp(z,h,r)
    g=np.interp(z,h,m)
    ray,p,x,y,v=project((z,t,g))
    columns=[]
    for name in names:
        score=window(ray,p,lights[name])
        out={}
        for i,k in enumerate(z):
            found=np.flatnonzero((score[i]>0)&(v[i]<0))
            if len(found)==0:
                continue
            q=np.stack((x[i],y[i]),axis=1)
            ranges=np.split(found,1+np.flatnonzero(np.diff(found)>1))
            out[round(float(k),3)]=[(q[r[0]].round(2).tolist(),q[r[-1]].round(2).tolist()) for r in ranges]
        columns.append(out)
    return dict(zip(names,columns))


def from_die(key):
    if key=='fair':
        return meridian.trace(drawn.TOOLS,2001,9,8.)
    if key=='cut':
        from . import dome
        return np.asarray(list(dome.cubic_c2(drawn.TOOLS,50))).T[:3]
    return drawn.profile(*drawn.CASES[key])


if __name__=='__main__':
    import sys
    for name in sys.argv[1:]:
        data=from_die(name)
        test=trace(data,size=32)
        row=[]
        print(name)
        for h,runs in test['Rim.001'].items():
            for a,b in runs:
                row.append(np.r_[h,(np.asarray(a)+b)/2,abs(a[0]-b[0])])
        print(np.rint(row).astype(int).T)
