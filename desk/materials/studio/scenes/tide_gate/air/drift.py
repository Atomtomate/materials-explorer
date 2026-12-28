"""T1 optional right-bank study. The control installs the exact wall D field.

One vertical redistribution inside the existing Windward hook mesh. No
new boundary, emitter or layer. Integrals in each (X,Y) column are fixed.
"""
from pathlib import Path

BANK = 'Windward hook'
BASE = (23.55,49.4,0.)
FLOOR, DEPTH = .15,1.70
SHEAR, CROSS = .427,.45
GUARDS = ((0.,.55),(-.70,-.25))
PROFILE = (.33,1.23,.34,-.43)
TURBULENCE = ((.24,.79,2.2,.56,.42),(.46,2.46,1.65,.61,.23))
DRIVE = (4.5,2.4,.047,-3.061)
# Let the windward side of each roll stay low. A single column mapping,
# including its inverse and density correction, still carries the field.
SHOAL = (.275,-1.80,-.15,.18)


def _wall():
    if __package__:
        from . import wall
        return wall
    from hashlib import sha256
    from importlib.util import module_from_spec,spec_from_file_location
    source = Path(__file__).with_name('wall.py')
    if sha256(source.read_bytes()).hexdigest()!='da70ef74c050082bce8719f3481bce5075352753131fdde2d9ff90dd8363fb71':
        raise ValueError('This test requires the measured wall D')
    spec = spec_from_file_location('t1_wall_d',source)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _redistribute(material):
    graph = material.node_tree
    position = next(n for n in graph.nodes if n.type=='NEW_GEOMETRY').outputs['Position']
    lift = next(n for n in graph.nodes if n.label=='Original field coordinates').outputs[0]
    sigma = next(n for n in graph.nodes if n.label=='Extinction per m').outputs[0]
    coordinates = [link.to_socket for link in lift.links]
    closures = [link.to_socket for link in sigma.links]
    assert len(closures)==len(coordinates)==2

    def op(name,x,y,label,*args,vec=False,clip=False):
        n = graph.nodes.new('ShaderNodeVectorMath' if vec else 'ShaderNodeMath')
        n.operation,n.label,n.location = name,label,(x,y)
        if clip:
            n.use_clamp=True
        for i,v in enumerate(args):
            if isinstance(v,(float,int,tuple)):
                n.inputs[i].default_value=v
            else:
                graph.links.new(v,n.inputs[i])
        return n.outputs[1 if name=='DOT_PRODUCT' else 0]

    d=op('SUBTRACT',-4240,2100,'From the right pier',position,BASE,vec=True)
    along=op('DOT_PRODUCT',-4000,2630,'Beyond the inner curl',d,(1.,-SHEAR,0.),vec=True)
    cross=op('DOT_PRODUCT',-4000,3170,'Clear the spot throw',d,(1.,CROSS,0.),vec=True)

    def smooth(u,bounds,y):
        a,b=bounds
        x=op('MULTIPLY_ADD',-3780,y,'Guard',u,1/(b-a),-a/(b-a),clip=True)
        s=op('MULTIPLY',-3570,y,'Flat edge',x,x)
        t=op('MULTIPLY_ADD',-3570,y-240,'Flat edge',x,-2.,3.)
        return op('MULTIPLY',-3360,y,'Feather',s,t)

    weight=op('MULTIPLY',-3150,2960,'Outer water only',
              smooth(along,GUARDS[0],2630),smooth(cross,GUARDS[1],3170))
    shear=op('DOT_PRODUCT',-4000,2100,'Across the current',d,(0.,SHEAR,0.),vec=True)
    travel=op('MULTIPLY',-3780,2100,'Crest drift',shear,(1.,0.,0.),vec=True)
    flow=op('SUBTRACT',-3570,2100,'Wind',d,travel,vec=True)
    factors=[]
    for i,(lateral,scale,detail,rough,warp) in enumerate(TURBULENCE):
        y=2070-540*i
        uv=op('MULTIPLY',-3350,y,'Column coordinates',flow,(1.,lateral,0.),vec=True)
        n=graph.nodes.new('ShaderNodeTexNoise')
        n.label,n.location=('Slow lift','Breaking tips')[i],(-3140,y)
        n.noise_dimensions='3D'
        graph.links.new(uv,n.inputs['Vector'])
        for key,val in (('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',warp)):
            n.inputs[key].default_value=val
        factors.append(n.outputs['Fac'])
    # Noise is sampled exclusively in X and Y. Both scale coefficients are
    # constant down a water column, including the tilted guard surfaces.
    p,q,r,bias=DRIVE
    seed=op('MULTIPLY_ADD',-2915,2450,'Toward the cliff',along,r,bias)
    large=op('MULTIPLY_ADD',-2695,2220,'Broad rises',factors[0],p,seed)
    gust=op('MULTIPLY_ADD',-2480,1940,'Torn crests',factors[1],q,large,clip=True)
    slope,lo,hi,soft=SHOAL
    front=op('DOT_PRODUCT',-4000,3760,'Near side of roll',d,(slope,1.-slope*SHEAR,0.),vec=True)
    shelf=smooth(front,(lo,hi),3760)
    rise=op('MULTIPLY_ADD',-2480,1550,'Ease the troughs',gust,1.-soft,soft)
    gust=op('MULTIPLY',-2260,2850,'Low windward edge',rise,shelf)
    a0,a1,b0,b1=PROFILE
    da=op('MULTIPLY_ADD',-2260,2470,'Waterline compression',gust,a1,a0-1)
    db=op('MULTIPLY_ADD',-2260,2180,'Lift',gust,b1,b0)
    a=op('MULTIPLY_ADD',-2040,2470,'Linear scale',weight,da,1.)
    b=op('MULTIPLY',-2040,2180,'Quadratic scale',weight,db)
    size=op('ADD',-1820,1990,'Top of drift',a,b)
    span=op('MULTIPLY',-1600,1990,'Span in metres',size,DEPTH)
    # D samples its original bank at z-h. Fade h out as the new field
    # takes over. For each column invert v = a*u + b*u*u / DEPTH.
    original=op('DOT_PRODUCT',-1810,850,'Previous height',lift,(0.,0.,1.),vec=True)
    z=op('DOT_PRODUCT',-2030,1240,'World height',position,(0.,0.,1.),vec=True)
    h=op('SUBTRACT',-1590,1240,'Previous lift',z,original)
    rel=op('SUBTRACT',-1590,900,'Above base',original,FLOOR)
    target=op('MULTIPLY_ADD',-1370,1210,'Return to water',h,weight,rel)
    pos=op('MAXIMUM',-1150,1230,'Dry below',target,0.)
    v=op('MINIMUM',-940,1430,'Dry above',pos,span)
    aa=op('MULTIPLY',-1360,2510,'Scale squared',a,a)
    slope=op('MULTIPLY',-1140,2200,'Curvature',b,4./DEPTH)
    disc=op('MULTIPLY_ADD',-720,2060,'Discriminant',v,slope,aa)
    jac=op('SQRT',-490,2060,'Vertical Jacobian',disc)
    denom=op('ADD',-270,1770,'Stable inverse',a,jac)
    double=op('MULTIPLY',-700,1410,'Distance',v,2.)
    u=op('DIVIDE',-45,1460,'Source height',double,denom)
    shift=op('SUBTRACT',175,1240,'Vertical displacement',u,rel)
    vector=op('MULTIPLY',395,1240,'Follow droplets',shift,(0.,0.,1.),vec=True)
    source=op('ADD',615,1240,'Original droplet field',lift,vector,vec=True)
    corrected=op('DIVIDE',1060,670,'Conserve column extinction',sigma,jac)
    for targets,value in ((coordinates,source),(closures,corrected)):
        for socket in targets:
            graph.links.new(value,socket)


def build(scene,state='field'):
    """Field changes just the outer flank. Control is the unmodified wall D."""
    if state not in ('field','control'):
        raise ValueError('Choose field for drift or control for wall D')
    wall=_wall()
    info=wall.build(scene,'field')
    if state=='control':
        return dict(info,state='control')
    bank=next(b for b in info['banks'] if b['name']==BANK)
    assert bank['sourceCentre']==(*BASE[:2],1.) and bank['sourceRadii'][2]==DEPTH/2
    assert bank['roll']['frequency']==.98 and bank['roll']['shear']==SHEAR
    _redistribute(scene.objects['T1 · '+BANK].active_material)
    bank['redistribution']=dict(floor=FLOOR,depth=DEPTH,shear=SHEAR,cross=CROSS,
                                guards=GUARDS,profile=PROFILE,noise=TURBULENCE,drive=DRIVE,
                                shoal=SHOAL)
    return dict(info,variant='drift')
