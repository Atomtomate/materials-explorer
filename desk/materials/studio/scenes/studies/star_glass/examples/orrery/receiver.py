"""Separate the bevel normals from the spherical face. Lift two groups of points."""
from library.trial.window import Finish
from .materials import phosphor,marble
from .orbit import diffuse_core
from .vault import X,Y,Z,O,point,front

# Port number, height from the receiver, radius, mm. Port 2 remains
# at the original depth as a reference for parallax.
POINTS=(
    (0,15,.86),(1,29,1.19),(3,34,1.14),(4,24,.81),(5,17,.98),
    (6,11,.81),(7,18,1.18),(8,21,.78),(9,25,1.01),
    (10,28,.84),(11,22,.95),(12,14,.77)
)


def polish(obj):
    """Stop the bevel blending into the dished face at each opening."""
    mesh=obj.data
    boundaries=set()
    ns=[(0.,0.,0.)]*len(mesh.loops)
    for f in mesh.polygons[:obj['frontFaces']]:
        assert len(f.vertices)==3
        for edge in f.edge_keys:
            if edge in boundaries:
                boundaries.remove(edge)
            else:
                boundaries.add(edge)
        for k,j in zip(f.loop_indices,f.vertices):
            ns[k]=(O-mesh.vertices[j].co).normalized()[:]
    for edge in mesh.edges:
        if edge.key in boundaries:
            edge.use_edge_sharp=True
    mesh.normals_split_custom_set(ns)
    mesh.update()
    obj['polishedEdges']=len(boundaries)


def inlets(p):
    g=Finish('Glass · drawplate')
    g.finish((.034,.112,.284,1.),.242,.63,.227)
    g.put('Coat Roughness',.137)
    p.m['inlet']=g.material
    p.m['quartz']=marble('drawn glass',(.56,.77,.937),.312,.068)
    p.m['honeydrop']=marble('apricot glass',(1.,.693,.28),.475,.056)
    p.m['raindrop']=marble('azure glass',(.325,.78,1.),.43,.059)
    p.m['warm-tip']=phosphor('small gilt tip',(1,.836,.61),3.7,False)
    p.m['cold-tip']=phosphor('small blue tip',(.699,.89,1.),3.96,False)


def centre(hole,length):
    x,y,r,_=hole
    base=point(x,y,front(x,y)-.42)
    # The fibres follow the drill direction with a small radial bias.
    # Perspective and the different heights alter the apparent spacing.
    axis=(Z*.91+.09*(O-base).normalized()).normalized()
    return base,axis,base+axis*length


def tips(p,holes,stations=POINTS,positions=None):
    for j,(index,length,r) in enumerate(stations):
        base,axis,end=centre(holes[index],length)
        if positions and index in positions:
            end=point(*positions[index])
            axis=(end-base).normalized()
        warm=index<6 or index>=13
        pigment=(1.,.532,.135) if warm else (.189,.628,1.)
        key=str(j)
        p.pin('fibre'+key,base,end-axis*(.898*r),.093 if j%3 else .11,'quartz',.016,28)
        p.bead('tip'+key,end,r,'honeydrop' if warm else 'raindrop',48)
        slot='fog'+key
        p.m[slot]=diffuse_core('mantle of point '+key,pigment,.65*r,1.38/r)
        p.bead('cloud'+key,end,.65*r,slot,44)
        p.bead('node'+key,end,.288*r,'warm-tip' if warm else 'cold-tip',36)
