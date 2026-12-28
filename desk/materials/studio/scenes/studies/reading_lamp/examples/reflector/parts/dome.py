"""Only the outside shoulder of the spun bell. Native millimetre meridians.

A higher sampling of the same die is a distinct experiment from taking
out the broad flutes. Neither pass moves the blue glass, its backing,
the rolled lower assembly, the socket, or any of the moving parts.
"""
from math import cos,pi,sin,tau,hypot
import numpy as np
from scenes.studies.reading_lamp.forming import _shoulder
from scenes.studies.reading_lamp.examples.fitting.hardware import coordinates,mesh

STEPS=576
LENGTH='Spinning traverse mm'


def rings(data):
    xyz=coordinates(data).reshape(-1,STEPS,3)
    tags=np.empty(len(data.polygons),dtype='i')
    data.polygons.foreach_get('material_index',tags)
    tags=tags.reshape(-1,STEPS)
    i,=np.nonzero(np.isclose(xyz[:,0,2],4))[0]
    # The 11 large stations of the original former include four
    # sub-divisions. Undo its shallow embossing to recover the blank.
    outer=[]
    for j in range(11):
        x=xyz[i+j*4,0]
        outer.append((round(float(x[2]),3),round(float(x[0])-.36*.6*sin(j*pi/10)**2,3)))
    assert outer[-1]==(34.5,18.3) and np.all(tags[i:i+41]==tags[i,0])
    return xyz,tags,int(i),outer


def length(v):
    ds=np.linalg.norm(np.diff(v.astype(float),axis=0),axis=2)
    return np.vstack([np.zeros((1,v.shape[1])),np.cumsum(ds,axis=0)])


def cubic_c2(outer,divisions):
    """Second-derivative-continuous blank. Retain all control radii,
    and match both end slopes where the old die meets the shoulder.
    """
    z,r=np.asarray(outer).T
    dz=np.diff(z)
    slopes=np.diff(r)/dz
    start=(r[1]-50.38)/(z[1]-2.35)
    end=(14.4-r[-2])/(35.5-z[-2])
    a=np.diag(2*np.r_[dz[0],dz[1:]+dz[:-1],dz[-1]])
    a+=np.diag(dz,1)+np.diag(dz,-1)
    m=np.linalg.solve(a,6*np.diff(np.r_[start,slopes,end]))
    for j,d in enumerate(dz):
        b=slopes[j]-d*(2*m[j]+m[j+1])/6
        c=m[j]*.5
        e=(m[j+1]-m[j])/(6*d)
        for k in range(divisions+int(j==len(dz)-1)):
            t=k/divisions
            h=t*d
            yield z[j]+h,r[j]+h*(b+h*(c+e*h)),b+h*(2*c+3*e*h),.36*sin((j+t)*pi/10)**2


def model(outer,n,divisions,shape):
    """Same-die control, then a different forming operation.
    The second blank keeps the 11 dimensions but softens the ribs.
    """
    curve=_shoulder if shape=='same' else cubic_c2
    z,r,slope,relief=np.asarray(list(curve(outer,divisions))).T
    a=tau*np.arange(n)/n
    r=r[:,None]
    if shape=='same':
        face=relief[:,None]*(np.cos(a*24)-.4)
    elif shape=='plain':
        # The old 24 broad lobes are removed. A slight low-order
        # runout about the chuck softens the long reflected window.
        face=(relief[:,None]/.36)*(.038*np.cos(3*a+.29)+.019*np.sin(7*a+.45))
    elif shape=='reed':
        # A small fillet along each rib, separated by wide flats.
        # The radial displacement is shared by the two metal faces.
        wave=(.5+.5*np.cos(24*a))**7
        face=(relief[:,None]/.36)*(.142*(wave-.31)+.032*np.cos(4*a+.24))
    else:
        raise ValueError(shape)
    def coords(r,h):
        return np.stack((r*np.cos(a),r*np.sin(a),np.broadcast_to(h[:,None],r.shape)),axis=-1)
    shell=coords(r+face,z)
    q=.8/np.hypot(slope,1)
    inside=coords(r+face-q[:,None],z+q*slope)
    return shell,inside


def attach(data,values):
    a=data.attributes.new(LENGTH,'FLOAT','POINT')
    field=np.asarray(values,dtype='f').ravel()
    assert len(field)==len(data.vertices)
    a.data.foreach_set('value',field)
    data.update()


def running(v,i):
    # Include the struck bead below z4 and the short land at the neck.
    marks=np.zeros(v.shape[:2])
    marks[i-24:i+42]=length(v[i-24:i+42])
    return marks


def bridge(rows,low,high,times,reverse=False):
    """Link one low-resolution ring to one finer ring with closed faces.
    Two narrow fans meet a middle quad without touching the old ring.
    """
    assert times%2==1 and len(high)==len(low)*times
    mid=times//2
    for j,a in enumerate(low):
        b=low[(j+1)%len(low)]
        f=high[(np.arange(times+1)+times*j)%len(high)]
        starts=[[a,f[i+1],f[i]] for i in range(mid)]
        centre=[[a,b,f[mid+1],f[mid]]]
        ends=[[b,f[i+1],f[i]] for i in range(mid+1,times)]
        for row in starts+centre+ends:
            rows.append(row[::-1] if reverse else row)


def sample(shade,shape='same',times=3,divisions=12):
    """Increase sampling of only the outside. For a different stamping
    apply the same radial change to the original reverse face as well.
    """
    data=shade.data
    xyz,tags,i,outer=rings(data)
    marks=running(xyz,i)
    dense,inside=model(outer,STEPS*times,divisions,shape)
    if shape=='same':
        np.testing.assert_allclose(dense[::divisions//4,::times],xyz[i:i+41],atol=.00001)
    else:
        back=i+47
        orig=model(outer,STEPS,4,'same')[1]
        assert np.allclose(xyz[back:back+41],orig[::-1],atol=.00001)
        xyz[back:back+41]=inside[::divisions//4,::times][::-1]
    # The new body uses distinct samples in the middle and agrees with
    # the existing mesh at both boundary circles. No subdivision of
    # flush hardware, no smoothing across the optical insert.
    d=length(dense)+marks[i,:].mean()
    marks[i+40]=d[-1,::times]
    marks[i+41]=marks[i+40]+np.linalg.norm(xyz[i+41]-xyz[i+40],axis=1)
    start=(i+1)*STEPS
    stop=(i+40)*STEPS
    new=dense[1:-1].reshape(-1,3)
    v=xyz.reshape(-1,3)
    merged=np.vstack([v[:start],new,v[stop:]])
    field=np.r_[marks.ravel()[:start],d[1:-1].ravel(),marks.ravel()[stop:]]
    delta=len(new)-(stop-start)
    q=np.empty(len(data.loops),dtype='i')
    data.loops.foreach_get('vertex_index',q)
    q=q.reshape(-1,4)
    q[q>=stop]+=delta
    faces=q[:i*STEPS].tolist()
    a=np.arange(start,start+len(new)).reshape(-1,STEPS*times)
    b=np.roll(a,-1,axis=1)
    bridge(faces,np.arange(i*STEPS,start),a[0],times)
    middle=np.stack([a[:-1],b[:-1],b[1:],a[1:]],axis=-1).reshape(-1,4)
    faces.extend(middle.tolist())
    bridge(faces,np.arange(stop+delta,stop+delta+STEPS),a[-1],times,True)
    add=len(faces)-i*STEPS
    faces.extend(q[stop:].tolist())
    mat=np.r_[tags.ravel()[:i*STEPS],np.full(add,tags[i,0]),tags.ravel()[stop:]]
    assert len(faces)==len(mat)
    newdata=mesh(shade,merged.tolist(),faces,list(data.materials),mat,37)
    attach(newdata,field)


def mark(shade):
    """Attach the physical distance travelled by a tool to the old geometry."""
    xyz,_,i,_=rings(shade.data)
    attach(shade.data,running(xyz,i))
