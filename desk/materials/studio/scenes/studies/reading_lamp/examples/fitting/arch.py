"""Form the 9.18 mm tube around a broader tool between two fixed seats.

Use a 3D centreline so that the union and the rearward socket remain
coaxial with straight leads. All coordinates are in the neutral lamp.
"""
from math import comb
import numpy as np
from scenes.studies.reading_lamp.study import PIVOT, NORMAL


# Free handle lengths and two intermediate control points. The profiles
# differ in where the bend starts. The seat positions are the same.
DIES={
    'bow':(12.6211,4.7236,(477.2115,321.1222,-45.7743),
           (467.7403,325.3012,-83.5844),4.4652,3.4125),
    'loop':(8.5538,11.5230,(498.0641,316.7261,-53.9836),
            (468.7483,328.3946,-84.1115),5.3261,3.2989),
}


def controls(obj,style):
    # The first and last three points are collinear. Both straight runs
    # therefore join a curved length at zero curvature, with no kink.
    path=obj.data.splines[0].points
    end=np.array(path[-1].co.xyz,dtype=float)
    start=np.array(obj.location,dtype=float)
    axis=start/np.linalg.norm(start)
    socket=np.array(NORMAL,dtype=float)
    begin=5.8*axis
    finish=end+2.24*socket
    u,v,left,right,w,x=DIES[style]
    pivot=np.array(PIVOT)+start
    return np.array([begin,begin+u*axis,begin+(u+v)*axis,
                     np.array(left)-pivot,np.array(right)-pivot,
                     finish+(w+x)*socket,finish+x*socket,finish]),end


def bezier(handles,t):
    n=len(handles)-1
    return np.array([comb(n,i)*t**i*(1-t)**(n-i) for i in range(n+1)]).T@handles


def make(parts,style):
    obj=parts['neck']
    handles,end=controls(obj,style)
    centre=bezier(handles,np.linspace(0,1,2049))
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centre,axis=0),axis=1))]
    # Sample the path by arc length. Include both inserted ends and
    # keep the original 193 stations for a direct curvature comparison.
    t=np.linspace(0,length[-1],173)
    arc=np.column_stack([np.interp(t,length,c) for c in centre.T])
    points=np.vstack([np.linspace(np.zeros(3),handles[0],15)[:-1],
                      arc,np.linspace(handles[-1],end,7)[1:]])
    curve=obj.data=obj.data.copy()
    path=curve.splines[0].points
    assert len(path)==len(points)==193 and abs(curve.bevel_depth-4.59)<.00001
    for v,p in zip(path,points):
        v.co=(*p,1)
    curve.update_tag()
