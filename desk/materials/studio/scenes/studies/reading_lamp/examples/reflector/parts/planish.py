"""A finish trial on an actual spun sheet.

Retain a very shallow witness of a round, polished hammer after the
broad facets have been rubbed back. A row is never repeated around the
blank and no camera coordinates enter the deformation.
"""
from math import ceil,cos,pi,sin,tau
import numpy as np
from . import dome

CONTACT='Planishing witness'


def contacts(s,r,n,seed):
    """Deterministic, overlapping smooth strikes in tool coordinates."""
    rng=np.random.default_rng(seed)
    depth=np.zeros((len(s),n))
    touched=np.zeros_like(depth)
    number=0
    z=2.15
    while z<s[-1]-1:
        radius=np.interp(z,s,r)
        total=round(tau*radius/rng.uniform(1.95,2.38))
        phase=rng.random()*tau
        for i in range(total):
            a=phase+tau*(i+rng.uniform(-.31,.31))/total
            centre=z+rng.uniform(-.54,.54)+sin(3*a+phase)*.24
            if centre<1.6 or centre>s[-1]-1.5:
                continue
            # Circular tool held just off the normal. Single taps merge
            # in shallow bands. A few nearly disappear under the buff.
            R=rng.uniform(1.76,2.34)
            H=R*rng.uniform(.77,.96)
            psi=rng.uniform(-.86,.86)
            strength=rng.uniform(.008,.025)*(.78+.18*sin(5*a+z*.51))
            if rng.random()<.14:
                strength*=.21
            step=tau*radius/n
            j=ceil(R/step)+1
            q=a*n/tau
            near=np.arange(int(q)-j,int(q)+j+1)
            u=step*(near-q)
            row=np.flatnonzero(abs(s-centre)<R)
            v=s[row,None]-centre
            index=np.ix_(row,near%n)
            d=((u*cos(psi)-v*sin(psi))/R)**2+((u*sin(psi)+v*cos(psi))/H)**2
            # The centre and shoulder are tangent. Compact support gives
            # a zero derivative at the edge of every residual impression.
            q=np.maximum(0.,1-d)
            mark=q**3*(1-2.5*d)
            depth[index]-=strength*mark
            touched[index]=np.maximum(touched[index],q*q*strength/.025)
            number+=1
        z+=rng.uniform(1.42,1.91)
    return depth,touched,number


def apply(shade,scale=.84,seed=24193):
    data=shade.data
    xyz=dome.coordinates(data)
    station,=np.nonzero((abs(xyz[:,2]-4)<.00001)&(xyz[:,0]>48)&(abs(xyz[:,1])<.00001))[0]
    count=int(station//dome.STEPS)
    assert count*dome.STEPS==station
    first=station+dome.STEPS
    n=3*dome.STEPS
    # The earlier die has 352 full rings. Only its 39 intermediate
    # shoulder rings have changed sampling.
    rows=(len(xyz)-(352-39)*dome.STEPS)//n
    assert rows in (119,159)
    last=first+rows*n
    a=xyz[first:last].reshape(rows,n,3).astype(float)
    r=np.linalg.norm(a[:,:,:2],axis=2).mean(axis=1)
    z=a[:,:,2].mean(axis=1)
    s=np.r_[0,np.cumsum(np.hypot(np.diff(r),np.diff(z)))]
    tangent=np.roll(a,-1,axis=1)-np.roll(a,1,axis=1)
    rise=np.gradient(a,s,axis=0)
    normal=np.cross(tangent,rise)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    gap,witness,total=contacts(s,r,n,seed)
    # Ease to zero before the collar, the lower seal and the spun ridge.
    def ramp(x):
        x=np.clip(x,0,1)
        return x*x*(3-2*x)
    keep=ramp((s-1.6)/4.2)*ramp((s[-1]-1.85-s)/4.1)
    if rows==159:
        keep*=ramp((abs(s-31.57)-3.08)/2.4)
    gap*=keep[:,None]*scale
    witness*=keep[:,None]
    before=np.array(a)
    a+=normal*gap[:,:,None]
    xyz[first:last]=a.reshape(-1,3)
    data.vertices.foreach_set('co',xyz.ravel())
    paint=np.zeros(len(xyz),dtype='f')
    paint[first:last]=witness.ravel()
    data.attributes.new(CONTACT,'FLOAT','POINT').data.foreach_set('value',paint)
    data.update()
    assert abs(gap).max()<.05
    assert np.array_equal(a[[0,-1]],before[[0,-1]])
    return dict(taps=total,changeMicrons=np.round(np.percentile(abs(gap)*1000,[50,95,100]),3).tolist(),
                signedMicrons=np.round([gap.min()*1000,gap.max()*1000],3).tolist())
