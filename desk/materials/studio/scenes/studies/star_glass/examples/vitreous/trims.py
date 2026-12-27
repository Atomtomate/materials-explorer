"""Lapping strokes and chased lozenges at the edge of a small enamelled dial."""
from math import tau
from scenes.studies.star_glass.study import AXIS,ZERO,EAST,CENTER,START
from scenes.studies.star_glass.parts import direction
from scenes.studies.star_glass.machined import _lay, turned
from scenes.studies.star_glass.glaze import _arc, _axial
from scenes.studies.star_glass.lettering import rise,slope
from library.trial.window import Finish


def burnish(slot):
    # A groove runs right around the blank. The narrower marks belong
    # to the last filing and lapping pass along it.
    g=Finish('SG · edge polish '+slot)
    z,x,y=_axial(g)
    r=g.node('VectorMath',g.node('CombineXYZ',x,y,0).outputs[0],
             operation='LENGTH').outputs['Value']
    _,feed=_lay(g,.45,True)
    chatter=_arc(g,z,x,y,1.56,.092,2.)
    pull=_arc(g,z,x,y,2.77,.112,2.3)
    powder=_arc(g,z,x,y,.197,.047,1.5)
    patch=g.noise(1.02,2.6)
    rub=g.linear(g.add(g.mul(pull,.94),g.mul(patch,.54)),6.1,-4.92,True)
    tarnish=g.linear(g.add(chatter,g.mul(patch,.57)),5.,-4.96,True)
    q=z
    if slot in ('wire','top-wire'):
        a,b,rad=(8.08,165.99,.64) if slot=='wire' else (10.4,165.8,.58)
        q=g.mul(g.math('ARCTAN2',g.add(z,-a),g.add(r,-b)),rad)
        touch=g.linear(g.math('ABSOLUTE',q),-.99,1.,True)
        color=g.mix(touch,(.671,.311,.089,1),(.957,.641,.273,1))
        rough=g.linear(touch,-.073,.241)
        pitch=tau*rad/36
        height=.0042
    elif slot=='bronze':
        z0=g.math('ABSOLUTE',g.add(z,-9.345))
        touch=g.linear(z0,1.41,.03,True)
        color=g.mix(touch,(.128,.056,.025,1),(.618,.328,.114,1))
        rough=g.linear(touch,-.101,.34)
        pitch=.136
        height=.0062
    elif slot=='line':
        touch=g.linear(g.math('ABSOLUTE',g.add(z,-6.8)),-6,1,True)
        color=g.mix(touch,(.64,.479,.173,1),(.965,.786,.435,1))
        rough=.21
        pitch=.096
        height=.0029
    else:
        touch=g.linear(g.geo['Pointiness'],7.5,-3.40,True)
        color=g.mix(touch,(.682,.32,.073,1),(.986,.711,.256,1))
        rough=.204
        pitch=.102
        height=.0038
    phase=g.add(g.mul(q,tau/pitch),g.linear(chatter,1.63,-.815))
    score=g.linear(g.math('COSINE',phase),3.74,-2.62,True)
    retained=g.mul(tarnish,g.linear(touch,-.73,.90))
    tone=g.mix(retained,color,(.152,.058,.027,1))
    brightness=g.add(g.mul(score,.073),g.linear(powder,.168,-.084))
    finish=g.add(rough,g.add(brightness,g.add(g.mul(rub,.135),g.mul(retained,.192))))
    cuts=g.add(g.mul(feed,.32),g.add(g.mul(pull,.90),g.mul(powder,.54)))
    cuts=g.add(cuts,g.add(g.mul(score,-.34),g.mul(rub,-.77)))
    g.relief(cuts,height,.62)
    g.finish(tone,g.math('MAXIMUM',finish,.115),g.linear(retained,-.45,1.))
    return g.material


def lozenge(obj,i):
    # One shallow bright cut around a beaten face. The four corners of
    # the central land sit below a tiny ridge along its long axis.
    radial=direction(ZERO,EAST,i+5+START)
    along=AXIS.cross(radial)
    high=(AXIS+radial*float(slope(2.1))).normalized()
    axis=along.cross(high)
    centre=CENTER+radial*(166+float(rise(2.1)))+AXIS*2.1
    shape=[(0,-2.06),(1.05,0),(0,2.06),(-1.05,0)]
    profile=[(-.19,1.),(.008,1.),(.022,.981),(.071,.844),(.079,.816),(.079,.772),
             (.056,.724),(.050,.698),(.050,.677),(.070,.625)]
    vertices=[centre+(a*along+b*high)*scale+h*axis
              for h,scale in profile for a,b in shape]
    faces=[(3,2,1,0)]
    for row in range(len(profile)-1):
        k=4*row
        faces.extend((k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j) for j in range(4))
    top=len(vertices)
    vertices.extend(centre+high*z+.092*axis for z in (-.85,.85))
    k=top-4
    faces.extend([(k,k+1,top),(top,k+1,top+1),(k+1,k+2,top+1),
                  (k+2,k+3,top+1),(top+1,k+3,top),(k+3,k,top)])
    obj.data.clear_geometry()
    obj.data.from_pydata(vertices,[],faces)
    obj.data.update()
    turned(obj,CENTER,AXIS)


def infill():
    g=Finish('SG · warm fired ivory')
    dust=g.noise(.104,2.35)
    powder=g.noise(.263,2.5)
    cloud=g.noise(.72,2.3)
    relief=g.add(g.mul(powder,.78),g.mul(dust,.22))
    eased=g.node('Bevel',.065,samples=6)
    side=g.linear(g.dot(eased.outputs[0],g.geo['Normal']),-4.07,4.07,True)
    tone=g.mix(g.linear(g.add(powder,g.mul(cloud,.58)),1.54,-.74,True),
               (.732,.527,.29,1),(.948,.835,.647,1))
    color=g.mix(g.mul(side,.78),tone,(.285,.148,.061,1))
    bump=g.node('Bump',.71,.0036)
    g.wire(bump.inputs['Height'],relief)
    g.wire(bump.inputs['Normal'],eased.outputs[0])
    g.put('Normal',bump.outputs[0])
    g.put('Coat Normal',bump.outputs[0])
    g.put('Coat Roughness',g.linear(dust,.129,.072))
    g.put('Coat IOR',1.51)
    g.finish(color,g.linear(powder,.188,.181),0.,.61)
    return g.material


def trim(objects,level):
    if level in ('edge','all'):
        for k,slot in [('wire','wire'),('top-wire','top-wire'),('recess','bronze'),('line','line')]:
            obj=objects['equator.'+k]
            turned(obj,CENTER,AXIS)
            obj.data.materials[0]=burnish(slot)
    if level in ('figures','all'):
        frit=infill()
        pin=burnish('marker')
        objects['equator.ticks'].data.materials[0]=frit
        for i in range(0,360,10):
            obj=objects['equator.diamond'+str(i)]
            lozenge(obj,i)
            obj.data.materials[0]=pin
            objects['equator.number'+str(i)].data.materials[0]=frit

