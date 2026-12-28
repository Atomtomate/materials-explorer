"""Places hands touch and recesses a polishing cloth cannot reach."""
from math import sin,cos,pi
from library.trial.window import Finish
from scenes.studies.reading_lamp.surfaces import _distance
from .engraving import Layer


def ring(g,x,y):
    vector=g.node('CombineXYZ',g.add(g.dot(g.object,(1,0,0)),-x),
                  g.add(g.dot(g.object,(0,1,0)),-y),0).outputs[0]
    return g.node('VectorMath',vector,operation='LENGTH').outputs['Value']


def wear(parts,seated=False):
    # The local y of the foot faces the rear. The switch is 18 to the
    # left and 29 towards the user. Shield the lower blue skirt completely.
    target,=[s for s in parts['foot'].material_slots if 'Kiln blue' in s.material.name]
    g=Layer(target.material,'Thumb arc')
    face=g.linear(g.h,1,-17.5,True)
    p=ring(g,-18,-29)
    arc=_distance(g,p,8.52,4.61)
    fore=g.linear(g.dot(g.object,(0,-1,0)),.19,-4.75,True)
    polish=g.mul(arc,fore)
    seam=_distance(g,p,6.69,.61)
    high=g.grain((1.21,.63,1.21),2.6,.18)
    grain=g.noise(.221,2.1)
    for i in range(4):
        t=-.5555+pi*(i+.5)/2
        q=ring(g,34*sin(t),-34*cos(t))
        seam=g.math('MAXIMUM',seam,_distance(g,q,2.91,.37))
    for r in (26.96 if seated else 27.46,41.36):
        seam=g.math('MAXIMUM',seam,_distance(g,g.r,r,.49))
    debris=g.linear(g.add(g.mul(high,.67),grain),1.81,-.98,True)
    grime=g.mul(g.mul(face,seam),debris)
    # A quiet field of short, oblique haze lines near the thumb. No
    # orientation in screen coordinates. Wear rotates with the foot.
    strokes=g.grain((.080,1.18,.92),1.77,.16)
    scuff=g.mul(g.cut(strokes,.648,8),g.mul(polish,face))
    buff=g.mul(g.mul(polish,face),g.linear(high,1.29,-.13,True))
    affected=g.add(g.mul(grime,.63),g.mul(scuff,.18))
    g.put('Base Color',g.mix(affected,g.source('Base Color'),(.011,.005,.002,1)))
    rough=g.add(g.mul(grime,.206),g.add(g.mul(scuff,.223),g.mul(buff,-.067)))
    g.put('Roughness',g.linear(g.add(g.source('Roughness'),rough),1,0,True))
    g.put('Coat Roughness',g.linear(g.add(g.source('Coat Roughness'),rough),1,.038,True))
    g.put('Coat Weight',g.linear(g.add(g.mul(grime,-.29),g.mul(buff,.22)),1,.65,True))
    chip=g.node('Bump',.49,.029)
    g.wire(chip.inputs['Normal'],g.source('Coat Normal'))
    g.wire(chip.inputs['Height'],g.add(g.mul(scuff,-.43),g.mul(grime,.45)))
    g.put('Coat Normal',chip.outputs[0])
    target.material=g.material


def tube():
    # Drawn tube is flexed in a jig. Keep the low film continuous and
    # replace the large opaque stains with fine, interrupted polishing.
    g=Finish('Bent and drawn tube')
    drift=g.noise(4.81,2.9,distortion=.24)
    dust=g.noise(.248,2.4)
    freckle=g.cut(g.add(dust,g.mul(drift,.46)),.956,5.1)
    spot=g.cut(g.add(g.mul(dust,.27),drift),.827,4.7)
    hot=g.add(g.mul(freckle,.31),g.mul(spot,.43))
    amber=g.mix(drift,(.607,.342,.118,1),(.836,.608,.264,1))
    gold=g.mix(hot,amber,(.184,.057,.015,1))
    rough=g.add(g.linear(dust,.126,.184),g.mul(hot,.178))
    g.relief(g.add(g.mul(drift,1.41),g.add(dust,g.mul(freckle,-.65))),.012,.41)
    g.finish(gold,rough,g.linear(hot,-.61,1),.29)
    g.put('Coat IOR',1.49)
    g.put('Coat Roughness',g.linear(drift,.144,.139))
    return g.material


def satin(parts):
    bent=tube()
    for key in ('stem.crank','neck'):
        parts[key].material_slots[0].material=bent
    # Replace the high-gloss outside of the socket and ferrules. The steel
    # pin, the polished rails, the graduations and the grip are untouched.
    for key in ('socket','neck.union','stem.gland','socket.gland','stem.collar.2',
                'stem.collar.1','stem.collar.0','balance.ferrule'):
        s=parts[key].material_slots[0]
        g=Layer(s.material,'Fine satin · '+key)
        wave=g.noise(.648,2.7)
        g.put('Roughness',g.linear(g.add(g.source('Roughness'),g.mul(wave,.087)),1,.029,True))
        g.put('Coat Roughness',g.linear(g.source('Coat Roughness'),1,.034,True))
        g.put('Base Color',g.mix(.26,g.source('Base Color'),(.45,.232,.078,1)))
        s.material=g.material
