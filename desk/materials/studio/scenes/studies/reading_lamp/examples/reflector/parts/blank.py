"""A continuous former and a spun reinforcing bead, at equal sample counts.

Follow the same inner and outer stations as a sheet is turned, then take
a 48 micron cut at the toe of the bead. All distances in millimetres.
"""
import numpy as np
from . import dome,meridian

DIVISIONS=16
STEP=dome.STEPS
RULE='Diameter chase'


def sheets(outer,bead):
    h,r=meridian.fair(outer,9,8.)
    t=np.linspace(0,1,4001)
    ds=np.hypot(np.diff(h(t)),np.diff(r(t)))
    s=np.r_[0,np.cumsum(ds)]
    # Increase the station count around the high-curvature toe. The
    # identical control is sampled at the same nonuniform distances.
    density=1+2.17*np.exp(-((s-32.5)/1.61)**2)+14*np.exp(-((s-30.86)/.264)**2)
    res=np.cumsum(density)-density[0]
    t=np.interp(np.linspace(0,res[-1],DIVISIONS*10+1),res,t)
    z,y=h(t),r(t)
    position=np.r_[0,np.cumsum(np.hypot(np.diff(z),np.diff(y)))]
    angle=np.arctan2(-r.deriv()(t),h.deriv()(t))
    a=2*np.pi*np.arange(STEP*3)/(STEP*3)
    # Minimum tool radius at the crest exceeds four gauges.
    q=position-32.5
    strength=.202 if bead else 0
    lift=strength*np.exp(-.5*(q/.89)**2)
    trim=.048*np.exp(-.5*((position-30.86)/.112)**2) if bead else np.zeros_like(q)
    def face(gauge):
        radius=y+(lift-gauge)*np.cos(angle)
        level=z+(lift-gauge)*np.sin(angle)
        if gauge==0:
            radius-=trim*np.cos(angle)
            level-=trim*np.sin(angle)
        # Reverse face follows the actual upset normal through the fillet.
        if gauge:
            theta=angle-np.arctan(np.gradient(lift,position))
            radius+=gauge*(np.cos(angle)-np.cos(theta))
            level+=gauge*(np.sin(angle)-np.sin(theta))
        runout=(.038*np.cos(3*a+.29)+.019*np.sin(7*a+.45))
        ring=radius[:,None]+np.sin(t[:,None]*np.pi)**2*runout
        return np.stack((ring*np.cos(a),ring*np.sin(a),np.broadcast_to(level[:,None],ring.shape)),axis=-1)
    return face(0),face(.8)


def sample(shade,bead=False):
    data=shade.data
    xyz,_,j,tool=dome.rings(data)
    if tool[0]!=(4.,48.76):
        return dome.sample(shade,'plain')
    front,back=sheets(tool,bead)
    dome.sample(shade,'plain',3,DIVISIONS)
    data=shade.data
    v=dome.coordinates(data)
    i=(j+1)*STEP
    end=i+(len(front)-2)*3*STEP
    inner=end+7*STEP
    np.testing.assert_allclose(front[0,::3],v[i-STEP:i],atol=1e-5)
    np.testing.assert_allclose(front[-1,::3],v[end:end+STEP],atol=1e-5)
    v[i:end]=front[1:-1].reshape(-1,3)
    v[inner:inner+41*STEP]=back[::-DIVISIONS//4,::3].reshape(-1,3)
    data.vertices.foreach_set('co',v.ravel())
    marks=np.empty(len(v),dtype='f')
    a=data.attributes[dome.LENGTH]
    a.data.foreach_get('value',marks)
    d=dome.length(front)+marks[i-STEP:i].mean()
    marks[i:end]=d[1:-1].ravel()
    marks[end:end+STEP]=d[-1,::3]
    marks[end+STEP:end+2*STEP]=d[-1,::3]+np.linalg.norm(v[end+STEP:end+2*STEP]-v[end:end+STEP],axis=1)
    a.data.foreach_set('value',marks)
    data.update()
