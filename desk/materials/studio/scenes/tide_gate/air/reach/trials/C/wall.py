"""T1 opt-in wall curls. Keep the passive Wind B medium as control.

In a clean T1 slot use wall.build(scene) instead of wind.build(scene).
The two coordinate changes have unit Jacobian. Every source sample keeps
its density, tint and phase. All other banks and all lighting stay fixed.
"""
from typing import NamedTuple


class Roll(NamedTuple):
    xy: tuple          # new centre in the horizontal plane
    scale: tuple       # horizontal stretch, with reciprocal stretch in Z
    rise: float        # maximum lift in metres
    crest: float       # first crest at the horizontal centre's Y
    frequency: float   # curl rate in radians / metre
    shear: float       # crest drift along X per metre in Y
    start: tuple = ()  # optionally ease the lift on over this X interval


ROLLS = {
    # Carry the flat near streak back to the foot of the actual gate pier.
    'Pier wash': Roll((11.27,57.65),(.575,1.08),.75,12.29,3.08,.18),
    # Leave the measured marker lane to the left of X=21.92 m untouched.
    'Windward hook': Roll((23.55,49.4),(1.,1.),.925,22.95,1.862,.427,(21.92,22.95)),
}


def _base():
    if __package__:
        from . import wind
        return wind
    # The frozen crop runner loads an explicit file without its package.
    # Load only its adjacent, recorded Wind B companion in that case.
    from importlib.util import module_from_spec, spec_from_file_location
    from hashlib import sha256
    from pathlib import Path
    companion = Path(__file__).with_name('wind.py')
    if sha256(companion.read_bytes()).hexdigest()!='41e009f8e7af35531e0f600ac5390b81dca1e0082985651153813b58a4563619':
        raise ValueError('The measured Wind B companion changed')
    spec = spec_from_file_location('t1_wind',companion)
    wind = module_from_spec(spec)
    spec.loader.exec_module(wind)
    return wind


def geometry(bank, roll):
    sx,sy = roll.scale
    stretch = (sx,sy,1/(sx*sy))
    radii = tuple(x*s for x,s in zip(bank['radii'],stretch))
    floor = bank['centre'][2]-bank['radii'][2]
    base = (*roll.xy,floor+radii[2])
    centre = (*roll.xy,base[2]+.5*roll.rise)
    bounds = (*radii[:2],radii[2]+.5*roll.rise)
    return stretch,base,centre,bounds


def _roll(obj,bank,roll):
    """Sample the original density through the inverse volume-preserving map."""
    stretch,base,centre,bounds = geometry(bank,roll)
    tree = obj.active_material.node_tree
    position = next(n for n in tree.nodes if n.type=='NEW_GEOMETRY')
    p = position.outputs['Position']
    targets = [link.to_socket for link in p.links]
    for link in list(p.links):
        tree.links.remove(link)
    position.location = (-4280,0)

    def op(name,x,y,label,*args,vec=False,clip=False):
        n = tree.nodes.new('ShaderNodeVectorMath' if vec else 'ShaderNodeMath')
        n.operation,n.label,n.location = name,label,(x,y)
        if clip:
            n.use_clamp = True
        for i,v in enumerate(args):
            if isinstance(v,(float,int,tuple)):
                n.inputs[i].default_value = v
            else:
                tree.links.new(v,n.inputs[i])
        return n.outputs[1 if name=='DOT_PRODUCT' else 0]

    d = op('SUBTRACT',-4070,0,'From the foot of the curl',p,base,vec=True)
    along = op('DOT_PRODUCT',-3850,-260,'Along the wall',d,(1.,-roll.shear,0.),vec=True)
    angle = op('MULTIPLY_ADD',-3640,-260,'Crest interval',along,roll.frequency,
               roll.frequency*(base[0]-roll.crest))
    wave = op('COSINE',-3420,-260,'Roll',angle)
    lift = op('MULTIPLY_ADD',-3200,-260,'Lift in metres',wave,.5*roll.rise,.5*roll.rise)
    if roll.start:
        a,b = roll.start
        x = op('DOT_PRODUCT',-4070,-625,'Across the shoal',p,(1.,0.,0.),vec=True)
        u = op('MULTIPLY_ADD',-3850,-625,'Clear stripe lane',x,1/(b-a),-a/(b-a),clip=True)
        u2 = op('MULTIPLY',-3640,-520,'Skirt',u,u)
        fade = op('MULTIPLY_ADD',-3640,-730,'Feather',u,-2.,3.)
        ease = op('MULTIPLY',-3420,-600,'Soft start',u2,fade)
        lift = op('MULTIPLY',-2970,-325,'Leave the channel clear',ease,lift)
    delta = op('MULTIPLY',-2750,-260,'Vertical shear',lift,(0.,0.,1.),vec=True)
    a = op('SUBTRACT',-2530,0,'Undo lift',d,delta,vec=True)
    q = op('DIVIDE',-2310,0,'Undo stretch',a,stretch,vec=True)
    mapped = op('ADD',-2070,0,'Original field coordinates',q,bank['centre'],vec=True)
    for socket in targets:
        tree.links.new(mapped,socket)
    # Enclose the displaced density with a dry margin at the corners.
    for vertex in obj.data.vertices:
        vertex.co = tuple(r if c>0 else -r for r,c in zip(bounds,vertex.co))
    obj.data.update()
    obj.location = centre
    return dict(bank,centre=centre,radii=bounds,sourceCentre=bank['centre'],
                sourceRadii=bank['radii'],roll=roll._asdict())


def build(scene,state="field"):
    """Build once. 'control' is unmodified Wind B. Neither state emits."""
    if state not in ('field','control'):
        raise ValueError('Choose field for wall curls or control for Wind B')
    wind = _base()
    before = set(scene.objects)
    info = wind.build(scene,'field')
    if state=='control':
        return dict(info,state='control')
    added = {o.name:o for o in scene.objects if o not in before}
    for i,bank in enumerate(info['banks']):
        name = bank['name']
        if name in ROLLS:
            info['banks'][i] = _roll(added['T1 · '+name],bank,ROLLS[name])
    return dict(info,state='field',variant='wall')
