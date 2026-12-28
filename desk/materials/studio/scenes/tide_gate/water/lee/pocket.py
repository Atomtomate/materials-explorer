"""An inexpensive bulk slope approximation for a local reduction in wind input.

Build after the frozen arc and the quiet wave material. The visible upper
stone edge sets the origin and width. The 30 H cutoff and 0.80 floor are
design choices, checked against the separate energy estimate in wind.py.
"""
from math import hypot
if __package__:
    from . import bound
    from .directional import WEST,FRONT,SKEW,check_arc
else:
    import bound
    from directional import WEST,FRONT,SKEW,check_arc

SOURCES = ('directional.py',)
PREFIX = 'T3 · Wind pocket · '
H = .278
ARC = hypot(1.,SKEW)
SETBACK = 1.90/ARC
LEFT = (.291*1.90+.17)*ARC-SKEW*SETBACK
RIGHT = LEFT+(2.94-.17)*ARC
SPAN = (LEFT-2.*H, LEFT+2.*H, RIGHT-2.*H, RIGHT+2.*H)
REACH = (0., 3.*H, 22.*H-SETBACK, 30.*H-SETBACK)
FLOOR = .80


def gain_numpy(mode,x,y,kx=0.,ky=0.):
    """Pure numeric copy of the shader for the independent registration."""
    from optical import band
    if mode!='pocket':
        raise ValueError(mode)
    d = (FRONT-y-SKEW*(x-.9))/ARC
    u = (x-WEST)*ARC+SKEW*d
    return 1.-(1.-FLOOR)*band(d,REACH)*band(u,SPAN)


def build(scene):
    check_arc(scene)
    graph,bump,pos = bound.inspect(scene)
    port = bump.inputs['Strength']
    if port.is_linked or any(n.label.startswith('T3 · Dry face · ') for n in graph.nodes):
        raise ValueError('Choose a single treatment for the local ripples')
    g = bound.Ramps(graph,PREFIX)
    try:
        x,y = g.xy(pos)
        q = g.op('MULTIPLY_ADD',g.op('SUBTRACT',x,.9),SKEW,y,label='Q along the landing')
        d = g.op('MULTIPLY',g.op('SUBTRACT',FRONT,q),1./ARC,label='From the wall in metres')
        u = g.op('MULTIPLY_ADD',g.op('SUBTRACT',x,WEST),ARC,
                 g.op('MULTIPLY',SKEW,d),label='Along the wall')
        shelter = g.op('MULTIPLY',g.band(d,REACH),g.band(u,SPAN))
        g.link(g.op('MULTIPLY_ADD',shelter,FLOOR-1.,1.,label='Short wave strength'),port)
        return dict(state='pocket',nodes=len(g.nodes),objects=0,lights=0,height=H,
                    reach=REACH,span=SPAN,floor=FLOOR)
    except Exception:
        g.undo()
        raise


def restore(scene):
    graph,bump,_ = bound.inspect(scene)
    nodes = [n for n in graph.nodes if n.label.startswith(PREFIX)]
    if not nodes:
        return
    assert bump.inputs['Strength'].links[0].from_node in nodes
    for node in nodes[::-1]:
        graph.nodes.remove(node)
    assert not bump.inputs['Strength'].is_linked
