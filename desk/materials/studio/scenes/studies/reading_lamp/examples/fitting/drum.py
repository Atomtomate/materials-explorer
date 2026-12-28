"""Close the groove under each bright wire and cut a broad sliding grip."""
from math import tau
import numpy as np
from .hardware import mesh


def turn(parts,fluted):
    """Polish both ends on one form. Fit the original 0.48 mm wires
    directly to a land and support their exposed lips with a rolled edge.
    """
    p=parts['balance.weight']
    stock=list(p.data.materials)
    assert len(stock)==4 and 'blue' in stock[3].name
    # (distance from the centre, radius, slope, stock towards the end)
    # The first four shoulders are the brass return beyond the glass.
    half=[(3.50,16.464,0.,3),(3.575,16.444,-.60,3),
          (3.635,16.411,0.,2),(3.765,16.43,0.,2),
          (4.035,16.43,0.,2),(4.165,16.411,0.,2),
          (4.265,16.481,.248,3),(4.64,16.523,0.,3),
          (4.98,16.49,-.091,3),(5.118,16.466,0.,2),
          (5.217,16.51,.85,2),(5.44,16.701,.43,1),
          (5.66,16.744,0.,1),(7,16.56,-.228,0),
          (9,15.95,-.419,0),(12,14.18,-.828,0),
          (14.6,11.3,-1.449,0),(16,8.83,-1.38,0),
          (17.59,7.56,-.41,0),(17.92,7.37,-1.12,0),
          (18,7.24,-3.22,0)]
    profile=[]
    for i,((a,r,s,stock_id),(b,q,t,_)) in enumerate(zip(half,half[1:])):
        length=b-a
        count=9 if length>1 else (1 if i==3 else 3)
        for u in np.arange(count)/count:
            radius=(1-u)**2*((1+2*u)*r+length*u*s)+u*u*((3-2*u)*q+length*(u-1)*t)
            profile.append((a+u*length,radius,stock_id))
    # A running fit on the 7 mm guide, with a small internal chamfer.
    profile.extend([(18,7.24,0),(18,3.669,0),(17.941,3.57,0),(17.86,3.54,0)])
    n=384
    a=tau*np.arange(n)/n
    rays=np.array([np.cos(a),np.sin(a),np.zeros(n)]).T
    rings=[]
    tags=[]
    def row(z,r,k):
        rings.append(rays*np.broadcast_to(r,(n,))[:,None]+(0,0,z))
        tags.append(k)
    for i in reversed(range(len(profile))):
        z,r,_=profile[i]
        row(-z,r,profile[max(i-1,0)][2])
    arc=.5+.5*np.cos(24*a)
    hollow=(.48*arc+.52*arc*arc)-1
    # The widest point remains inside the projecting brass ends. The
    # flutes, when present, disappear smoothly as the cutter lifts.
    for z in np.linspace(-3.5,3.5,33)[1:-1]:
        crest=(1-(z/3.5)**2)**2
        depth=.233*crest*(2-crest) if fluted else 0
        row(z,16.464+.234*crest+depth*hollow,3)
    for z,r,k in profile:
        row(z,r,k)
    i=np.arange(len(tags)*n).reshape(-1,n)
    j=np.roll(i,-1,axis=1)
    faces=np.stack([i,j,np.roll(j,-1,axis=0),np.roll(i,-1,axis=0)],axis=-1).reshape(-1,4)
    mesh(p,np.vstack(rings).tolist(),faces.tolist(),stock,np.repeat(tags,n),37)
    # Share all 384 sides at the two support bands. The wire is rolled,
    # leaving a flat 0.27 mm seat and a rounded edge on the light side.
    for m,where in enumerate((-3.9,3.9)):
        wire=parts[f'balance.line.{m}']
        rings.clear()
        tags.clear()
        edge=[(0,16.527),(.008,16.558),(.021,16.582),(.039,16.599),
              (.064,16.608),(.093,16.61)]
        for dz,r in edge:
            row(where-.24+dz,r,0)
        for dz,r in reversed(edge):
            row(where+.24-dz,r,0)
        for dz,r in ((.24,16.461),(.213,16.433),(.135,16.43),
                     (-.135,16.43),(-.213,16.433),(-.24,16.461)):
            row(where+dz,r,0)
        i=np.arange(len(tags)*n).reshape(-1,n)
        j=np.roll(i,-1,axis=1)
        faces=np.stack([i,j,np.roll(j,-1,axis=0),np.roll(i,-1,axis=0)],axis=-1).reshape(-1,4)
        mesh(wire,np.vstack(rings).tolist(),faces.tolist(),[wire.active_material],sharp=37)
