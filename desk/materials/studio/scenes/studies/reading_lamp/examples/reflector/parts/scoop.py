"""Vary the focal curve below the clamped land without moving that land."""
from math import atan2, cos, sin, radians
import numpy as np
from scenes.studies.reading_lamp.examples.fitting.hardware import coordinates
from . import bowl,turn


def reform(part,curve):
    # The original pressing has an almost conical lower portion. Compare
    # a returning tangent and an opening tangent at the same end station.
    handle={'inward':(46.43,2.4),'outward':(37.8,2.82)}[curve]
    old=coordinates(part.data).reshape(-1,384,3)
    a=np.arange(384)*(2*np.pi/384)
    lower=list(turn.section([(33.3,20.8),(37.6,13.8),handle,(47.6,-5.15)],84))
    e=bowl.THICKNESS
    q=[]
    q.extend((h-dr*e,r+dh*e) for r,h,dr,dh in lower[:-1])
    r,h,dr,dh=lower[-1]
    angle=atan2(dh,dr)
    rad=1.03
    rr,hh=r-dh*(rad-e),h+dr*(rad-e)
    angles=[angle+radians(247)*i/64 for i in range(65)]
    q.extend((hh-rad*cos(t),rr+rad*sin(t)) for t in angles)
    q.extend((hh-(rad-e)*cos(t),rr+(rad-e)*sin(t)) for t in angles[::-1])
    q.extend((h,r) for r,h,_,_ in lower[-2::-1])
    h,r=np.asarray(q).T
    new=np.stack((r[:,None]*np.cos(a),r[:,None]*np.sin(a),np.broadcast_to(h[:,None],(len(h),384))),axis=2)
    assert len(old)==50+len(new)+49
    np.testing.assert_allclose(new[[0,-1]],old[[50,-50]],atol=.00001)
    old[50:-49]=new
    part.data.vertices.foreach_set('co',old.ravel())
    part.data.update()
