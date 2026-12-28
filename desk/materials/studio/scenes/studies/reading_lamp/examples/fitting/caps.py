"""Close finishes on the seven slotted head domes. The slot is real geometry."""
from math import cos,sin,pi
from .engraving import Layer
from scenes.studies.reading_lamp.surfaces import _distance


def polish(slot,scale,angle,film):
    g=Layer(slot.material,'Screw · oxide' if film else 'Screw · relieved')
    # Signed radial distance to the finite driver opening, in units of
    # the 8.6 mm master cap. The small heads are turned to the same section.
    q=1/scale
    x=g.math('ABSOLUTE',g.dot(g.object,(q*cos(angle),q*sin(angle),0)))
    y=g.math('ABSOLUTE',g.dot(g.object,(-q*sin(angle),q*cos(angle),0)))
    along=g.math('MAXIMUM',g.add(x,-2.8),0)
    d=g.math('SQRT',g.add(g.mul(along,along),g.mul(y,y)))
    rim=_distance(g,d,.462,.137)
    crown=_distance(g,g.mul(g.r,q),4.189,.23)
    shoulder=g.math('MAXIMUM',rim,crown)
    # A fine, near-circular turning in the steel and much finer chatter
    # from a second lapping pass. Pitch stays in real mm on all diameters.
    arc=g.node('CombineXYZ',g.r,g.mul(g.h,.064),g.dot(g.object,(.025,.017,0))).outputs[0]
    lap=g.noise(.114,2,arc,.035)
    pass2=g.noise(.047,1.36,arc)
    field=g.noise(.82,2.4,distortion=.12)
    spice=g.noise(.085,1.62)
    wear=g.mul(shoulder,g.linear(g.add(lap,g.mul(field,.46)),1.52,-.30,True))
    # Put the faint tool trace on the flank of the slot, never inside the
    # floor. It is not a second black line standing in for a screw cut.
    slip=g.mul(g.mul(_distance(g,d,.61,.173),_distance(g,x,2.21,1.21)),
               g.cut(g.add(spice,g.mul(field,.4)),.71,7.3))
    haze=g.add(g.linear(lap,.091,-.046),g.linear(field,.144,-.07))
    dark=g.mix(g.linear(field,.7,.08,True),(.334,.398,.469,1),(.561,.603,.664,1))
    white=g.mix(g.linear(lap,.98,-.19,True),(.45,.48,.495,1),(.815,.831,.852,1))
    tint=g.mix(g.linear(g.add(wear,g.mul(slip,.48)),.94,.04,True),dark,white)
    g.put('Base Color',tint)
    g.fixed('Coat Weight',0)
    g.fixed('Metallic',1.)
    g.fixed('Anisotropic',.46)
    g.put('Roughness',g.linear(g.add(haze,g.add(g.mul(wear,-.076),g.mul(slip,.165))),1,.228,True))
    micro=g.add(g.mul(lap,.49),g.mul(pass2,.25))
    height=g.add(micro,g.add(g.mul(spice,.17),g.mul(slip,-.43)))
    g.cut_plate(height,.014,.47)
    if film:
        # A non-absorbing Cycles interference layer. Its real IOR is
        # inspired by magnetite. No claim to an oxide spectrum or thickness
        # measured from this hypothetical lamp.
        g.put('Thin Film IOR',2.3435)
        thickness=g.add(g.linear(field,8,film-4),g.linear(spice,2,-1))
        exposed=g.linear(g.add(g.mul(shoulder,1.11),g.mul(slip,.64)),-1.48,1.23,True)
        g.put('Thin Film Thickness',g.mul(thickness,exposed))
    slot.material=g.material


def heads(parts,mode):
    screws=[('pivot.screw',4.3,.69),('pivot.left.bolt',1.56,.71),('pivot.right.bolt',1.56,-.71)]
    screws+=[(f'foot.screw.{i}',2,-.5555+pi*(i+.5)/2) for i in range(4)]
    for i,(name,r,t) in enumerate(screws):
        film={'mirror':0,'temper':(63,47,85)[min(2,i)],'blue':85,'straw':47,
              'silver':0 if not i else 85}[mode]
        polish(parts[name].material_slots[0],r/4.3,t,film)
