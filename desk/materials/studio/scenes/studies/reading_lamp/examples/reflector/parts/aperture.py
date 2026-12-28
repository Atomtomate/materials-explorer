"""One source plane, with an optional recessed guard.

The core always uses the unchanged host emission. A return around the
light engine rejects some high-angle paths to the mounting ring.
"""
import numpy as np


def emitter(parts,radius=8.14,depth=3.81):
    from . import bulb,turn,finish
    core=parts['bulb']
    plate=parts['socket'].material_slots[1].material
    white=core.data.materials[1]
    # The projecting lip is an annular extension of the backing. Its inner
    # edge and the top of the source meet at z0 without a second face.
    r=radius
    z=-depth
    rows=[(0,r,3),(.04,r+.045,3),(.04,r+.105,3),
          (-.035,r+.18,3),(z+.18,r+.23,3),(z+.087,r+.255,2),
          (z+.041,r+.31,2),(z+.009,r+.363,2),(z,r+.462,2),
          (z,r+.602,2),(z+.018,r+.695,2),(z+.057,r+.766,2),
          (z+.142,r+.812,2),(z+.24,r+.831,1),(-.25,r+.831,1),
          (.15,r+.811,1),(.26,r+.762,1),(.48,r+.567,2),
          (.59,r+.532,2),(.79,r+.532,2),(.92,r+.487,1),
          (1.25,r+.27,1),(2.12,r+.08,1),(2.32,r+.01,1),(2.47,r-.16,1),
          (3.15,r-1.42,1),(3.36,6.14,1),(4.13,5.86,1),(bulb.SEAT,5.86,1)]
    # Slot zero is the host. A cap inherits the first material index.
    rows[0]=(0,r,0)
    turn.profile(core,rows,[core.active_material,white,finish.plated(False,'aluminium'),plate],288)
    core.name='Lamp · recessed source inside opal'


def estimate(radius,depth,wall=.52,n=156):
    """Irradiance of the *direct* disk, per unit radiance, on the opal.

    Radial quadrature, no glass Fresnel, room or indirect contribution.
    A circular stop at radius + 0.23 approximates the inner guard.
    """
    s=(np.arange(n)+.5)/n
    x=radius*np.sqrt(s)[:,None]*np.cos(2*np.pi*s)[None,:]
    y=radius*np.sqrt(s)[:,None]*np.sin(2*np.pi*s)[None,:]
    z=[]
    for a in np.radians([0,15,30,45,55,60,65,70,75,80]):
        nx,ny=10.12*np.sin(a),12.4*np.cos(a)
        nx,ny=nx/np.hypot(nx,ny),ny/np.hypot(nx,ny)
        p=12.4*np.sin(a)-wall*nx
        d=3.68+10.12*np.cos(a)-wall*ny
        t=depth/d
        clear=np.hypot(x+t*(p-x),y*(1-t))<=radius+.23
        distance2=(x-p)**2+y*y+d*d
        dose=d*((p-x)*nx+ny*d)/distance2**2
        z.append(np.pi*radius**2*np.mean(dose*clear))
    return np.array(z)


if __name__=='__main__':
    for r,d in [(8.14,0),(8.14,2.4),(8.14,3.81),(6.74,2.77),(6.74,3.81)]:
        dose=estimate(r,d)
        np.testing.assert_allclose(dose[0],np.pi*r*r/(r*r+13.28**2),atol=.00005)
        print(r,d,'irradiance',np.round(dose,3),'75 / axial',round(float(dose[-2]/dose[0]),3))
