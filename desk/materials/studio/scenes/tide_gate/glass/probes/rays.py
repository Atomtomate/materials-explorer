"""Camera rays and ideal spherical projections. All lengths are in metres."""
import numpy as np

R, r, N = .398, .382, 1.52
yaw = np.arctan2(.98,3.15)
pitch = np.arctan(.012)
eye_dist = np.hypot(.98,3.15)
centre = np.array([-.98,-.25,2.025])


def unit(a):
    return a / np.linalg.norm(a,axis=-1,keepdims=True)


def dot(a,b):
    return (a*b).sum(axis=-1)


def rotate(d,a):
    c,s = np.cos(a),np.sin(a)
    x,y,z = np.moveaxis(d,-1,0)
    return np.stack((c*x-s*y,s*x+c*y,z),axis=-1)


def direction(azimuth, elevation):
    az,el = np.radians([azimuth,elevation])
    return rotate(np.array([np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el)]),-yaw)


def spherical(t, a):
    p,q = np.radians(t),np.radians(a)
    return np.stack([np.sin(p)*np.cos(q),-np.cos(p)+q*0,np.sin(p)*np.sin(q)],axis=-1)


def polar(v):
    u = unit(v)
    return np.degrees(np.arccos(np.clip(-u[...,1],-1,1))),np.degrees(np.arctan2(u[...,2],u[...,0]))


class Camera:
    """Local U,V,Z coordinates. Top-left pixels with centres at i+0.5."""
    def __init__(self,width=544,spin=35.,shift=(-.95127308,.336997867),
                 sensor=10.62,full=None,offset=(0,0)):
        self.width = width
        self.f = 32*(full[0] if full else width)/sensor
        anchor = np.array(full if full else (width,width))*.5
        self.origin = anchor - offset + np.array([-shift[0],shift[1]])*width
        a = np.radians(spin)
        self.eye = rotate(np.array([0.,-eye_dist,-.385]),a)
        self.axes = rotate(np.array([[1.,0,0],[0,-np.sin(pitch),np.cos(pitch)],
                                     [0,np.cos(pitch),np.sin(pitch)]]),a-yaw)

    @classmethod
    def from_record(cls,meta):
        c = meta['camera']
        if isinstance(c,dict):
            return cls(meta['width'],c['angle'],c['shift'],c['sensor'])
        return cls(meta['width'],0,[0,0],36,meta['full'],meta['offset'])

    def project(self,points):
        v = (points-self.eye) @ self.axes.T
        return self.origin + [self.f,-self.f]*v[...,:2]/v[...,2,None]

    def pixels(self):
        y,x = np.ogrid[:self.width,:self.width]
        u = (x+.5-self.origin[0])/self.f
        v = (self.origin[1]-y-.5)/self.f
        return unit(u[...,None]*self.axes[0]+v[...,None]*self.axes[1]+self.axes[2])

    def path(self,points,n=N):
        """Reciprocal smooth ray from an interior fiducial to the camera.

        Solve for the conserved impact parameter b = n*r*sin(theta). The
        outgoing ray has the same b in air, but rotated by the hollow wall.
        """
        eye = self.eye
        D = np.linalg.norm(eye)
        c = eye/D
        h = dot(points,c)
        w = points-h[...,None]*c
        q = np.linalg.norm(w,axis=-1)
        b = q
        for _ in range(10):
            t = np.arcsin(b/R)-np.arcsin(b/D)
            a = np.arcsin(b/r)-t-np.arcsin(b/(n*r))+np.arcsin(b/(n*R))
            b = q*np.cos(a)+h*np.sin(a)
        u = w/np.maximum(q[...,None],1e-14)
        return R*(np.cos(t)[...,None]*c+np.sin(t)[...,None]*u)

    def smooth(self,points,n=N):
        return self.project(self.path(points,n))

    def reflected(self,source):
        """Point on the convex exterior whose mirror direction hits the key."""
        p = unit(unit(self.eye)+source)*R
        for _ in range(18):
            p = unit(unit(self.eye-p)+source)*R
        return p


def ring(radius,angle,v=0.):
    return np.stack([radius*np.cos(angle),np.zeros_like(radius+angle)+v,
                     radius*np.sin(angle)],axis=-1)


def sample(image,coords):
    """Bilinear samples at floating-point pixel centres."""
    x,y = np.moveaxis(coords-.5,-1,0)
    i,j = np.floor(x).astype(int),np.floor(y).astype(int)
    h,w = image.shape[:2]
    assert i.min()>=0 and j.min()>=0 and i.max()<w-1 and j.max()<h-1
    dx,dy = x-i,y-j
    if image.ndim == 3:
        dx,dy = dx[...,None],dy[...,None]
    return ((1-dx)*((1-dy)*image[j,i]+dy*image[j+1,i])+
            dx*((1-dy)*image[j,i+1]+dy*image[j+1,i+1]))
