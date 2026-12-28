"""Fitting the push button and screw cups in the annular enamelled plate."""
from math import cos,sin,pi
import numpy as np
from .hardware import coordinates
from scenes.studies.reading_lamp.surfaces import _distance
from .engraving import Layer
from .turning import revolved,ruby
from .touch import ring


def seating(parts):
    # The original inset ran into the foot of the bezel near its inner pole.
    # Turn it half a millimetre closer to the axis. Keep the flange, datum,
    # button travel axis and outside diameter where they are.
    inset=parts['foot.inset']
    data=inset.data=inset.data.copy()
    xyz=coordinates(data).astype('f')
    radius=np.linalg.norm(xyz[:,:2],axis=1)
    xyz[:,:2]*=((radius-.50)/radius)[:,None]
    data.vertices.foreach_set('co',xyz.ravel())
    data.update()
    # The old cup sat 0.03 above the plate. Extend its bottom onto the
    # enamel, leaving the seating plane of the head and eye positions fixed.
    for i in range(4):
        cup=parts['foot.screw.'+str(i)+'.seat']
        profile=[(-.19,2.093,0),(-.172,2.146,0),(-.124,2.201,0),
                 (-.081,2.215,0),(.098,2.215,0),(.152,2.198,0),
                 (.183,2.154,0),(.19,2.116,0)]
        revolved(cup,profile,144,[cup.active_material])


def push(parts):
    """Test a low ruby press cap with a short running land. The dome turns
    inward above the dark slot, allowing the button to read as a plunger.
    """
    cap=parts['switch.button']
    profile=[(0,4.057,0),(1.67,4.057,0),(1.79,4.039,1),(1.95,4.039,0),
             (2.12,4.039,0),(2.18,4.07,0),(2.22,4.11,0),(2.30,4.12,0),(2.56,4.12,0)]
    # The tangency at the top and the short straight shoulder retain
    # their different reflections on either side of the fine mould line.
    for i in range(1,38):
        a=pi*.5*i/38
        profile.append((2.56+1.74*sin(a),4.12*cos(a),0))
    jewel=Layer(ruby('low dome',True),'Fired carmine · press')
    field=jewel.noise(.98,2.4)
    tint=jewel.mix(field,(.245,.004,.002,1),(.472,.008,.003,1))
    jewel.put('Base Color',jewel.mix(.49,jewel.source('Base Color'),tint))
    jewel.put('Roughness',jewel.linear(jewel.source('Roughness'),1,-.034,True))
    jewel.put('Coat Roughness',jewel.linear(jewel.source('Coat Roughness'),1,-.026,True))
    revolved(cap,profile,192,[jewel.material,parts['balance.collet'].active_material])
    bezel=parts['switch.bezel']
    g=Layer(bezel.active_material,'Button rim · finger polish')
    z=g.h
    pocket=_distance(g,z,.071,.38)
    edge=_distance(g,g.r,5.91,.54)
    tooth=g.noise(.205,2.1)
    wipe=g.noise(1.43,2.5)
    stain=g.mul(pocket,g.linear(g.add(tooth,g.mul(wipe,.64)),1.78,-.77,True))
    g.put('Base Color',g.mix(g.mul(stain,.74),g.source('Base Color'),(.17,.064,.021,1)))
    rough=g.add(g.mul(stain,.176),g.mul(edge,-.042))
    g.put('Roughness',g.linear(g.add(g.source('Roughness'),rough),1,0,True))
    bezel.material_slots[0].material=g.material


def azure(parts):
    """Fine concentric decoration on the ground inside each bright fillet.
    The middle remains plain blue. The upper polish flows around the switch.
    """
    p=parts['foot']
    slot,=[s for s in p.material_slots if 'Thumb arc' in s.material.name or 'Kiln blue' in s.material.name]
    g=Layer(slot.material,'Dial plate · double filet')
    r=g.r
    top=g.linear(g.h,1,-17.5,True)
    inner=_distance(g,r,27.18,.215)
    edge=g.math('MAXIMUM',inner,_distance(g,r,41.12,.226))
    bezel=ring(g,-18,-29)
    rim=g.math('MAXIMUM',edge,_distance(g,bezel,6.69,.41))
    # Preserve the resting seats at the fasteners and the raised trim.
    fine=g.noise(.18,1.9)
    drift=g.noise(2.56,2.8)
    clean=_distance(g,bezel,7.37,1.9)
    cut=g.mul(g.math('MAXIMUM',_distance(g,r,28.22,.62),_distance(g,r,40.59,.48)),top)
    lines=g.linear(g.cos(g.mul(r,2*pi/.211)),.5,.5)
    score=g.mul(cut,lines)
    g.put('Base Color',g.mix(g.mul(score,.12),g.source('Base Color'),(.037,.116,.218,1)))
    g.put('Metallic',g.mul(cut,.44))
    g.put('Specular IOR Level',g.linear(top,-.325,.5))
    glaze=g.add(g.mul(top,g.linear(drift,.114,-.013)),g.mul(clean,-.061))
    g.put('Coat Roughness',g.linear(g.add(g.source('Coat Roughness'),glaze),1,0,True))
    g.put('Roughness',g.linear(g.add(g.source('Roughness'),g.mul(score,-.039)),1,0,True))
    for k,height,where in [('Normal',.022,score),('Coat Normal',.026,
            g.mul(top,g.add(g.mul(drift,.94),g.add(g.mul(rim,rim),g.mul(fine,.31)))))]:
        bump=g.node('Bump',.62,height)
        g.wire(bump.inputs['Normal'],g.source(k))
        g.wire(bump.inputs['Height'],where)
        g.put(k,bump.outputs[0])
    slot.material=g.material

def skirt(parts):
    """Two low rolled arcs on the cobalt skirt, with a fitted bright wire.
    Both lips and every point on the Ø104 footprint remain in place.
    """
    cap=parts['foot']
    n=384
    xyz=coordinates(cap.data).reshape(-1,n,3)
    profile=[(float(row[0,2]),float(row[0,0]),cap.data.polygons[i*n].material_index
              if i+1<len(xyz) else 0) for i,row in enumerate(xyz)]
    start,=np.nonzero(np.isclose(xyz[:,0,2],5.415))[0]
    end,=np.nonzero(np.isclose(xyz[:,0,2],10.085))[0]
    assert end==start+1
    k=profile[start][2]
    # The rail already uses the same sampling and diameter at both ends.
    # Give its inside surface a full bearing across the middle 0.35 mm.
    insert=[]
    def bead(z0,z1,a,peak):
        for u in np.linspace(0,1,25)[1:-1]:
            insert.append((z0+(z1-z0)*u,a+16*peak*(u-u*u)**2,k))
    bead(5.415,6.248,49.8,.064)
    insert.extend([(z,r,k) for z,r in [
        (6.248,49.8),(6.3,49.791),(6.411,49.715),(6.429,49.702),
        (6.46,49.697),(6.53,49.704),(6.58,49.716),(6.64,49.72),
        (6.99,49.72),(7.05,49.716),(7.10,49.704),(7.17,49.697),
        (7.201,49.702),(7.219,49.715),(7.33,49.791),(7.382,49.8)]])
    bead(7.382,10.085,49.8,.186)
    stock=list(cap.data.materials)
    revolved(cap,profile[:end]+insert+profile[end:],n,stock)
    g=Layer(stock[k],'Glaze at the foot')
    edge=_distance(g,g.h,6.815,.73)
    for z in (5.275,10.21):
        edge=g.math('MAXIMUM',edge,_distance(g,g.h,z,.27))
    slow=g.noise(1.69,2.32,distortion=.25)
    ash=g.noise(.211,2.1)
    patch=g.linear(g.add(g.mul(slow,.413),ash),1.81,-.74,True)
    rim=g.mul(edge,patch)
    g.put('Base Color',g.mix(g.mul(rim,.63),g.source('Base Color'),(.007,.005,.006,1)))
    g.put('Roughness',g.linear(g.add(g.source('Roughness'),g.mul(rim,.241)),1,0,True))
    g.put('Coat Roughness',g.linear(g.add(g.source('Coat Roughness'),g.mul(rim,.158)),1,0,True))
    # Keep the polish near the thumb. The rib below catches the sky itself.
    flow=g.noise(.661,2.1)
    field=g.add(g.mul(rim,.32),g.add(g.mul(flow,.57),g.mul(ash,.21)))
    below=g.linear(g.h,-1,12,True)
    coat=g.node('Bump',.62,.023)
    g.wire(coat.inputs['Normal'],g.source('Coat Normal'))
    g.wire(coat.inputs['Height'],g.mul(below,field))
    g.put('Coat Normal',coat.outputs[0])
    cap.material_slots[k].material=g.material
