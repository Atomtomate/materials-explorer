"""Test the last cover treatment independently of the brass finish.

The exterior is cold-polished. Keep an etched fraction on the front and
put the stronger white scatter on the protected inner face. The same
0.52 mm wall is hit from both sides. No emission or light-path switches.
"""
from scenes.studies.reading_lamp.examples.fitting.engraving import Layer
from . import finish,tooling


def flash(part,share=.235,transmit=.56):
    """The protected white facing sits on the existing glass wall."""
    outer,inner=part.material_slots
    g=Layer(outer.material,'Light etch · inner flash')
    surface=g.out.inputs['Surface'].links[0].from_node
    assert surface.type=='MIX_SHADER'
    glass=surface.inputs[1].links[0].from_node
    assert glass.type=='BSDF_GLASS' and surface.inputs[2].links[0].from_node==g.bs
    # Keep the same wetting pattern and range as the earlier trial. Only
    # change the mean fraction of the interface polished clear.
    matte=surface.inputs[0].links[0].from_socket
    g.wire(surface.inputs[0],g.linear(matte,1.,share-.4605,True))
    outer.material=g.material
    inner.material=finish.flashed(transmit)


def wipe(shade):
    """Redirect one remaining long, axial contact on the old metal.

    The first brass used a short, partially abraded area in object X.
    That left a few almost upright scores on the outer polish. Test a
    finite stroke with a curved lead. Keep the same duty, mask and depth.
    """
    slot,=[s for s in shade.material_slots if 'unmodulated finish' in s.material.name]
    g=Layer(slot.material,'Polish · oblique wipe')
    s,x,y=tooling.frame(g)
    found=[]
    for node in g.tree.nodes:
        if node.type!='VECT_MATH' or node.operation!='MULTIPLY' or node.inputs[1].is_linked:
            continue
        vector=node.inputs[1].default_value
        if not all(abs(v*t-1.)<.0001 for v,t in zip(vector,(.14,4.8,6.4))):
            continue
        found.append(node)
    start,=found
    target,=[t.to_node for t in start.outputs[0].links]
    assert target.type=='TEX_NOISE'
    phase=g.add(g.mul(g.a,3.),g.mul(s,.169))
    u=g.add(s,g.add(g.mul(g.cos(phase),1.53),g.mul(x,.073)))
    stroke=tooling.feed(g,u,x,y,8.35)
    g.wire(target.inputs['Vector'],g.vector('MULTIPLY',stroke,(1/.14,)*3))
    slot.material=g.material
