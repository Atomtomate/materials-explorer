"""Hand-burnished alternative. The exposed alloy has a complex IOR.

Keep the fine form of the undercut distinct from the soft buff marks in
the film. A polishing pad can reach the proud spots more easily than the
crown under the socket or the return behind the top bead.
"""
from math import tau
from scenes.studies.reading_lamp.examples.fitting import metal
from scenes.studies.reading_lamp.examples.fitting.engraving import Layer
from scenes.studies.reading_lamp.surfaces import _distance
from . import tooling


def burnish(slot,bead=False):
    g=Layer(slot.material,'Snag and burnish · Cu70Zn30')
    s,x,y=tooling.frame(g)
    pool=g.noise(9.68,3.8,distortion=.44)
    cloud=g.noise(2.84,2.91,distortion=.21)
    grit=g.noise(.114,2.53)
    # The rag traverses the turn lightly, in short arcing sections.
    drag=g.add(g.mul(g.cos(g.add(g.mul(g.a,3),g.mul(s,.169))),1.51),
               g.linear(cloud,.19,-.095))
    wipe=g.add(s,drag)
    cloth=tooling.feed(g,wipe,x,y,9.78)
    mop=g.noise(1.364,2.41,cloth,.074)
    nap=g.noise(.155,1.92,cloth,.015)
    crossings=tooling.feed(g,g.add(wipe,g.mul(x,-.126)),x,y,5.22)
    snag=g.cut(g.noise(.123,1.89,crossings,.063),.644,9.81)
    marks=g.mul(g.cut(nap,.623,7.6),g.cut(mop,.44,3.27))
    worn=g.cut(g.add(pool,g.add(g.mul(cloud,.67),g.mul(mop,.48))),1.19,3.31)
    # Height in millimetres. Distinguish exposure and shelter.
    rim=_distance(g,g.h,2.44,1.04)
    crown=_distance(g,g.h,34.94,2.56)
    edge=g.math('MAXIMUM',rim,crown)
    bump=_distance(g,g.h,5.98,3.73)
    waist=_distance(g,g.h,17.1,13.1)
    lip=g.add(_distance(g,g.h,3.39,.62),_distance(g,g.h,31.76,1.45))
    if bead:
        # A polishing pad also catches the radial apex of the raised ring.
        lip=g.add(lip,_distance(g,g.h,30.27,.51))
    # Short, interrupted oxide traces, most visible near the socket.
    salt=g.cut(g.add(cloud,g.add(g.mul(grit,.7),g.mul(pool,.48))),1.402,5.54)
    pores=g.mul(salt,g.cut(g.add(grit,g.mul(cloud,.43)),.822,6.8))
    o=g.mul(edge,g.linear(g.add(cloud,g.mul(salt,.88)),1.31,-.29,True))
    o=g.linear(g.add(g.mul(o,.52),g.add(g.mul(salt,.107),g.mul(pores,.32))),1,0,True)
    # The long pad leaves stronger scuffs on the lower flare. A few old cuts
    # break through the coating near proud lands and stay fine on the body.
    pressure=g.linear(g.add(g.mul(bump,.91),g.add(g.mul(lip,.62),g.mul(waist,.19))),1,.072,True)
    score=g.mul(g.add(marks,g.mul(snag,.69)),g.mul(pressure,g.linear(worn,.66,.34)))
    bright=g.mul(lip,g.linear(g.add(mop,g.mul(worn,.81)),.69,.13,True))
    bare=g.linear(g.add(g.mul(score,.81),g.add(g.mul(bright,.38),g.mul(worn,.092))),1,0,True)
    # Two-way absorption through the deeper portions of the toner.
    through=g.mix(g.linear(g.add(g.mul(worn,.46),g.mul(mop,.42)),1,.087,True),
                  (.798,.53,.344,1),(.994,.898,.644,1))
    gold=g.node('MixRGB',1,g.source('Base Color'),through,blend_type='MULTIPLY').outputs[0]
    g.put('Base Color',g.mix(o,gold,(.146,.053,.019,1)))
    g.put('Coat Tint',(.995,.885,.689,1))
    g.put('Metallic',g.mul(g.source('Metallic'),g.linear(o,-.69,1)))
    # An interrupted, longer roller pass under the lacquer.
    wave=g.cos(g.mul(g.add(s,g.linear(pool,.11,-.055)),tau/.94))
    turn=g.mul(wave,g.cut(g.add(cloud,g.mul(mop,.36)),.57,2.63))
    cuts=g.add(g.mul(score,-.82),g.add(g.mul(pores,-.62),g.mul(turn,.109)))
    shift=g.add(g.add(g.mul(o,.169),g.mul(score,.102)),g.linear(mop,.092,-.069))
    g.put('Roughness',g.linear(g.add(g.source('Roughness'),shift),1,0,True))
    g.put('Coat Roughness',g.linear(g.add(g.source('Coat Roughness'),g.mul(shift,.58)),1,0,True))
    for k,H in (('Normal',.022),('Coat Normal',.008)):
        bump=g.node('Bump',.49,H)
        g.wire(bump.inputs['Normal'],g.source(k))
        g.wire(bump.inputs['Height'],cuts)
        g.put(k,bump.outputs[0])
    # Full complex conductor only where the film is rubbed through.
    uncoated=metal.conductor(g)
    g.wire(g.out.inputs['Surface'],g.node('MixShader',bare,g.bs.outputs[0],uncoated.outputs[0]).outputs[0])
    slot.material=g.material
