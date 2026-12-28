"""Convex draw between the existing enamel rails and the bearing cap.

At h=4 the old tool pressed in nearly a millimetre. Let its first land
follow the shallow slope of the top rail. The two faces of the blank
stay 0.80 mm apart in the meridian, before any planishing.
"""
import numpy as np
from . import camber,dome,drawn

STEP=dome.STEPS
N=160


def path(model,n=N):
    z,r,m=camber.profile(*camber.CASES[model])
    theta=np.arctan(-m)
    ds=np.hypot(np.diff(z),np.diff(r))
    s=np.r_[0,np.cumsum(ds)]
    curvature=abs(np.diff(theta))/ds
    # Shorter chords where the tangent changes fastest. Keep a minimum
    # sampling rate over the wide crown for small working marks.
    q=np.r_[0,np.cumsum(ds*np.sqrt(curvature+.019))]
    distance=np.interp(np.linspace(0,q[-1],n+1),q,s)
    return tuple(np.interp(distance,s,v) for v in (s,z,r,theta))


def sheets(model):
    s,h,r,theta=path(model)
    a=np.linspace(0,np.pi*2,3*STEP,endpoint=False)
    # A very small eccentricity of the chuck is shared by both faces.
    run=np.sin(s/s[-1]*np.pi)**2
    r=r[:,None]+run[:,None]*(.038*np.cos(3*a+.29)+.019*np.sin(7*a+.45))
    def ring(sheet):
        radius=r-sheet*np.cos(theta[:,None])
        height=h-sheet*np.sin(theta)
        return np.stack((radius*np.cos(a),radius*np.sin(a),
                         np.broadcast_to(height[:,None],radius.shape)),axis=-1)
    first,back=ring(0),ring(.8)
    np.testing.assert_allclose(np.linalg.norm(first-back,axis=2),.8,atol=.000001)
    return first,back


def land(angle,weight=.048):
    """Coin a low, tangent bead before the wide convex draw. Use the same
    24 intervals as the original stamp. Rotate the inner face to follow
    the new outer normal rather than translating the entire first ring.
    """
    t=np.arange(25)/24
    c,s=np.cos(angle),np.sin(angle)
    L=1.65/c
    u=t*(1.-t)
    y=weight*64*u**3
    slope=weight*192*u**2*(1.-2.*t)/L
    h=2.35+t*L*c+y*s
    r=50.38-t*L*s+y*c
    a=angle-np.arctan(slope)
    def spin(z,r):
        q=2*np.pi*np.arange(STEP)/STEP
        qx=r[:,None]*np.cos(q)
        return np.stack((qx,r[:,None]*np.sin(q),np.broadcast_to(z[:,None],qx.shape)),axis=-1)
    profile=spin(h,r)
    # The interstitial return had 23 intermediate samples. Leave the
    # original bottom ring untouched. The land carries a short lead
    # down to that ring from the start of the stamp.
    b=h-.8*np.sin(a)
    k=r-.8*np.cos(a)
    assert np.all(np.diff(b)>0)
    return profile,spin(b,k)


def sample(shade,model):
    _,_,j,tool=dome.rings(shade.data)
    if tool[0]!=(4.,48.76):
        return dome.sample(shade,'plain')
    np.testing.assert_allclose(tool,drawn.TOOLS,atol=.0001)
    dome.sample(shade,'plain',3,N//10)
    data=shade.data
    xyz=dome.coordinates(data)
    front,back=sheets(model)
    i=(j+1)*STEP
    end=i+(len(front)-2)*3*STEP
    inner=end+7*STEP
    # Recut the start ring and check the new land against its two fixed
    # lower neighbours. The top still closes on the original boundary.
    start=i-25*STEP
    lower=inner+41*STEP
    lo,rev=land(np.radians(camber.CASES[model][0]))
    np.testing.assert_allclose(xyz[start:start+STEP],lo[0],atol=1e-5)
    np.testing.assert_allclose(front[0,::3],lo[-1],atol=1e-5)
    np.testing.assert_allclose(back[0,::3],rev[-1],atol=1e-5)
    assert abs(float(xyz[lower+23*STEP,2])-1.84)<.00001
    xyz[start:i]=lo.reshape(-1,3)
    # Reuse the initial point of the inside offset and omit the first
    # interior sample. The next fixed point going down is at h=1.84 mm.
    xyz[lower:lower+23*STEP]=np.delete(rev[:-1],1,axis=0)[::-1].reshape(-1,3)
    np.testing.assert_allclose(front[-1,::3],xyz[end:end+STEP],atol=1e-5)
    xyz[i:end]=front[1:-1].reshape(-1,3)
    xyz[inner:inner+41*STEP]=back[::-4,::3].reshape(-1,3)
    data.vertices.foreach_set('co',xyz.ravel())
    marks=np.empty(len(xyz),dtype='f')
    a=data.attributes[dome.LENGTH]
    a.data.foreach_get('value',marks)
    marks[start:i]=dome.length(lo).ravel()
    d=dome.length(front)+marks[i-STEP:i].mean()
    marks[i:end]=d[1:-1].ravel()
    marks[end:end+STEP]=d[-1,::3]
    marks[end+STEP:end+2*STEP]=d[-1,::3]+np.linalg.norm(xyz[end+STEP:end+2*STEP]-xyz[end:end+STEP],axis=1)
    a.data.foreach_set('value',marks)
    data.update()


def measure(model):
    s,z,r,theta=path(model,N*24)
    ds=np.diff(s)
    k=np.diff(theta)/ds
    i=np.arange(0,len(s),24)
    j=12+i[:-1]
    q=np.diff(r[i])/np.diff(z[i])
    d=abs((r[j]-r[i[:-1]])-q*(z[j]-z[i[:-1]]))/np.hypot(1.,q)
    print(model,'lowest sweep at h',round(float(z[np.argmin(theta)]),3),
          'length',round(float(s[-1]),3),'tool radii',np.round([1/k.max(),1/k.min()],3),
          'station miss (mm)',np.round(np.interp(drawn.TOOLS[:,0],z,r)-drawn.TOOLS[:,1],3),
          'chord deviation (µm)',np.round(np.percentile(d*1000,[50,95,100]),3))
    assert np.all(q<0) and np.all(np.diff(z)>0)


if __name__=='__main__':
    import sys
    for model in sys.argv[1:]:
        measure(model)
