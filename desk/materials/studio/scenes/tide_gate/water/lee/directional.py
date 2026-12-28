"""Directional lee of the dry, straight face of the model-13 causeway.

Use build(scene) after the host has built its quiet wave field. Only the
previously constant heights of incoming short components receive links.
The same envelope affects reflection, refraction and illumination.
"""
from math import hypot, tau
if __package__:
    from . import bound
else:
    import bound

PREFIX = 'T3 · Dry face · '
WEST = 4.33
EAST = 7.27
FRONT = 10.43
SKEW = 1.02
WIDTH = (EAST-WEST)*hypot(1.,SKEW)
NEAR = .23
FAR = (WIDTH, 1.5*WIDTH)
RESIDUAL = .15
FACE = 'T0 · Causeway · Lapis return'


def setting(kx,ky):
    k = hypot(kx,ky)
    rate = (ky+SKEW*kx)/k
    # The frozen surface is sin(k dot p + omega t). Positive k points
    # back toward the source. Behind the wall Q is less than FRONT.
    if rate<=0.:
        return None
    return rate, kx/k, tau/k


def bank(bump):
    """Walk the existing multiply-add chain and recover its source directions."""
    result = []
    port = bump.inputs['Height']
    while port.is_linked:
        acc = port.links[0].from_node
        assert acc.type=='MATH' and acc.operation=='MULTIPLY_ADD'
        sine = acc.inputs[0].links[0].from_node
        assert sine.operation=='SINE'
        arg = sine.inputs[0].links[0].from_node
        assert arg.operation=='ADD'
        wave = arg.inputs[0].links[0].from_node
        assert wave.operation=='DOT_PRODUCT'
        assert wave.inputs[0].links[0].from_socket.name=='Position'
        kx,ky,kz = wave.inputs[1].default_value
        height = acc.inputs[1]
        assert kz==0 and 0.<height.default_value<.1
        result.append((height,kx,ky))
        port = acc.inputs[2]
    assert len(result)==21 and port.default_value==0.
    return result[::-1]


def check_arc(scene):
    wall = scene.objects.get(FACE)
    if not wall or not wall.matrix_world.is_identity:
        raise ValueError('The dry arc causeway is required')
    low,high = min(p[2] for p in wall.bound_box),max(p[2] for p in wall.bound_box)
    if abs(low+11.90)>.001 or not .277<high<.288:
        raise ValueError('The support is for the original arc profile')


def build(scene):
    """Finite wall. A smooth envelope approximates spreading at each tip."""
    check_arc(scene)
    graph,bump,pos = bound.inspect(scene)
    height_list = bank(bump)
    if bump.inputs['Strength'].is_linked or any(h.is_linked for h,_,_ in height_list):
        raise ValueError('Short wave inputs already modified')
    g = bound.Ramps(graph,PREFIX)
    try:
        x,y = g.xy(pos)
        dx = g.op('SUBTRACT',x,WEST)
        q = g.op('MULTIPLY_ADD',g.op('SUBTRACT',x,.9),SKEW,y,label='Q along the landing')
        into = g.op('SUBTRACT',FRONT,q,label='From the dry face')
        visited = []
        for i,(height,kx,ky) in enumerate(height_list):
            item = setting(kx,ky)
            if item is None:
                continue
            rate,sine,length = item
            dist = g.op('MULTIPLY',into,1./rate,label='Distance along wave')
            near = g.smooth(dist,0.,NEAR)
            far = g.smooth(dist,FAR[1],FAR[0])
            reach = g.op('MULTIPLY',near,far)
            # Signed transverse distance inside the two projected tip rays.
            a = g.op('MULTIPLY_ADD',dx,rate,g.op('MULTIPLY',into,sine))
            b = g.op('SUBTRACT',(EAST-WEST)*rate,a)
            # The diffraction transition broadens on a square-root scale.
            size = g.op('MAXIMUM',length,dist)
            w = g.op('SQRT',g.op('MULTIPLY',size,.5*length),label='Tip width')
            back = g.op('MULTIPLY',w,-1.)
            inside = g.op('MULTIPLY',g.smooth(a,back,w),g.smooth(b,back,w))
            cover = g.op('MULTIPLY',reach,inside)
            original = height.default_value
            value = g.op('MULTIPLY_ADD',cover,(RESIDUAL-1.)*original,original,
                         label='Amplitude '+str(i+1))
            g.link(value,height)
            visited.append(i)
        assert len(visited)==14
        return dict(state='directional',nodes=len(g.nodes),objects=0,lights=0,
                    changed=visited,face=[WEST,EAST,FRONT],width=WIDTH,near=NEAR,
                    far=FAR,residual=RESIDUAL)
    except Exception:
        g.undo()
        raise


def restore(scene):
    graph,bump,_ = bound.inspect(scene)
    nodes = [n for n in graph.nodes if n.label.startswith(PREFIX)]
    if not nodes:
        return
    changes = [h for h,_,_ in bank(bump) if h.is_linked]
    assert all(h.links[0].from_node in nodes for h in changes)
    for node in nodes[::-1]:
        graph.nodes.remove(node)
    assert not any(h.is_linked for h in changes)
