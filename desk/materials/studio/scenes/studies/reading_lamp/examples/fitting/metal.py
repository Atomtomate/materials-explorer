"""What makes the sheet look like brass under a broad glazed roof?"""
from math import tau
from .engraving import Layer
from scenes.studies.reading_lamp.surfaces import _distance

# Querry 1985, Cu70Zn30, samples from the CC0 refractiveindex.info table.
# Wavelengths 630, 550 and 460 nm stand in for RGB. Not a spectral integration.
INDEX = (.445,.527,.994)
EXTINCTION = (3.522,2.765,1.883)


def conductor(g):
    """Keep the original multiscale roughness and normal on exposed alloy."""
    raw=g.node('BsdfMetallic',fresnel_type='PHYSICAL_CONDUCTOR',distribution='MULTI_GGX')
    raw.inputs['IOR'].default_value=INDEX
    raw.inputs['Extinction'].default_value=EXTINCTION
    for etch,old in [('Roughness','Roughness'),('Normal','Normal'),('Tangent','Tangent'),
                     ('Rotation','Anisotropic Rotation'),('Anisotropy','Anisotropic')]:
        src=g.bs.inputs[old]
        g.wire(raw.inputs[etch],src.links[0].from_socket if src.links else src.default_value)
    g.wire(g.out.inputs['Surface'],raw.outputs[0])
    return raw


def polish(g,mode):
    h,a=g.h,g.a
    # The turning witness follows the shoulder. A second polishing pass
    # falters at the roots of the 24 shallow ribs, then dies on the skirt.
    phase=g.mul(a,24)
    fold=g.linear(g.cos(phase),-.5,.5)
    skirt=_distance(g,h,2.35,1.31)
    upper=_distance(g,h,34.9,3.8)
    crown=_distance(g,h,20,16.3)
    shelter=g.mul(crown,fold)
    bath=g.noise(10.24,3.2,distortion=.24)
    dross=g.noise(1.81,2.71,distortion=.32)
    grit=g.noise(.17,1.8)
    cloud=g.add(g.mul(bath,.90),g.add(g.mul(dross,.63),g.mul(grit,.31)))
    oxidation=g.cut(g.add(cloud,g.mul(shelter,.26)),1.145,4.42)
    root=g.mul(g.math('MAXIMUM',upper,skirt),g.linear(cloud,1.64,-.91,True))
    # A buffing mop catches the high points. Preserve the exposed ridges
    # inside the softer vertical return rather than painting lighting cues.
    abrade=g.mul(g.mul(crown,g.linear(fold,-1,1)),g.linear(dross,1.4,-.23,True))
    field=g.add(g.mul(oxidation,.45),g.mul(root,.87))
    oxide=g.linear(g.add(g.mul(field,.9),g.mul(shelter,.13)),1,0,True)
    # Tool grooves follow a meridian parameter with a slow phase drift.
    # Restrict deeper cuts to occasional lathe starts and the lower shoulder.
    drift=g.linear(g.noise(4.44,2.4),.072,-.036)
    u=g.add(h,g.add(drift,g.mul(g.r,-.143)))
    starts=g.node('CombineXYZ',u,g.dot(g.object,(.025,.009,0)),g.mul(g.r,.069)).outputs[0]
    sections=g.noise(.55,2.5,starts)
    witness=g.cut(g.cos(g.mul(u,tau/.201)),.65,2.85)
    witness=g.mul(witness,g.cut(sections,.43,4.7))
    pressed=g.mul(g.mul(_distance(g,h,8.1,7.44),witness),g.linear(bath,1.6,-.26,True))
    # Finite, oblique buffing marks. A few undulations cross the radial
    # brush lines where a handled part has been wiped around its rim.
    arc=g.add(g.mul(g.cos(g.add(g.mul(a,3),g.mul(h,.148))),2.1),g.mul(h,.87))
    stroke=g.node('CombineXYZ',arc,g.dot(g.object,(.0032,.0057,0)),g.mul(h,.036)).outputs[0]
    wiped=g.cut(g.noise(.083,1.5,stroke,.025),.649,9.3)
    rubbed=g.mul(wiped,g.cut(dross,.54,4.6))
    wiped=g.mul(rubbed,_distance(g,h,9,7))
    field=g.add(g.mul(abrade,.36),g.add(g.mul(wiped,.89),g.mul(pressed,.37)))
    removal=g.linear(field,1,0,True)
    oxide=g.mul(oxide,g.linear(removal,-.86,1))
    # Derive the bare colour at the metal/film boundary. The amber finishes
    # are art-directed approximations of a film with two-way absorption.
    nfilm=1.49
    R=tuple(((n-nfilm)**2+k*k)/((n+nfilm)**2+k*k) for n,k in zip(INDEX,EXTINCTION))
    exposed=g.mix(g.linear(g.add(bath,removal),.87,-.16,True),
                  (*(r*t for r,t in zip(R,(.737,.513,.268))),1),(*R,1))
    tone=g.mix(oxide,exposed,(.171,.064,.023,1))
    old=g.source('Roughness')
    micro=g.add(g.mul(wiped,.203),g.mul(pressed,.085))
    matte=g.add(g.add(g.mul(shelter,.061),g.mul(oxide,.119)),micro)
    rough=g.linear(g.add(g.mul(old,.82),g.add(matte,g.mul(abrade,-.033))),1,.048,True)
    g.put('Base Color',tone)
    g.put('Roughness',rough)
    g.put('Metallic',g.linear(oxide,-.68,1,True))
    g.put('Coat Weight',g.linear(g.add(g.mul(oxide,.81),removal),-.58,.52,True))
    g.put('Coat Roughness',g.linear(g.add(g.mul(g.source('Coat Roughness'),.86),
            g.add(g.mul(oxide,.15),g.mul(micro,.67))),1,.059,True))
    g.put('Coat Tint',(.991,.908,.719,1))
    if mode in ('honey','satin'):
        # The visibly warm cast of the thin shell belongs to the applied
        # finish. Maintain a cooler brass glint where the film is rubbed.
        gold=g.mix(g.linear(g.add(g.mul(removal,.64),g.mul(bath,.51)),1,0,True),
            (.624,.318,.083,1),(.81,.567,.251,1))
        g.put('Base Color',g.mix(oxide,gold,(.18,.076,.027,1)))
        g.put('Roughness',g.linear(rough,1,.028 if mode=='honey' else .061,True))
        g.put('Coat Weight',g.linear(g.add(g.mul(oxide,.62),removal),-.46,.46,True))
        g.put('Coat Tint',(.977,.82,.625,1))
        g.put('Anisotropic',g.linear(oxide,-.32,.71,True))
    for key,scale in [('Normal',.022),('Coat Normal',.01)]:
        bump=g.node('Bump',.54,scale)
        g.wire(bump.inputs['Normal'],g.source(key))
        cuts=g.add(g.mul(pressed,-.39),g.add(g.mul(wiped,-.84),g.mul(oxide,.38)))
        g.wire(bump.inputs['Height'],cuts)
        g.put(key,bump.outputs[0])


def bell(part,mode):
    source,=[slot for slot in part.material_slots if 'Bell · radial brush' in slot.material.name]
    g=Layer(source.material,'Worked sheet · '+mode)
    if mode=='alloy':
        conductor(g)
    else:
        polish(g,mode)
        if mode in ('burnished','tinted'):
            burnish(g,mode=='burnished')
    source.material=g.material


def burnish(g,finish):
    """Compare the toned substrate alone, then the actual finishing passes.
    Low frequency movement in a spinning pass affects both the metal and
    the film. The metal holds the finer score, while the coat fills it.
    """
    h=g.h
    fog=g.noise(10.24,3.2,distortion=.24)
    mottle=g.noise(2.07,2.4,distortion=.28)
    fold=g.linear(g.cos(g.mul(g.a,24)),.5,.5)
    shoulder=_distance(g,h,17.4,16.3)
    ridge=g.mul(fold,shoulder)
    relief=g.add(g.mul(ridge,.36),g.add(g.mul(fog,.69),g.mul(mottle,.47)))
    patch=g.linear(relief,1.39,-.48,True)
    # Model an amber transparent toner over the same brushed sheet.
    through=g.mix(patch,(.818,.471,.208,1),(.992,.853,.588,1))
    stock=g.node('MixRGB',1,g.source('Base Color'),through,blend_type='MULTIPLY').outputs[0]
    g.put('Base Color',stock)
    g.put('Coat Tint',(.991,.889,.671,1))
    if not finish:
        return
    # The roller travels in a shallow arc. A wandering pass of the buff
    # crosses its wake. No seam at +/- pi, or behind the reflector.
    e=g.dot(g.object,(.048,.052,0))
    drift=g.linear(g.noise(4.4,2.1),.124,-.062)
    u=g.add(g.add(h,drift),g.mul(g.r,-.24))
    machine=g.node('CombineXYZ',u,g.mul(e,.19),g.mul(g.r,.123)).outputs[0]
    ribs=g.noise(1.48,1.25,machine,.062)
    nip=g.cut(g.noise(.684,1.71,machine,.02),.657,8.5)
    x=g.node('CombineXYZ',g.add(u,g.mul(e,.49)),g.mul(e,.24),g.mul(h,.07)).outputs[0]
    cloth=g.noise(1.06,2.5,x,.32)
    scuff=g.cut(g.noise(.112,1.8,x,.18),.685,9)
    lap=g.mul(scuff,g.cut(cloth,.427,4.2))
    nick=g.cut(g.add(g.noise(.21,2.2),g.mul(mottle,.39)),.937,6.6)
    first=g.linear(shoulder,.77,.24,True)
    skin=g.add(g.mul(first,g.add(ribs,g.mul(nip,-.126))),g.mul(cloth,.36))
    pit=g.mul(nick,g.linear(fog,-1.34,1.26,True))
    relief=g.add(g.mul(pit,.85),g.mul(lap,.48))
    # Dark points are in the same places as the interrupted film and
    # the discontinuities in the brush pattern.
    tool=g.add(g.mul(nip,.049),g.add(g.mul(relief,.137),g.linear(cloth,.088,-.048)))
    g.put('Roughness',g.linear(g.add(g.source('Roughness'),tool),1,0,True))
    g.put('Coat Roughness',g.linear(g.add(g.source('Coat Roughness'),g.mul(tool,.58)),1,0,True))
    g.put('Base Color',g.mix(g.mul(pit,.39),stock,(.126,.044,.017,1)))
    for key,height,depth in (('Normal',.065,.62),('Coat Normal',.047,.31)):
        bump=g.node('Bump',.74,height)
        g.wire(bump.inputs['Normal'],g.source(key))
        g.wire(bump.inputs['Height'],g.add(skin,g.mul(relief,-depth)))
        g.put(key,bump.outputs[0])
