"""Light-responsive varnish, cut brass, fired cobalt and dyed paper.

The grain follows each workshop operation. Scratches break the coat, expose
a substrate and alter the normal. They never add their own light.
"""
import bpy
from ..trial.pigment import Binder, page_ink


def wax(g):
    # The long fibres turn with the writing desk. Two directions of the
    # chisel show up in the stain where a strip of wax has lifted.
    fine=g.hatch((.039,.02,.004),(.048,.146,.271),(.006,.36,.013))
    pull=g.hatch((.012,.003,.008),(.021,.116,.067),(.012,.046,.006))
    broad=g.hatch((.009,.014,.006),(.009,.051,.035),(-.003,.064,.017))
    grain=g.grain((6.3,1.36,1.87),3.12,.51)
    scar=g.cut(g.add(g.mul(pull,.58),g.mul(fine,.51)),.642,9.23)
    broken=g.cut(g.add(g.mul(fine,.68),g.mul(grain,.39)),.514,10.41)
    cut=g.mul(scar,broken)
    wear=g.cut(g.grain((39,11,45),4.21,.57),.418,5.08)
    polish=g.mul(wear,g.linear(broad,1.72,-.16,True))
    # Blue-black stain remaining under the worn chestnut shellac.
    timber=g.source('Base Color')
    pigment=g.mix(.77,g.times(timber,(.92,.76,1.29)),(.016,.012,.043,1))
    stain=g.mix(g.mul(wear,.719),pigment,g.times(timber,(1.371,1.628,2.911)))
    stroke=g.cut(g.add(g.mul(pull,.72),g.mul(grain,.37)),.483,6.37)
    wash=g.mix(stroke,(.012,.008,.024,1),(.083,.068,.136,1))
    dry=g.mix(g.linear(fine,.62,.121,True),stain,wash)
    sapwood=g.mix(g.linear(wear,.61,.236),(.137,.061,.023,1),(.427,.217,.092,1))
    # Give the wax a tooth. The grain breaks up the reflected sky and the
    # raking sun catches patches of exposed chestnut in the polished top.
    chisel=g.hatch((.092,.00,.011),(.008,.113,.616),(.004,.41,-.016))
    tooth=g.cut(g.add(g.mul(pull,.573),g.add(g.mul(chisel,.484),g.mul(fine,.39))),.699,9.43)
    split=g.cut(g.add(g.mul(fine,.557),g.mul(chisel,.531)),.677,12.16)
    shade=g.linear(g.add(g.mul(tooth,.6),g.mul(pull,.67)),1.02,-.134,True)
    tex=g.times(g.mix(g.mul(cut,.931),dry,sapwood),(.949,.944,1.31))
    color=g.mix(shade,g.times(tex,(.526,.791,1.04)),g.times(tex,(1.31,1.37,1.176)))
    bark=g.mix(g.cut(pull,.49,9.8),(.023,.017,.041,1),(.215,.169,.069,1))
    g.put('Base Color',g.mix(g.mul(split,.79),color,bark))
    g.put('Roughness',g.linear(g.add(g.mul(tooth,.297),g.mul(pull,.416)),1.,.134))
    g.put('Coat Roughness',g.linear(g.add(g.mul(tooth,.172),g.mul(fine,.224)),1.,.018))
    g.put('Coat Weight',g.linear(g.add(g.mul(tooth,-.364),g.mul(polish,.216)),1.,.425,True))
    g.put('Anisotropic',.451)
    g.relief(g.add(g.add(g.mul(fine,.369),g.mul(chisel,.713)),g.mul(tooth,-.327)),.651,.553)


def machined(g,kind):
    # Circular striations at the wheel, longitudinal scratches on the pipes.
    spin=g.node('SeparateXYZ',g.object).outputs
    x=g.add(spin['X'],315)
    z=g.add(spin['Z'],12)
    radial=g.math('SQRT',g.add(g.mul(x,x),g.mul(z,z)))
    spindle=spin['Y'] if kind!='copper' else g.add(radial,spin['Y'])
    brush=g.grain((8,1.28,5),2.72,.38)
    velvet=g.grain((1.57,.82,1.12),3.51,.354)
    longitude=g.math('SINE',g.add(g.mul(spindle,19),g.mul(brush,4.1)))
    turning=g.math('SINE',g.add(g.mul(radial,13),g.mul(velvet,2.1)))
    facing=g.math('ABSOLUTE',g.dot(g.geo['Normal'],(0,1,0)))
    groove=g.add(g.mul(facing,turning),g.mul(g.linear(facing,-1,1),longitude))
    scratch=g.hatch((.036,-.006,.052),(.21,.57,.047),(.02,.01,.58))
    pits=g.cut(g.add(g.mul(scratch,.72),g.mul(velvet,.41)),.725,9.3)
    patina=g.cut(g.grain((29.4,19.1,14.4),3.37,.57),.503,5.74)
    scab=g.mul(patina,g.linear(pits,.714,.29))
    low={'gold':.127,'brass':.185,'copper':.166,'olive':.246,'bronze':.284}[kind]
    base=g.source('Base Color')
    if kind=='brass':
        base=g.mix(.62,base,(.776,.383,.082,1))
    elif kind=='gold':
        base=g.mix(.68,base,(.949,.621,.211,1))
    elif kind=='copper':
        base=g.mix(.65,base,(.83,.232,.085,1))
    stain=(.099,.044,.023,1) if kind!='copper' else (.031,.073,.064,1)
    g.put('Base Color',g.mix(g.mul(scab,.48),base,stain))
    g.put('Roughness',g.linear(g.add(g.add(g.mul(brush,.119),g.mul(scab,.178)),g.mul(pits,.154)),1.,low-.068,True))
    g.relief(g.add(g.mul(groove,.021),g.add(g.mul(scratch,.29),g.mul(pits,-.38))),.074,.34)


def fired(g):
    # Reduced cobalt under a clear lead glaze. A few chips originate at the
    # convex bend and the two seams where the spinner gripped the casting.
    speck=g.grain((1.7,.97,2.5),4.4,.616)
    dapple=g.grain((12,8.4,22),4.16,.65)
    pool=g.grain((72,43,78),3.17,.816)
    grain=g.hatch((.065,.044,.017),(.142,.37,.11),(.086,.042,.17))
    thickness=g.linear(g.add(g.mul(dapple,.6),g.add(g.mul(pool,.361),g.mul(speck,.244))),2.85,-1.204,True)
    base=g.mix(thickness,(.0011,.0051,.0181,1),(.0038,.033,.18,1))
    violet=g.cut(g.add(g.mul(dapple,.56),g.mul(grain,.63)),.653,8.61)
    pigment=g.mix(g.mul(violet,.378),base,(.017,.026,.172,1))
    y=g.dot(g.object,(0,1,0))
    ripple=g.linear(dapple,7.5,-3.75)
    position=g.add(y,ripple)
    thin=g.add(g.linear(g.math('ABSOLUTE',g.add(position,-82)), -.086,1,True),
               g.linear(g.math('ABSOLUTE',g.add(position,-28)), -.117,1,True))
    bright=g.cut(g.add(g.add(g.mul(grain,.36),g.mul(speck,.337)),g.mul(dapple,.459)),.731,18.3)
    loss=g.cut(g.add(bright,g.add(g.mul(thin,.58),g.mul(pool,.61))),1.217,12.36)
    g.put('Base Color',g.mix(loss,pigment,(.874,.414,.086,1)))
    g.put('Metallic',g.linear(loss,.78,.14))
    g.put('Roughness',g.linear(g.add(g.mul(loss,.21),g.mul(grain,.16)),1,.127))
    g.put('Coat Weight',g.linear(loss,-.764,.858))
    g.put('Coat IOR',1.525)
    g.put('Coat Roughness',g.linear(g.add(speck,g.mul(dapple,.61)),.093,.009))
    g.relief(g.add(g.mul(grain,.25),g.add(g.mul(dapple,.547),g.mul(loss,-.85))),.226,.491)


def atlas(first):
    page_ink('Recto')
    g=page_ink('Verso')
    pos=g.node('SeparateXYZ',g.object).outputs
    x=g.linear(pos['X'],.0174,-2.945)
    width=g.linear(g.mul(x,x),-1.11,1.25,True)
    y=g.add(pos['Z'],g.mul(x,-10))
    y=g.add(y,g.mul(g.mul(x,x),-56))
    for delta,color in [(-14,(1,.093,.003)),(-4,(1,.524,.014)),(5,(.063,1,.41)),
                         (14,(.03,.319,1.16)),(22,(.531,.067,.71))]:
        dist=g.math('ABSOLUTE',g.add(y,-(14+delta)))
        mask=g.mul(width,g.linear(dist,-.059,1,True))
        g.spark(g.mul(mask,first*.641),color)


def paint(m,first,day,haze,red):
    for k,gain in {'leather':(.653,.602,.427),'wall':(.597,.59,1.03),'navy':(.658,.741,1.14),
                   'vellum':(.846,.837,.89),'jade':(.732,1.07,.444),'oak':(.75,.678,.75),
                   'cloth':(.503,.626,1.093)}.items():
        Binder(m[k]).tone(gain)
    Binder(bpy.data.materials['Indigo paper']).tone((.637,.791,.854))
    Binder(m['foil']).put('Emission Strength',.391)
    wax(Binder(m['wood']))
    for k in ('gold','brass','olive','bronze','copper'):
        machined(Binder(m[k]),k)
    fired(Binder(m['blue']))
    Binder(m['blue']).tone((.526,.698,1.213))
    for k in ('navy','wall','inkwood','leather'):
        g=Binder(m[k])
        a=g.grain((5,21,6),4.1,.71)
        b=g.grain((1.91,1.35,1.71),3.3,.28)
        paint=g.hatch((.049,-.031,.083),(.009,.011,.003),(.002,.006,.077))
        dry=g.cut(g.add(g.mul(a,.457),g.mul(paint,.62)),.543,7.42)
        tint=(1.376,1.37,1.42) if k!='leather' else (1.3,1.226,1.17)
        old=g.source('Base Color')
        g.put('Base Color',g.mix(dry,g.times(old,(.841,.862,.877)),g.times(old,tint)))
        g.relief(g.add(g.mul(a,.6),g.mul(b,.52)),.204 if k=='leather' else .51,.46)
    # A progressively cooler range in the far passage. This is a camera
    # veil only, with no energy added to the diffuse bounce.
    mist=(.004+day*.047+haze*.023,.011+.068*day+.024*haze,.036+.179*day+.072*haze)
    for k in ('wall','navy','oak','inkwood','walnut','cloth','woad','linen','leather',
              'chestnut','blackwood','jade',*('bind'+str(i) for i in range(8))):
        Binder(m[k]).air(.026+.086*day,mist)
    atlas(first)
