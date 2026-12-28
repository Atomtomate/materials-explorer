"""One pressed shell, or a separately clamped spun liner with a safety hem."""
from math import atan2, cos, sin, radians
import numpy as np
from scenes.studies.reading_lamp.examples.fitting.hardware import coordinates, mesh
from . import finish
from .turn import branch,profile,section

THICKNESS=.54


def reline(parts,material):
    """Leave the small working crown annulus, exterior and star panel alone."""
    shade=parts['shade']
    slot,=[s for s in shade.material_slots if 'Cream vitreous' in s.material.name]
    slot.material=material


def smooth(shade):
    """Blend the old inner swage into the lower flare. All outer stations
    and the silver carrier keep their original coordinates and stock.
    """
    rings=576
    data=shade.data
    xyz=coordinates(data).reshape(-1,rings,3)
    tags=np.empty(len(data.polygons),dtype='i')
    data.polygons.foreach_get('material_index',tags)
    tags=tags.reshape(-1,rings)
    start,=np.nonzero(np.isclose(xyz[:,0,2],1.84))[0]
    start-=24
    end,=np.nonzero(np.isclose(xyz[:,0,2],-6.82))[0]
    assert end==start+29 and np.all(tags[start:end]==tags[start,0])
    # One continuous r(h) from the struck shoulder to the return. Select
    # a tangent separately for each shade model at the top of the flare.
    h0,r0=xyz[start,0,2],xyz[start,0,0]
    m0=(r0-xyz[start-1,0,0])/(h0-xyz[start-1,0,2])
    knots=[(h0,r0,m0),(1.54,49.57,-.331),(.35,49.926,-.253),
           (-3.81,50.993,-.258),(-4.99,51.25,-.088),
           (-5.35,51.245,.132),(-6.34,50.997,.188),(-6.82,50.93,.079)]
    # Retain close to the pressed wall on the longer dome shoulder.
    if r0>48.5:
        knots[1]=(1.54,49.621,-.283)
    path=[]
    for (h,r,m),(y,s,t) in zip(knots,knots[1:]):
        step=(y-h)/3
        cubic=[(r,h),(r+step*m,h+step),(s-step*t,y-step),(s,y)]
        path.extend(list(section(cubic,max(6,round((h-y)*7))))[:-1])
    unit=xyz[start].copy()
    unit[:,2]=0
    unit/=np.linalg.norm(unit,axis=1)[:,None]
    stations=[unit*r+[0,0,h] for r,h,_,_ in path]
    v=np.concatenate([xyz[:start],np.asarray(stations,dtype='f'),xyz[end:]])
    m=np.concatenate([tags[:start],np.tile(tags[start],(len(path),1)),tags[end:]])
    a=np.arange(len(v)*rings).reshape(-1,rings)
    b=np.roll(a,-1,axis=1)
    f=np.stack([a,b,np.roll(b,-1,axis=0),np.roll(a,-1,axis=0)],axis=-1).reshape(-1,4)
    # The silver annulus behind the blue has its own independent circuit.
    seam=np.flatnonzero((tags[:,0]==6)&(np.roll(tags[:,0],1)!=6))
    assert seam.size==1
    split=(int(seam[0])+len(path)-(end-start))*rings
    f[split-rings:split,2:4]-=split
    f[-rings:,2:4]+=split
    mesh(shade,v.reshape(-1,3).tolist(),f.tolist(),list(data.materials),m.ravel(),37)


def line(parts,kind='opal'):
    shade=parts['shade']
    if kind=='single':
        reline(parts,finish.fired())
        smooth(shade)
        return
    if kind=='passive':
        reline(parts,finish.fired())
        return
    # The bright metal behind the insert is the back of the spun brass.
    # Roll the two hems in the opposite directions so the raw edges face
    # the protected air gap. Keep the 0.54 mm stock round the whole curl.
    reline(parts,finish.plated(False,'bronze'))
    inner=branch(shade,'shade.liner','reflector','Clamped inner reflector')
    crown=list(section([(14.,33.85),(18.2,33.85),(29.,27.8),(33.3,20.8)],48))
    bowl=list(section([(33.3,20.8),(37.6,13.8),(40.6,6.9),(47.6,-5.15)],84))
    line=crown[:-1]+bowl
    e=THICKNESS
    stock=[finish.fired() if kind!='satin' else finish.plated(False,'aluminium'),
           finish.plated(True),finish.plated(False,'aluminium')]
    rows=[(33.85-e,10.16,1),(33.85-e,13.88,1)]
    for r,h,dr,dh in line[:-1]:
        rows.append((h-dr*e,r+dh*e,0))
    r,h,dr,dh=line[-1]
    angle=atan2(dh,dr)
    rad=1.03
    rr,hh=r-dh*(rad-e),h+dr*(rad-e)
    a=[angle+radians(247)*i/64 for i in range(65)]
    rows.extend((hh-rad*cos(t),rr+rad*sin(t),1) for t in a)
    rows.extend((hh-(rad-e)*cos(t),rr+(rad-e)*sin(t),2) for t in a[::-1])
    rows.extend((h,r,2) for r,h,_,_ in line[-2::-1])
    rows.append((33.85,10.16,1))
    profile(inner,rows,stock,384,hollow=True)
    # The existing locknut winds down the same thread by one sheet gauge.
    nut=parts['socket.nut']
    a=coordinates(nut.data)
    a[:,2]-=e
    nut.data.vertices.foreach_set('co',a.ravel())
    nut.data.update()
