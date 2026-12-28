"""One neutral air-to-glass surface, blue absorption in the physical gap.

Keep the same body, outer normal, silver foil and lighting as the tinted
crossing. Only nested rays entering via the blue annulus can reach the
carrier. All remaining exterior materials are opaque on this solid.
"""
from .engraving import Layer
from . import laminate


def apply(parts,kind='bath'):
    laminate.band(parts)
    obj=parts['shade']
    blue,=[q for q in obj.material_slots if 'Blue glass · two interfaces' in q.material.name]
    g=Layer(blue.material,'Kiln blue · clear surface and body colour')
    skin=g.out.inputs['Surface'].links[0].from_node
    assert skin.type=='BSDF_GLASS'
    tint=skin.inputs['Color']
    g.tree.links.remove(tint.links[0])
    tint.default_value=(1,1,1,1)
    # sigma = density * (1 - colour). One scene unit is 1 mm.
    # Choose the coefficients at a double pass of about 0.6 mm. Cycles
    # determines the actual optical path length of each ray in the body.
    density=10.
    sigma=(8.21,5.68,3.54)
    body=g.node('VolumeAbsorption')
    body.inputs['Color'].default_value=(*(1-coeff/density for coeff in sigma),1)
    body.inputs['Density'].default_value=density
    g.wire(g.out.inputs['Volume'],body.outputs[0])
    blue.material=g.material
    if kind=='flint':
        # The ground was brilliant and uniform across the entire sheet.
        # Let wear at the edges of the engraved cuts vary the scatter,
        # keeping the glass boundary and dissolved colour exactly fixed.
        slot,=[q for q in obj.material_slots if 'Silver under cobalt' in q.material.name]
        h=Layer(slot.material,'Silver under cobalt · burnished grain')
        base=h.source('Normal').node
        assert base.type=='BUMP'
        base.inputs['Distance'].default_value=.010
        seed=h.noise(1.37,2.1,distortion=.20)
        metal=h.noise(4.3,1.9,distortion=.24)
        fire=h.noise(.17,1.7)
        field=h.add(h.mul(seed,.65),h.add(metal,h.mul(fire,.38)))
        veil=h.linear(field,1.31,-.85,True)
        bloom=h.cut(field,1.36,5.4)
        g1=h.mix(veil,(.419,.48,.514,1),(.748,.791,.823,1))
        gold=h.mix(h.mul(bloom,.44),g1,(.315,.153,.053,1))
        h.put('Base Color',gold)
        h.put('Roughness',h.linear(h.add(h.mul(seed,.77),metal),.166,.22,True))
        slot.material=h.material
