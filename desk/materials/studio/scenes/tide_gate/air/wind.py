"""Tide Gate T1, opt-in low wisps. Use **instead of** the public baseline.

A passive density field in metres. Only build() imports Blender or touches
the given scene. Lights, the jet at the valve and all spray stay with T0.
"""
from typing import NamedTuple


class Wisp(NamedTuple):
    name: str
    centre: tuple
    radii: tuple
    scale: float       # extinction scale, m^-1 before folds
    g: float
    phase: float       # position in the curl, radians
    grain: float = 1.
    albedo: tuple = (.92, .963, .995)


_COOL = (.65, .865, .997)
WIND = (
    # Spring condensation spills seaward from left to right. The launch
    # crosses a dry opening in front of this first sequence of curls.
    Wisp('Freshwater lee', (-3.65,19.65,1.22), (4.9,3.7,1.07), .31,.21,1.2,1.45,_COOL),
    Wisp('Spill drift', (-.12,21.5,.76), (3.85,2.4,.61), .235,.32,-1.7,1.54,_COOL),
    Wisp('Curl behind sail', (1.90,26.8,1.75), (4.38,3.25,1.60), .155,.45,.4,1.25,
         (.75,.90,.997)),
    Wisp('Pier wash', (6.91,34.4,1.13), (4.48,3.44,.98), .132,.54,2.1,1.14),
    # Leave space for dark water between and under the low lit streaks.
    # The first stripe is in dry air. Two thinner tongues cross the others.
    Wisp('Inshore tongue', (11.7,24.7,.76), (3.67,3.14,.61), .026,.47,-.7,1.18),
    Wisp('Outer tongue', (17.8,44.9,.84), (4.38,4.4,.69), .034,.54,2.7),
    Wisp('Windward hook', (23.55,49.4,1.00), (5.66,4.83,.85), .153,.56,1.9,.84),
    Wisp('Gate beam patch', (17.82,55.25,3.20), (1.75,3.50,3.05), .015,.38,0.,0.),
    # Frame the channel instead of joining the banks at the horizon.
    Wisp('Western shelf', (10.4,69.4,1.76), (11.5,9.2,1.61), .084,.43,.85,.67),
    Wisp('Eastern shelf', (34.6,74.1,2.22), (10.8,6.6,2.07), .117,.48,-2.36,.74),
    Wisp('Last shoal', (28.8,93,.98), (9.1,5.25,.83), .042,.37,2.1,.7),
)


def _material(bpy, name, bank):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()

    def node(kind, x, y, label):
        n = tree.nodes.new('ShaderNode'+kind)
        n.label, n.location = label, (x, y)
        return n

    def link(value, socket):
        if isinstance(value, bpy.types.NodeSocket):
            tree.links.new(value, socket)
        else:
            socket.default_value = value

    def op(name, x, y, label, *inputs, vector=False, saturate=False):
        n = node('VectorMath' if vector else 'Math', x, y, label)
        n.operation = name
        if saturate:
            n.use_clamp = True
        for i, v in enumerate(inputs):
            link(v, n.inputs[i])
        return n.outputs[1 if name == 'DOT_PRODUCT' else 0]

    p = node('NewGeometry', -1640, 0, 'Metres').outputs['Position']
    d = op('SUBTRACT',-1420,0,'From centre',p,bank.centre,vector=True)
    q = op('DIVIDE',-1210,0,'Normalized offset',d,bank.radii,vector=True)
    r2 = op('DOT_PRODUCT',-1000,320,'Radius squared',q,q,vector=True)
    edge = op('SUBTRACT',-800,320,'Outside is dry',1.,r2,saturate=True)
    envelope = op('MULTIPLY',-600,320,'Feather',edge,edge)
    if not bank.grain:
        # A low skirt and a shallow roll crossing the real blue gate spot.
        # This is static geometry in world space, even with the lamp off.
        span = op('DOT_PRODUCT',-795,-245,'Sloping roll',q,(.30,-1.,3.),vector=True)
        height = op('SUBTRACT',-585,-245,'Crest',span,.85)
        h2 = op('MULTIPLY',-375,-245,'Thickness',height,height)
        core = op('MULTIPLY_ADD',-150,-245,'Soft edge',h2,-1./1.45**2,1.,saturate=True)
        shape = op('MULTIPLY_ADD',110,-245,'Waterline skirt',core,.85,.15)
    else:
        # Convect detail along +X. Longer curls and small filament structure
        # displace the sheet inside a fixed, smoothly fading volume.
        wind = tuple(k*bank.grain for k in (.35,.305,1.58))
        uvw = op('MULTIPLY',-1250,-500,'Wind',p,wind,vector=True)
        noise = node('TexNoise',-1040,-500,'Filaments')
        noise.noise_dimensions = '3D'
        for k,v in (('Vector',uvw),('Scale',1.),('Detail',2.7),('Roughness',.605),('Distortion',.45)):
            link(v, noise.inputs[k])
        fac = noise.outputs['Fac']
        slope = op('DOT_PRODUCT',-990,-245,'Along crest',q,(4.82,-1.73,0.),vector=True)
        phase = op('ADD',-795,-245,'Curl phase',slope,bank.phase)
        wave = op('SINE',-605,-245,'Curl',phase)
        shear = op('DOT_PRODUCT',-990,42,'Lift in the lee',q,(-.29,.17,1.),vector=True)
        lift = op('MULTIPLY_ADD',-395,-220,'Fold',wave,-.362,shear)
        warp = op('MULTIPLY_ADD',-605,-495,'Ripples',fac,1.08,-.54)
        height = op('ADD',-175,-220,'Offset from sheet',lift,warp)
        h2 = op('MULTIPLY',25,-220,'Thickness',height,height)
        core = op('MULTIPLY_ADD',222,-220,'Fading edges',h2,-2.35,1.,saturate=True)
        fill = op('MULTIPLY_ADD',-335,-540,'Ragged hem',fac,5.65,-1.9775)
        positive = op('MAXIMUM',-105,-540,'Nonnegative',0.,fill)
        fibres = op('MULTIPLY',115,-540,'Thin wisps',positive,positive)
        shape = op('MULTIPLY',445,-245,'Rolled sheet',core,fibres)
    mask = op('MULTIPLY',645,40,'Bounded',envelope,shape)
    sigma = op('MULTIPLY',845,40,'Extinction per m',mask,bank.scale)
    # Complementary colours keep total extinction neutral. This passive
    # medium can shadow the water, receive the key and respond to T0 lamps.
    total = node('AddShader',1320,0,'Droplets')
    for i, kind in enumerate(('VolumeScatter','VolumeAbsorption')):
        n = node(kind,1050,100-290*i,('Scattered','Absorbed')[i])
        link(sigma, n.inputs['Density'])
        link((*bank.albedo,1.), n.inputs['Color'])
        if not i:
            n.phase = 'HENYEY_GREENSTEIN'
            link(bank.g, n.inputs['Anisotropy'])
        link(n.outputs[0],total.inputs[i])
    output = node('OutputMaterial',1520,0,'Marine air')
    link(total.outputs[0],output.inputs['Volume'])
    return mat


def build(scene, state="field"):
    """Install the wind study once on a clean T1 slot. No lighting changes."""
    if state == 'control':
        from . import module
        return dict(module.build(scene, 'field'), state='control', variant='original')
    if state != 'field':
        raise ValueError('Choose field for wind, control for the original T1 field')
    import bpy
    group = bpy.data.collections.new('T1 · Wind over the shoal')
    scene.collection.children.link(group)
    faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    for bank in WIND:
        name = 'T1 · '+bank.name
        mesh = bpy.data.meshes.new(name)
        rx,ry,rz = bank.radii
        verts = [(x,y,z) for z in (-rz,rz)
                 for x,y in ((-rx,-ry),(rx,-ry),(rx,ry),(-rx,ry))]
        mesh.from_pydata(verts,[],faces)
        mesh.update()
        obj = bpy.data.objects.new(name,mesh)
        obj.location = bank.centre
        obj.display_type = 'WIRE'
        mesh.materials.append(_material(bpy,name,bank))
        group.objects.link(obj)
    return dict(state=state, variant='wind', mood=scene.get('tideMood','dawn'), emitters=0,
                phase='Henyey-Greenstein', units='m', banks=[b._asdict() for b in WIND])
