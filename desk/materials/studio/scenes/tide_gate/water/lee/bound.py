"""An upper bound on clarity, for measurement only. Affects no mesh heights.

Call build(scene) once after the model-13 quiet ripples. restore(scene)
removes the added nodes, leaving the original graph and all sockets intact.
"""
from math import isclose

SEA = 'Water · Open tide'
LABEL = 'Local capillary ridges'
PREFIX = 'T3 · Landing limit · '
# Four numbers are the two blend ramps. Q grows up the flight.
X = (-.43, .22, 5.25, 6.37)
Q = (1.45, 2.85, 9.45, 10.43)


def inspect(scene):
    graph = scene.objects[SEA].data.materials[0].node_tree
    bump, = (n for n in graph.nodes if n.type == 'BUMP' and n.label == LABEL)
    geom, = (n for n in graph.nodes if n.type == 'NEW_GEOMETRY')
    assert bump.inputs['Height'].is_linked and not bump.inputs['Normal'].is_linked
    assert isclose(bump.inputs['Distance'].default_value, .01, abs_tol=1.e-7)
    assert bump.inputs['Strength'].default_value == 1.
    assert not bump.invert
    return graph, bump, geom.outputs['Position']


class Ramps:
    """Only world space enters the ramps. Tapers use cubic smoothstep."""
    def __init__(self, graph, prefix):
        self.graph = graph
        self.prefix = prefix
        self.nodes = []
        if any(n.label.startswith(prefix) for n in graph.nodes):
            raise ValueError('This landing treatment is already active')

    def make(self, kind, key):
        node = self.graph.nodes.new('ShaderNode'+kind)
        self.nodes.append(node)
        node.label = self.prefix+key
        k = len(self.nodes)-1
        node.location = (300*(k%6), -3400-265*(k//6))
        return node

    def link(self, source, target):
        if isinstance(source, (int,float,tuple)):
            target.default_value = source
        else:
            self.graph.links.new(source, target)

    def xy(self, pos):
        n = self.make('SeparateXYZ','World metres')
        self.link(pos, n.inputs[0])
        return n.outputs[0], n.outputs[1]

    def op(self, key, *terms, label=''):
        n = self.make('Math',label or key.lower())
        n.operation = key
        for value,socket in zip(terms,n.inputs):
            self.link(value,socket)
        return n.outputs[0]

    def smooth(self, value, low, high, label='Feather'):
        n = self.make('MapRange',label)
        n.interpolation_type, n.clamp = 'SMOOTHSTEP', True
        self.link(value,n.inputs[0])
        self.link(low,n.inputs[1])
        self.link(high,n.inputs[2])
        return n.outputs[0]

    def band(self, value, ramps):
        a,b,c,d = ramps
        return self.op('MULTIPLY',self.smooth(value,a,b),self.smooth(value,d,c))

    def undo(self):
        for node in self.nodes[::-1]:
            self.graph.nodes.remove(node)


def build(scene):
    graph,bump,pos = inspect(scene)
    port = bump.inputs['Strength']
    if port.is_linked:
        raise ValueError('Capillary strength already has a source')
    g = Ramps(graph, PREFIX)
    try:
        x,y = g.xy(pos)
        q = g.op('MULTIPLY_ADD',g.op('SUBTRACT',x,.9),1.02,y,label='Q along the landing')
        cover = g.op('MULTIPLY',g.band(x,X),g.band(q,Q))
        g.link(g.op('SUBTRACT',1.,cover,label='Short wave strength'),port)
        return dict(state='upper bound',x=X,q=Q,nodes=len(g.nodes),objects=0,lights=0)
    except Exception:
        g.undo()
        raise


def restore(scene):
    graph,bump,_ = inspect(scene)
    nodes = [n for n in graph.nodes if n.label.startswith(PREFIX)]
    if not nodes:
        return
    assert bump.inputs['Strength'].links[0].from_node in nodes
    for node in nodes[::-1]:
        graph.nodes.remove(node)
    assert not bump.inputs['Strength'].is_linked
