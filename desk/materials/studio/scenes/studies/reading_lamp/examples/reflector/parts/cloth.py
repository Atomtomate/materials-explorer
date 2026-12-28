"""One polishing variable on the convex bell. Leave the turning alone.

The finite contact of the mop crosses a circular pass at a shallow
angle. The head follows pigment, roughness and height already found in
the stock finish. No view direction or lamp position enters the shader.
"""
from scenes.studies.reading_lamp.examples.fitting.engraving import Layer
from . import tooling

# k, meridian rate per mm, angular slope, phase, length-to-width factor
# Each operation wraps on itself. Blow-up at the axis is avoided by
# making arc displacement proportional to the radius of the actual sheet.
PASSES={
    (1.09,):(5,.058,.20,.81,3.8),
    (.083,):(4,-.067,.31,1.34,8.5),
    (1.48,.684):(6,.053,.085,.16,3.25),
    (1.06,.112):(4,.079,.32,4.59,3.15),
}


def trace(shade,scale=1.):
    slot,=[s for s in shade.material_slots
           if any(text in s.material.name for text in ('unmodulated finish','Polish · oblique wipe'))]
    g=Layer(slot.material,'Warm brass · hand dressed')
    s,x,y=tooling.frame(g)
    found=set()
    # Leave the .385/.116 and .55 mm circular fields and the lathe
    # feed witness unchanged. Scuffs use only the last polishing pass.
    for node in list(g.tree.nodes):
        if node.type!='COMBXYZ':
            continue
        targets=[link.to_node for link in node.outputs[0].links]
        if not targets or not all(item.type=='TEX_NOISE' for item in targets):
            continue
        sizes=tuple(round(1/t.inputs['Scale'].default_value,3) for t in targets)
        if sizes not in PASSES:
            continue
        assert sizes not in found
        found.add(sizes)
        k,lead,slope,phase,ratio=PASSES[sizes]
        # u = s + r*(slope/k)*cos(k a + lead s + phase).
        # The angular derivative w.r.t. arc length has magnitude at
        # most 'slope'. A short shared drift slightly interrupts the cut.
        angle=g.add(g.mul(g.a,k),g.linear(s,lead,phase))
        wave=g.mul(g.mul(g.r,slope*scale/k),g.cos(angle))
        warp=g.linear(g.noise(4.4,2.1),.124,-.062)
        u=g.add(g.add(s,warp),wave)
        frame=tooling.feed(g,u,x,y,ratio)
        for t in targets:
            g.wire(t.inputs['Vector'],frame)
    assert found==set(PASSES),found
    slot.material=g.material
