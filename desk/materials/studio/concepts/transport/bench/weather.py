"""Two small weather studies. The density fields are sculpted, not simulated."""
from math import cos, sin, tau, pi
import bpy
from .table import (camera, source, Case, box, disc, ring, star, cutout,
                    material, line, bead, geo, marker)

CASES = ('still','steam','single','bank')


def field(cloud):
    mat,g,out = material('Cumulus model' if cloud else 'Condensation')
    def connect(value, socket):
        if isinstance(value,(int,float,tuple)):
            socket.default_value = value
        else:
            g.links.new(value,socket)

    def m(function, *args, clamp=False):
        a = g.nodes.new('ShaderNodeMath')
        a.operation,a.use_clamp = function,clamp
        for i,v in enumerate(args):
            connect(v,a.inputs[i])
        return a.outputs[0]

    def product(*args):
        p = args[0]
        for a in args[1:]:
            p = m('MULTIPLY',p,a)
        return p

    def v3(a,b,c):
        node = g.nodes.new('ShaderNodeCombineXYZ')
        for i,k in enumerate((a,b,c)):
            connect(k,node.inputs[i])
        return node.outputs[0]

    def noise(coords, scale, warp):
        n = g.nodes.new('ShaderNodeTexNoise')
        connect(coords,n.inputs[0])
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = 5
        n.inputs['Roughness'].default_value = .6
        n.inputs['Distortion'].default_value = warp
        return n.outputs[0]

    coords = g.nodes.new('ShaderNodeTexCoord').outputs['Generated']
    split = g.nodes.new('ShaderNodeSeparateXYZ')
    connect(coords,split.inputs[0])
    x,y,z = split.outputs
    def square(t,d,scale):
        u = product(m('SUBTRACT',t,d),scale)
        return product(u,u)

    def clump(ax,ay,az,rx,ry,rz):
        v = m('ADD',square(x,ax,1/rx),square(y,ay,1/ry))
        return m('SUBTRACT',1,m('ADD',v,square(z,az,1/rz)))

    if cloud:
        clusters = [( .43,.58,.47,.246,.315,.295),
                    ( .55,.49,.59,.185,.254,.323),
                    ( .305,.40,.39,.148,.165,.186),
                    ( .53,.31,.375,.182,.153,.195),
                    ( .695,.43,.455,.175,.272,.256),
                    ( .81,.54,.35,.119,.205,.117),
                    ( .185,.56,.331,.13,.172,.12)]
        union = clump(*clusters[0])
        for cluster in clusters[1:]:
            union = m('MAXIMUM',union,clump(*cluster))
        coord = v3(product(x,1.93),product(y,1.2),z)
        edge = m('ADD',union,product(m('SUBTRACT',noise(coord,4.2,.25),.57),3.12))
        grain = m('SUBTRACT',noise(coord,14,.08),.53)
        shape = m('MULTIPLY',m('ADD',edge,product(grain,1.36)),2.55,clamp=True)
        bottom = m('MULTIPLY',m('SUBTRACT',z,.205),14,clamp=True)
        top = m('MULTIPLY',m('SUBTRACT',1,z),18,clamp=True)
        density = product(shape,bottom,top,57)
    else:
        # Keep a gap above the liquid. Pull two strands sideways with height.
        wind = product(m('SINE',product(z,10.6)),.132)
        x0 = m('ADD',m('ADD',.46,wind),product(z,.177))
        flow = noise(v3(product(x,1.25),product(y,.75),product(z,1.63)),3.3,1.35)
        x0 = m('ADD',x0,product(m('SUBTRACT',flow,.5),.63))
        spread = m('ADD',.108,product(z,.219))
        one = square(x,x0,m('DIVIDE',1,spread))
        two = square(y,m('ADD',.5,product(m('SINE',product(z,12)),.09)),4)
        shape = m('SUBTRACT',1,m('ADD',one,two),clamp=True)
        swirl = m('MULTIPLY',m('SUBTRACT',flow,.372),4.8,clamp=True)
        rise = m('MULTIPLY',m('SUBTRACT',z,.021),20,clamp=True)
        fade = m('SUBTRACT',1,z,clamp=True)
        density = product(shape,swirl,rise,fade,fade,15.8)

    b = g.nodes.new('ShaderNodeVolumeScatter')
    b.inputs['Color'].default_value = (1,1,1,1)
    b.inputs['Anisotropy'].default_value = .58 if cloud else .22
    connect(density,b.inputs['Density'])
    connect(b.outputs[0],out.inputs['Volume'])
    return mat


def lathe(mat, at, profile, n=96):
    # Profile advances up the outer wall then descends on the inside.
    v = [(r*cos(i*tau/n),r*sin(i*tau/n),z) for r,z in profile for i in range(n)]
    f = []
    for j in range(len(profile)):
        a,b = j*n,(j+1)%len(profile)*n
        for i in range(n):
            k = (i+1)%n
            f.append((a+i,a+k,b+k,b+i))
    return geo('Porcelain', mat, at, v, f, smooth=range(len(f)))


def porcelain(p):
    for r,h,z,m in ((90,5,3,p.oil),(88,4,6,p.brass),(84,2,9,p.ink),
                    (69,4,11,p.ceramic),(63,2,13,p.gold),(61,2,14,p.ink)):
        disc(m,(0,0,z),r,h,.51,(pi/2,0,0))
    lathe(p.ceramic,(0,0,15),[(21,0),(26,1),(24,6),(26,9),(31,12),(37,19),
          (41,30),(44,48),(45,57),(45.2,61),(44.8,62),(42.5,62),(42,55),(36,24),
          (31,16),(22,9),(18,6),(1,5),(1,0)])
    for z,r,h in ((17,26,2.4),(23,26,1),(63,44.38,1.02),(68,44.86,.6),(76,45.75,2.6)):
        ring(p.gold,(0,0,z),r,4,h,min(h*.31,.4),(pi/2,0,0))
    # A dark, opaque surface. No bulk water claim is made by this prop.
    disc(p.oil,(0,0,72),42,2,.38,(pi/2,0,0))
    for j in range(24):
        a = j*tau/24
        coords = [(cos(a)*r,sin(a)*r,z) for r,z in
                  [(29,25.9),(32,28),(37.4,34),(41,45),(43.62,60)]]
        line(p.brass,coords,.31)
    for h,m in ((-42,p.brass),(-44.1,p.ink)):
        disc(m,(0,h,46),12.2 if h==-42 else 10.36,3.8,.72,(-.2,0,0))
    cutout(p.gold,(0,-46.52,46),star(8.7,8,.35,1.03),.9,.25,rotation=(-.2,0,0))
    for r,m in ((4.1,p.brass),(2.6,p.ceramic)):
        line(m,[(x,0,z) for x,z in [(43,63),(48,65),(56,68),(63,68),(68,65),
             (70,60),(69,55),(65,50),(56,46),(47,42),(40,35),(36,29)]],r)
    for x,z in ((43,63),(37,32)):
        bead(p.gold,(x,0,z),5.2)

def frame(p, cloud):
    box(p.ink,(0,0,-13),(1030,660,26),2)
    for i in range(-9,10):
        box(p.brass,(i*54-27,0,.2),(1.2,648,.6))
    for k in (-1,1):
        a = k*(224 if cloud else 145)
        for z,r,h,m in ((6,24,12,p.brass),(13,19,3,p.gold),
                         (19,17,9,p.oil),(26,16,6,p.gold),(127,11,205,p.ceramic),
                         (224,14,9,p.gold),(231,16,7,p.brass)):
            disc(m,(a,101,z),r,h,.56,(pi/2,0,0))
        for i in range(24):
            box(p.gold,(a,89,34+7.61*i),(9 if i%4==0 else 4,1.3,1),.18)
    box(p.oil,(0,222,170),(1200,12,818))
    for j in range(27):
        x = (j-13)*32
        box(p.ink,(x,208,184),(30,14,777),2)
        box(p.brass,(x+14,201,187),(.56,1,461),.23)
    for r in ([263,268,277] if cloud else [165,169,179]):
        ring(p.brass,(0,154,33),r,1.2,2,.34)
    if not cloud:
        cutout(p.gold,(-61,164,101),star(3.1,4,.37,1.5),2)
        for k in (-1,1):
            box(p.brass,(k*107,86,125),(1.1,1,168))
            for z in range(53,208,18):
                bead(p.gold,(k*107,86,z),1.53)


def build(scene, case):
    assert case in CASES
    cloud = case in ('single','bank')
    p = Case()
    frame(p,cloud)
    camera((39 if not cloud else 6,-689,204 if not cloud else 139),
           (0,0,101 if not cloud else 125),lens=57 if not cloud else 45)
    source((-242,-129,249),(15,12,94),120,213,.38 if cloud else .94,(.31,.59,1))
    source((251,-264,104),(69,0,54),68,242,.41 if cloud else .85,(1,.69,.43))
    if cloud:
        box(field(True),(0,0,128),(468,230,251))
        scene.cycles.volume_bounces = 1 if case=='single' else 8
        scene.view_settings.exposure = -.52
        source((-238,62,317),(60,-24,119),124,55,5.8,(1,.705,.379))
        source((212,60,182),(-60,-10,129),71,99,.63,(.27,.64,1))
    else:
        porcelain(p)
        if case=='steam':
            box(field(False),(1,0,154),(108,73,140))
        source((69,129,166),(6,2,146),59,167,2.1,(1,.68,.33))
        source((-83,-210,211),(16,0,65),125,222,.67,(1,.83,.69))
    bpy.context.view_layer.update()
    refs = {'core':(.0,-34,120),'base':(-17,-31,88),'edge':(26,-29,194)} if cloud else {
        'veil':(10,0,105),'mouth':(0,-45,72),'background':(-51,0,135)}
    return {'rig':'Cloud' if cloud else 'Plume',
            'field':'cumulus' if cloud else 'droplets' if case=='steam' else 'none',
            'marks':{k:marker(scene,v) for k,v in refs.items()}}
