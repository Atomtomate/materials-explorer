"""One downward-facing opal in the moving reader's brass shoe.

A fixed fraction of the existing bare radiance-area budget is allocated
to this second face. The guard, opal losses and the deck itself determine
the delivered light. Nothing in this fitting draws power during day.
"""
from math import cos,sin,tau
from mathutils import Vector
from .joinery import Hull,X,Y,Z,collection
from .inventory.reader import P
from .paint import finish

PITCH=.0064
WIDTH=.0052
HALF=.0228
SHIFT=Vector((0.,-.026,-.208))
STATES={'shaded':0.,'footlight':.24,'lowbeam':.115}


def build(s,palette,info,option):
    fraction=STATES[option]
    on=s['tideMood'] in ('dawn','night') and s['tidePilot']
    target=s.objects['T0 · Oil reader']
    core=s.objects['T0 · Fired mantle']
    old=info['bareAreaStrength']
    original=info['controlStrength']
    assert bool(old)==bool(on)==bool(info['lit'])
    glass=finish('Reading lamp lower opal',(.761,.628,.426),.361,coat=.28,colour=info['colour'])
    m={**palette,'lens':glass}
    # A recessed, three-slot louvre sits forward of the lower hinge.
    # From behind, every 5.2 mm slot has 10 mm of overlap with its stop.
    point=P+SHIFT
    h=Hull(collection(s,'Reading lamp underside'),m,'Lamp shoe',circuit='Pilot')
    h.box('brass',point-.0015*Z,(.0495,.021,.003))
    # The two locating pins register inside the solid bottom plate.
    for sign in (-1,1):
        p=point+X*(sign*.018)+Y*.004
        h.pin('iron',p-.002*Z,p+.0034*Z,.0015,8)
    h.box('seal',point-.0034*Z,(.0488,.0206,.00085))
    origin=point-.0041*Z
    # Project down. The keel at the back protects the hoist. A shorter
    # rim on the outside opens towards the coils at the observer's feet.
    for j in range(3):
        q=origin+Y*((j-1)*PITCH)
        vs=[q+X*(x*HALF)+Y*(y*WIDTH/2) for x,y in ((-1,-1),(-1,1),(1,1),(1,-1))]
        h.mesh('lens',vs,[(0,1,2,3)])
    for i in range(4):
        depth=.010 if i else .0012
        lip=origin+Y*((i-1.5)*PITCH)
        h.box('iron',lip-(depth-.0012)*.5*Z,(.04795,.00086,depth+.0012))
        h.pin('gold',lip-X*.024-Z*depth,lip+X*.024-Z*depth,.00046,7)
    for sign in (-1,1):
        p=origin+X*(sign*.02399)
        h.box('brass',p-Z*.0045,(.00138,.0208,.0114))
    owner=h.finish()
    owner.matrix_world=target.matrix_world.copy()
    owner.lightgroup=target.lightgroup
    panes=[p for p in owner.data.polygons if owner.data.materials[p.material_index]==glass]
    assert len(panes)==3 and all(p.normal.z<-.999 for p in panes)
    area=sum(p.area for p in panes)
    assert abs(area-6*HALF*WIDTH)<1.e-7
    tree=glass.node_tree
    lens=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    face=tree.nodes.new('ShaderNodeNewGeometry')
    gate=tree.nodes.new('ShaderNodeMath')
    gate.operation='SUBTRACT'
    gate.inputs[0].default_value=1.
    tree.links.new(face.outputs['Backfacing'],gate.inputs[1])
    power=tree.nodes.new('ShaderNodeMath')
    power.operation='MULTIPLY'
    power.inputs[0].default_value=old*fraction/area
    tree.links.new(gate.outputs[0],power.inputs[1])
    tree.links.new(power.outputs[0],lens.inputs['Emission Strength'])
    face.location,gate.location,power.location=(-945,-85),(-704,-85),(-446,-85)
    if hasattr(glass.cycles,'emission_sampling'):
        glass.cycles.emission_sampling='FRONT' if on and fraction else 'NONE'
    wick=core.data.materials['T0 · Warm ceramic mantle']
    n=next(n for n in wick.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    n.inputs['Emission Strength'].default_value=old*(1.-fraction)/info['mantleArea']
    info['strength']=n.inputs['Emission Strength'].default_value
    info['controlStrength']=original*(1.-fraction)
    info['bareAreaStrength']=info['strength']*info['mantleArea']
    total=info['bareAreaStrength']+power.inputs[0].default_value*area
    assert abs(total-old)<1.e-6
    return dict(name=owner.name,choice=option,lit=bool(on and fraction),fraction=fraction,circuit='Pilot',
                centre=list(owner.matrix_world@origin),area=area,power=power.inputs[0].default_value,
                unsplitReferenceStrength=original,before=old,after=total)
