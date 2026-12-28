"""Stopped rocker with machined lugs and stepped seats for the two small screws."""
from math import cos,sin,tau,atan2,radians
import numpy as np
from .hardware import mesh
from .turning import revolved


def lugs(parts,planed=False):
    """The recessed shoulder bears on the cylindrical seat. Each foot reaches
    below the retaining plate, passing above the moving graduation ring."""
    for side,sign in [('left',1),('right',-1)]:
        key='pivot.'+side
        part=parts[key]
        owner=parts[key+'.bolt.seat']
        t=radians(27.5*sign)
        ox,oy=-15*sin(t),15*cos(t)
        start,finish=sorted((radians(sign*17),radians(sign*38)))
        angles=[tau*i/224 for i in range(224)]
        for angle in (start,finish):
            for r in (10.59,11.22,18.60):
                angles.append(atan2(r*cos(angle)-oy,-r*sin(angle)-ox)%tau)
        angles=sorted(set(angles))
        n=len(angles)
        # Uniform spokes on the screw. On the outside each spoke meets
        # the two circular boundaries and two radial stop faces.
        dirs=np.array([(cos(a),sin(a)) for a in angles])
        def outline(inner,outer,offset):
            x,y=dirs.T
            b=x*ox+y*oy
            far=np.sqrt(b*b+outer*outer-225)-b
            near=b*b+inner*inner-225
            d=np.where((near>0)&(b<0),-b-np.sqrt(np.maximum(0,near)),far)
            for theta,sgn in ((start,1),(finish,-1)):
                k=sgn*(x*cos(theta)+y*sin(theta))
                p=sgn*(ox*cos(theta)+oy*sin(theta))
                side=(-offset-p)/np.maximum(k,1e-8)
                delta=np.maximum(0,.27-np.abs(d-side))
                d=np.minimum(d,side)-delta*delta/(4*.27)
            assert d.min()>2.25
            return d
        v,slots=[],[]
        def run(z,r,slot=0):
            if np.isscalar(r):
                r=np.full(n,r)
            xy=dirs*r[:,None]+(ox,oy)
            v.append(np.column_stack([xy,np.full(n,z)]))
            slots.append(slot)
        for z,inner,outer,offset in [
            (7.62,10.72,18.22,.33),(7.65,10.645,18.31,.24),
            (7.71,10.59,18.35,.20),(8.44,10.59,18.35,.20),
            # Short radial tongue beneath the plate at its true rear face.
            # The small shoulder also steps in on the radial flanks so
            # consecutive stations have distinct vertices all the way round.
            (8.52,10.64,18.42,.09),(8.52,11.23,18.39,.12),
            (8.68,11.22,18.58,.02),(8.76,11.22,18.60,0),
            (11.52,11.22,18.60,0),(11.604,11.255,18.565,.035),
            (11.723,11.383,18.437,.163),(11.75,11.457,18.363,.237)]:
            silhouette=outline(inner,outer,offset)
            if planed and z==11.52:
                # Bound the blended normals at the shoulder and outer wall.
                run(8.86,silhouette)
                run(11.42,silhouette)
            run(z,silhouette)
        if planed:
            run(11.75,silhouette-.096)
            run(11.75,2.184)
        for z,r,k in [(11.75,2.117,0),(11.739,2.063,1),(11.58,1.886,1),
                      (11.53,1.85,2),(11.16,1.85,2),(11.16,1.10,2),
                      (11.08,1.055,2),(7.71,1.055,2),(7.62,1.145,2)]:
            run(z,r,k)
        ij=np.arange(n*len(v)).reshape(-1,n)
        nextj=np.roll(ij,-1,axis=1)
        quads=np.stack([ij,nextj,np.roll(nextj,-1,axis=0),np.roll(ij,-1,axis=0)],
                        axis=2).reshape(-1,4)
        for mod in part.modifiers:
            mod.show_render=mod.show_viewport=False
        mesh(part,np.vstack(v).tolist(),quads.tolist(),
             [part.active_material,parts['pivot.plate'].active_material,owner.active_material],
             np.repeat(slots,n),34)
        # The front of the washer and its mounting transform are unchanged.
        # The shank is turned to nominal diameter without thread flanks.
        profile=[(-3.74,.94,0),(-3.68,1.015,0),(-.34,1.015,0),(-.34,1.758,0),
                 (-.3,1.795,0),(.096,1.795,0),(.158,1.738,0),(.19,1.658,0)]
        revolved(owner,profile,144,[owner.active_material])
