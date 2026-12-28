"""Shared Cycles finishes for the instrument and the navigational structures."""
import bpy


class Nodes:
    """Small adapter for the same scalar operations in the sky and on the quay."""
    def __init__(self, owner):
        owner.use_nodes = True
        self.graph = owner.node_tree
        self.graph.nodes.clear()
        self.rows = {}

    def add(self, kind, label='', depth=None):
        n = self.graph.nodes.new('ShaderNode'+kind)
        n.label = label
        if depth is not None:
            self.place(n, depth)
        return n

    def place(self, node, depth=None):
        if depth is None:
            depth = max((round(k.from_node.location.x/250)+1
                         for a in node.inputs for k in a.links), default=0)
        node.location = (depth*250, -self.rows.get(depth, 0))
        self.rows[depth] = self.rows.get(depth, 0)+max(200, 125+len(node.inputs)*21)
        return node

    def link(self, source, sock):
        if isinstance(source, bpy.types.NodeSocket):
            self.graph.links.new(source, sock)
        else:
            sock.default_value = source

    def op(self, op, *inputs, label='', clamp=False, vec=False):
        n = self.add('VectorMath' if vec else 'Math', label)
        n.operation = op
        if not vec:
            n.use_clamp = clamp
        for i, v in enumerate(inputs):
            target = n.inputs['Scale'] if op == 'SCALE' and i == 1 else n.inputs[i]
            self.link(v, target)
        self.place(n)
        return n.outputs[1 if op in ('LENGTH','DISTANCE','DOT_PRODUCT') else 0]

    def vec(self, op, *inputs, label=''):
        return self.op(op, *inputs, label=label, vec=True)

    def smooth(self, value, a, b, label=''):
        n = self.add('MapRange', label)
        n.interpolation_type, n.clamp = 'SMOOTHSTEP', True
        self.link(value, n.inputs[0])
        n.inputs[1].default_value, n.inputs[2].default_value = a,b
        return self.place(n).outputs[0]

    def ramp(self, factor, stops, label='', interpolation='EASE'):
        n = self.add('ValToRGB', label)
        r = n.color_ramp
        r.interpolation = interpolation
        r.elements.remove(r.elements[1])
        for i,(p,c) in enumerate(stops):
            e = r.elements.new(p) if i else r.elements[0]
            e.position, e.color = p, (*c,1.)
        self.link(factor, n.inputs[0])
        return self.place(n).outputs[0]

    def mix(self, factor, a, b, label=''):
        n = self.add('MixRGB',label)
        for i, x in enumerate([factor,a,b]):
            if isinstance(x,tuple) and len(x) == 3:
                x = (*x,1.)
            self.link(x,n.inputs[i])
        return self.place(n).outputs[0]

    def noise(self, coord, scale, detail=4., rough=.58, distortion=.14, label=''):
        n = self.add('TexNoise', label)
        for key, x in [('Scale',scale),('Detail',detail),('Roughness',rough),
                       ('Distortion',distortion),('Vector',coord)]:
            self.link(x,n.inputs[key])
        return self.place(n).outputs['Fac']

    def finish(self, shader, key='Surface'):
        n = self.add('OutputMaterial')
        self.link(shader.outputs[0],n.inputs[key])
        self.place(n)


def material(name):
    m = bpy.data.materials.new('T0 · '+name)
    return m,Nodes(m)


def tint(rgb, scale):
    return tuple(x*scale for x in rgb)


def finish(name, rgb, rough, metal=0., *, low=None, patina=None, pattern=7, grain=None,
           coat=0., relief=0., power=0., colour=None, transmit=0., ior=1.5):
    m,g = material(name)
    p = g.add('BsdfPrincipled')
    for key,v in [('Base Color',(*rgb,1)),('Roughness',rough),('Metallic',metal),
                  ('Coat Weight',coat),('Coat Roughness',.115),('IOR',ior),
                  ('Emission Strength',power),('Emission Color',(*(colour or rgb),1)),
                  ('Transmission Weight',transmit)]:
        p.inputs[key].default_value = v
    if low or grain or relief or patina:
        pt = g.add('NewGeometry','Metres',0).outputs['Position']
        pos = g.vec('MULTIPLY',pt,grain) if grain else pt
        mottling = g.noise(pos,pattern,4.7,.58,.35,'Tool marks and wear')
        fine = g.noise(pos,pattern*8.6,2.4,.53,.15,'Pores')
        blend = g.op('MULTIPLY_ADD',fine,.21,g.op('MULTIPLY',mottling,.79))
        stops = [(.24,low or tint(rgb,.47)),(.43,tint(rgb,.76)),(.58,rgb),(.75,tint(rgb,1.14))]
        if patina:
            stops = [(0.,patina),(.292,patina),(.35,low),*stops[1:]]
        base = g.ramp(blend,stops,'Local colour')
        g.link(base,p.inputs['Base Color'])
        r = g.op('MULTIPLY_ADD',blend,-.34,rough+.178,clamp=True)
        if patina:
            cleaned = g.smooth(blend,.29,.396,'Where oxide wears through')
            g.link(g.op('MULTIPLY_ADD',cleaned,metal-.29,.29),p.inputs['Metallic'])
            r = g.op('ADD',r,g.op('MULTIPLY_ADD',cleaned,-.2,.2))
        g.link(r,p.inputs['Roughness'])
        if relief:
            bump = g.add('Bump','Soft broken highlights')
            bump.inputs['Strength'].default_value = .29
            bump.inputs['Distance'].default_value = relief
            g.link(blend,bump.inputs['Height'])
            g.link(g.place(bump).outputs[0],p.inputs['Normal'])
    g.finish(g.place(p))
    return m


def palette():
    return {
        'brass':finish('Cast brass',(.79,.424,.146),.279,.91,low=(.21,.062,.025),
                       patina=(.034,.166,.14),pattern=10.,relief=.00039),
        'gold':finish('Burnished edges',(.91,.557,.206),.198,.944,low=(.42,.155,.037),
                      pattern=27.,relief=.00008),
        'blue':finish('Cobalt glaze',(.009,.051,.23),.281,.22,low=(.0028,.009,.047),
                      coat=.67,pattern=16.,relief=.00015),
        'copper':finish('Drawn copper',(.694,.215,.083),.249,.91,low=(.164,.036,.011),
                        patina=(.041,.17,.16),pattern=11.,relief=.00018),
        'iron':finish('Blackened iron',(.075,.066,.059),.37,.79,low=(.027,.023,.02),
                      pattern=6.,relief=.0002),
        'seal':finish('Graphite seal',(.015,.021,.029),.435,.12),
        'ivory':finish('Ivory limestone',(.68,.58,.452),.598,low=(.34,.235,.19),pattern=1.,relief=.018),
        'stone':finish('Basalt footing',(.102,.13,.159),.7,low=(.023,.024,.044),pattern=2.,relief=.036),
        'shale':finish('Slate ashlar',(.25,.234,.236),.68,low=(.082,.086,.128),pattern=2.,relief=.025),
        'turquoise':finish('Aged copper roof',(.044,.27,.325),.396,.42,low=(.025,.082,.14),
                          pattern=1.3,relief=.002),
        'flag':finish('Azure flag',(.015,.08,.394),.41,.03,low=(.004,.012,.07),
                      grain=(3,1,.28),pattern=1.3,relief=.013),
        'white':finish('Porcelain stripe',(.91,.807,.57),.23,.1,coat=.36),
        'inlay':finish('Gilt inlay',(.95,.536,.085),.298,.42),
        'glass':finish('Flint lantern',(.99,.994,1.),.053,transmit=1.,ior=1.58),
    }
