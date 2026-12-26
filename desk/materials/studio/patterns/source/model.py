"""Rebuild one Nocturne dial or a batch, using the explicit version 1 bindings."""
from math import sin, cos, radians, pi, tau, atan2
import bpy, sys, json, os
from mathutils import Vector
from pathlib import Path
from itertools import product

contract=json.loads((Path(__file__).resolve().parents[1]/'catalog.json').read_text(encoding='utf-8'))
if contract['model']!='nocturne.volume@1': raise ValueError('This builder supports nocturne.volume@1 only')
config=contract['build']
axes=contract['axes']
home = Path(sys.argv[1])
style, alloy_arg, lighting_arg, stages = sys.argv[2:6]
width, samples = contract['plate']['width'],config['samples'][style]
alloys = {o['value']:o['colors'] for o in axes['trim.alloy']['options']}
lights = config['rigs']
levels = [str(x['value']) for x in axes['dial.detail']['options']]
if len(sys.argv)!=6 or alloy_arg not in [*alloys,'*'] or lighting_arg not in [*lights,'*'] or not stages or any(c not in levels for c in stages): raise ValueError('Use OUTPUT STYLE ALLOY LIGHT LEVELS')
home.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=samples
scene.cycles.seed=config['seed']
scene.cycles.use_animated_seed=False
scene.cycles.use_denoising=(style=='physical')
scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=4
scene.cycles.sample_clamp_indirect=7
scene.cycles.adaptive_threshold=.027
scene.render.threads_mode='FIXED'
scene.render.threads=8
scene.render.resolution_x=width
scene.render.resolution_y=width//2
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='AgX' if style=='physical' else 'Standard'
if style=='physical':
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.25
scene.world=bpy.data.worlds.new("Atelier")
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.24,.26,.31,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.36

def aim(o,pt):
    o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def link(name,data,loc=(0,0,0)):
    o=bpy.data.objects.new(name,data)
    scene.collection.objects.link(o)
    o.location=loc
    return o
cam=link('Study',bpy.data.cameras.new('Fixed lens'),config['camera']['position'])
cam.data.lens=config['camera']['lensMm']
aim(cam,config['camera']['target'])
scene.camera=cam
def light(name,xyz,x,y,power,tint,target=(0,0,.25)):
    la=bpy.data.lights.new(name,'AREA')
    la.energy=power
    la.color=tint
    la.shape='RECTANGLE'
    la.size=x
    la.size_y=y
    aim(link(name,la,xyz),target)
def setup_lights():
    for src in lights[lighting]['sources']:
        light(src['name'],src['position'],src['width'],src['height'],src['powerW'],src['rgb'],src['target'])

def hexcol(value):
    tint = lights[lighting]['tint'] if style=='print' else (1,1,1)
    return tuple(f*(int(value[k:k+2],16)/255)**2.2 for k,f in zip((0,2,4),tint))+(1,)
def material(name,col,metal,rough,texture=0,ink='332e2c',shade=None):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    tree=m.node_tree
    new=tree.nodes.new
    connect=tree.links.new
    bs=tree.nodes.get('Principled BSDF')
    if style=='print':
        em=new('ShaderNodeEmission')
        connect(em.outputs[0],tree.nodes.get('Material Output').inputs[0])
        dot=new('ShaderNodeVectorMath')
        dot.operation='DOT_PRODUCT'
        dot.inputs[1].default_value=lights[lighting]['direction']
        connect(new('ShaderNodeNewGeometry').outputs['Normal'],dot.inputs[0])
        ramp=new('ShaderNodeValToRGB')
        ramp.color_ramp.interpolation='CONSTANT'
        rc=ramp.color_ramp.elements
        rc[0].color=hexcol('161c20')
        rc[1].position=.52
        rc[1].color=hexcol(ink)
        rc.new(.24).color=hexcol(shade or '373c40')
        rc.new(.82).color=tuple(min(1,c*1.50+.035) for c in hexcol(ink))
        connect(dot.outputs['Value'],ramp.inputs['Fac'])
        connect(ramp.outputs[0],em.inputs[0])
        return m
    bs.inputs['Base Color'].default_value=hexcol(col)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    if not texture: return m
    coords=new('ShaderNodeTexCoord').outputs['Object']
    def noise(scale,det=3,vector=coords):
        tex=new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value=scale
        tex.inputs['Detail'].default_value=det
        tex.inputs['Roughness'].default_value=.64
        connect(vector,tex.inputs['Vector'])
        return tex.outputs[0]
    def ramp(src,low,high,l=.25,h=.75):
        r=new('ShaderNodeValToRGB')
        for el,val,at in zip(r.color_ramp.elements,(low,high),(l,h)):
            el.color=val
            el.position=at
        connect(src,r.inputs[0])
        return r.outputs[0]
    def mult(base,k):
        return tuple(min(1,c*k) for c in hexcol(base)[:3])+(1,)
    def emboss(height,level,dist):
        b=new('ShaderNodeBump')
        b.inputs['Strength'].default_value=level
        b.inputs['Distance'].default_value=dist
        connect(height,b.inputs['Height'])
        return b
    broad=noise(2.4,5)
    fine=noise(98,2)
    if texture==2:
        # Leather has both a fine grain and larger soft-edged pores.
        vor=new('ShaderNodeTexVoronoi')
        vor.feature='DISTANCE_TO_EDGE'
        vor.inputs['Scale'].default_value=33
        add=new('ShaderNodeVectorMath')
        add.operation='SCALE'
        add.inputs['Scale'].default_value=.028
        connect(noise(19),add.inputs[0])
        up=new('ShaderNodeVectorMath')
        up.operation='ADD'
        connect(add.outputs[0],up.inputs[0])
        connect(coords,up.inputs[1])
        connect(up.outputs[0],vor.inputs['Vector'])
        a=emboss(ramp(vor.outputs[0],(0,0,0,1),(1,1,1,1),.01,.27),.31,.006)
        b=emboss(fine,.5,.006)
        connect(a.outputs[0],b.inputs['Normal'])
        connect(ramp(broad,mult(col,.28),mult(col,1.8)),bs.inputs[0])
        connect(ramp(noise(13),(.39,)*4,(.66,)*4),bs.inputs['Roughness'])
        bs.inputs['Specular IOR Level'].default_value=.27
    elif texture==3:
        connect(ramp(broad,mult(col,.56),mult(col,1.4)),bs.inputs[0])
        b=emboss(fine,.08,.0013)
    else:
        connect(ramp(noise(5.5,6),mult(col,.5),mult(col,1.08),.19,.67),bs.inputs[0])
        connect(ramp(noise(17),((rough-.09),)*4,((rough+.14),)*4,.3,.7),bs.inputs['Roughness'])
        a=emboss(noise(36),.09,.0025)
        b=emboss(fine,.19,.0018)
        connect(a.outputs[0],b.inputs['Normal'])
    connect(b.outputs[0],bs.inputs['Normal'])
    return m

def setup_stock(alloy):
    global brass,edge,old,steel,nickel,dark,face,ink,leather,cord,gem
    c=alloys[alloy]
    def finish(name,k,i,shade):
        props=config['trim'][k]
        return material(name,c[i],props['metallic'],props['roughness'],1,c[i+3],shade)
    brass=finish('Satin '+alloy,'satin',0,c[5])
    edge=finish('Polished edge','edge',1,c[3])
    old=finish('Patinated trim','darkened',2,'382926')
    steel=material('Blued steel','596269',.9,.27,1,'52666b','2c393f')
    nickel=material('Nickel','dbd9cd',.97,.23,1,'c3c4b8','76868b')
    dark=material('Gap','110f0b',.18,.54,0,'121d21')
    face=material('Blue enamel','142e36',.36,.32,3,'193742','112630')
    ink=material('Ivory inlay','ffeac0',.32,.27,0,'ffebc1')
    leather=material('Russet hide','3b261e',.02,.52,2,'372e2c')
    cord=material('Waxed thread','bd8a58',.01,.65,0,'ab8058')
    gem=material('Garnet','92152b',.37,.17,0,'90302d')
font=bpy.data.fonts.load(os.environ.get('NOCTURNE_GEORGIA','C:/Windows/Fonts/georgia.ttf'))

def mesh(name,verts,faces,mat,bevel=0,loc=(0,0,0),smooth=False):
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    me.update()
    o=link(name,me,loc)
    me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    if bevel:
        b=o.modifiers.new('Cut edges','BEVEL')
        b.width=bevel
        b.segments=3
        b.harden_normals=True
        b.limit_method='ANGLE'
        wn=o.modifiers.new('Workshop finish','WEIGHTED_NORMAL')
        wn.keep_sharp=True
    return o
def disk(x,y,r,z,t,m,b=.005,inner=0,n=None):
    n=n or (192 if r>.9 else 96 if r>.28 else 40 if r>.08 else 24)
    profile=[(r,-t),(r,0)]+([(inner,0),(inner,-t)] if inner else [])
    cir=[(cos(tau*i/n),sin(tau*i/n)) for i in range(n)]
    v=[(a*rad,d*rad,dz) for rad,dz in profile for a,d in cir]
    f=[]
    for k in range(4 if inner else 1):
        u=k*n
        w=((k+1)%4)*n
        for i in range(n):
            j=(i+1)%n
            f.append((i+u,j+u,j+w,i+w))
    if not inner: f.extend([tuple(reversed(range(n))),tuple(range(n,n*2))])
    return mesh('Turned ring' if inner else 'Plate',v,f,m,b,(x,y,z),True)
def band(r,inner,z,t,m,b=.006):
    return disk(0,0,r,z,t,m,b,inner)
def plate(path,z,thick,m,b=.008,name='Cut plate'):
    n=len(path)
    if sum(x*path[(i+1)%n][1]-y*path[(i+1)%n][0] for i,(x,y) in enumerate(path))<0:
        path=path[::-1]
    v=[(x,y,h) for h in (-thick,0) for x,y in path]
    f=[(i,(i+1)%n,n+(i+1)%n,i+n) for i in range(n)]
    f.extend([tuple(reversed(range(n))),tuple(range(n,n*2))])
    return mesh(name,v,f,m,b,(0,0,z))
def box(x,y,w,h,z,t,m,b=.006,a=0):
    o=plate([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],z,t,m,b)
    o.location.x=x
    o.location.y=y
    o.rotation_euler.z=-a
    return o
def path(points,rad,m,closed=False,name='Wire'):
    c=bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.bevel_depth=rad
    c.bevel_resolution=2
    s=c.splines.new('POLY')
    s.points.add(len(points)-1)
    for p,v in zip(s.points,points):
        p.co=(*v,1)
    s.use_cyclic_u=closed
    o=link(name,c)
    o.data.materials.append(m)
    return o
def ring(r,z,b,m,x=0,y=0):
    n=192 if r>.85 else 80
    path([(x+r*cos(a*tau/n),y+r*sin(a*tau/n),z) for a in range(n)],b,m,True)
def text(label,x,y,z,size,m,tracking=1):
    c=bpy.data.curves.new('Type','FONT')
    c.body=label
    c.font=font
    c.align_x='CENTER'
    c.align_y='CENTER'
    c.size=size
    c.space_character=tracking
    c.extrude=.001
    o=link('Engraving',c,(x,y,z))
    o.data.materials.append(m)
    return o
def polar(a,r):
    return (sin(a)*r,cos(a)*r)
def screw(x,y,r,z,a=0):
    disk(x,y,r*1.18,z-.011,.021,dark,.004)
    disk(x,y,r,z,.025,nickel,.009)
    box(x,y,r*1.72,r*.22,z+.001,.003,dark,.001,a)
def teeth(x,y,r,ir,z,t,n,m,depth,a=0,profile=(.12,.26,.74,.88)):
    per=4*n
    v=[]
    for inner,h in [(False,-t),(False,0),(True,0),(True,-t)]:
        for i in range(n):
            for f,rad in zip(profile,(r-depth,r,r,r-depth)):
                theta=(i+f)*tau/n+a
                size=ir if inner else rad
                v.append((cos(theta)*size,sin(theta)*size,h))
    f=[]
    for k in range(4):
        u=k*per
        w=((k+1)%4)*per
        for i in range(per):
            j=(i+1)%per
            f.append((i+u,j+u,j+w,i+w))
    mesh('Milled teeth',v,f,m,.003,(x,y,z))
def wheel(x,y,r,n,z,m,angle,spokes=5):
    disk(x,y,r*.58,z-.055,.05,steel,.01,inner=r*.41)
    teeth(x,y,r,r*.75,z,.045,n,m,.052,angle,(.19,.35,.65,.81))
    ring(r*.78,z,.007,edge,x,y)
    for i in range(spokes):
        a=angle+i*tau/spokes
        xx,yy=polar(a,.43*r)
        box(x+xx,y+yy,r*.119,.71*r,z-.004,.044,m,.007,a)
    disk(x,y,.23*r,z+.014,.08,m,.01)
    disk(x,y,.125*r,z+.02,.05,dark,.006)
    disk(x,y,.08*r,z+.03,.04,nickel,.005)
def knurl(x,y,r,z,depth,n=60):
    teeth(x,y,r,r*.8,z,depth,n,brass,.019)
    disk(x,y,r-.014,z+.015,.03,edge,.01)
    disk(x,y,r*.85,z+.024,.02,old,.005)
    disk(x,y,r*.78,z+.029,.025,brass,.008)
def arc(r,a,b,z,thick,m):
    path([(*polar(a+(b-a)*i/120,r),z) for i in range(121)],thick,m)

def base(level):
    box(0,0,12,8,0,.3,leather,.05)
    disk(0,0,1.67,.14,.14,dark,.037)
    disk(0,0,1.624,.236,.13,old,.03)
    disk(0,0,1.605,.286,.11,brass,.031)
    disk(0,0,1.516,.289,.055,face,.02)
    band(1.562,1.509,.303,.05,edge,.009)
    text('VOLUME',0,-.674,.295,.169,ink,1.22)
    if level>=2:
        for i in range(11):
            a=radians(-135+i*27)
            x,y=polar(a,1.318)
            box(x,y,.032,.138,.296,.009,ink,.002,a)
            if level>=3 and i%2==0:
                text(str(i),*polar(a,1.105),.294,.158,ink)
        for i in range(51):
            if i%5:
                a=radians(-135+i*5.4)
                box(*polar(a,1.355),.012,.07,.295,.007,brass,.002,a)
    else:
        arc(1.315,radians(-135),radians(135),.292,.01,old)
        for a in (-135,135):
            disk(*polar(radians(a),1.315),.032,.298,.01,ink,.003)
    if level>=3:
        disk(0,0,1.81,.129,.114,steel,.041)
        teeth(0,0,1.771,1.615,.263,.157,142,old,.037)
        band(1.734,1.595,.288,.089,brass,.014)
        ring(1.694,.287,.009,edge)
        ring(1.632,.287,.008,old)
        band(1.489,1.449,.301,.02,old,.005)
        arc(1.392,radians(-136),radians(136),.296,.005,edge)
        for i in range(8):
            a=tau*(i+.5)/8
            screw(*polar(a,1.656),.054,.307,a*3.6)
        ring(.376,.294,.009,old)
        ring(.399,.295,.004,edge)
        text('NOCTURNE',0,.652,.294,.108,brass,1.16)
        for side in (-1,1):
            box(side*.505,-.67,.11,.009,.294,.005,brass,.002)
    if level>=4:
        # A scalloped guilloche border and a small star at the foot of the scale.
        for i in (-1,1):
            path([(*polar(a,1.585+i*.016*sin(98*a)),.292) for a in [tau*k/1372 for k in range(1372)]],.0048,old,True)
            for w in (-1,1):
                path([(*polar(a,.877+w*.035*sin(a*37)),.295) for a in [i*(.5+k*2.00/416) for k in range(417)]],.0046,brass)
        for i in range(8):
            a=i*tau/8
            r=.14 if i%2==0 else .08
            plate([(x,y-1.128) for x,y in [polar(a-.85,.031),polar(a,r),polar(a+.85,.031),(0,0)]],.302,.01,edge,.001)
        for side in (-1,1):
            for i in range(3):
                disk(side*(.21+i*.075),-1.128,.014-.003*i,.302,.01,brass,.002)
        ring(1.445,.304,.007,edge)
        for i in range(96):
            a=tau*i/96
            disk(*polar(a,1.425),.0105,.300,.009,brass,.003,n=12)

def pointer(level):
    a=radians(config['pointerClockwiseDeg'])
    if level<4:
        box(*polar(a,.575),.049,1.27,.369,.055,edge,.011,a)
        if level>=3: knurl(0,0,.27,.39,.09,48)
        else: disk(0,0,.162,.407,.115,brass,.024)
        disk(0,0,.137 if level>=3 else .122,.416,.02,face,.006)
        disk(0,0,.047,.427,.02,edge,.006)
    else:
        for s in (-1,1):
            p=plate([(0,1.269),(s*.083,.911),(s*.049,.726),(s*.026,.310),(s*.035,-.412),(0,-.40),(0,.653),(s*.034,.912)],.397,.037,edge,.003)
            p.rotation_euler.z=-a
        xx,yy=polar(a,-.415)
        disk(xx,yy,.108,.397,.035,edge,.005,.071)
        knurl(0,0,.268,.421,.123,48)
        ring(.185,.451,.009,edge)
        disk(0,0,.155,.454,.034,old,.009)
        disk(0,0,.124,.47,.03,edge,.012)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.096,location=(0,0,.463))
        g=bpy.context.object
        g.scale.z=.66
        g.data.materials.append(gem)

def wings(level):
    # Brass mount, dark wells and a replaceable cap on each side.
    for s in (-1,1):
        x0=1.28
        sz=1 if level==5 else .7
        def coords(x,y):
            return (s*(x0+(x-x0)*sz),y*sz)
        half=[(1,1.26),(1.49,1.24),(1.6,1.21),(1.74,1.1),(1.91,1.04),(2.2,1.01),
              (2.37,.99),(2.53,.91),(2.79,.77),(3.14,.68),(3.26,.58),(3.3,.42),
              (3.3,.255),(3.415,.18),(3.47,.07),(3.47,0)]
        outline=half+[(x,-y) for x,y in reversed(half[:-1])]
        def scaled(f):
            return [coords(2.07+(x-2.07)*f,y*f) for x,y in outline]
        plate(scaled(1),.088,.083,old,.027)
        plate(scaled(.976),.121,.054,brass,.012)
        plate(scaled(.921),.135,.045,steel if level==4 else dark,.013)
        path([(x,y,.146) for x,y in scaled(.90)],.011,edge,True)
        for u in (-1,1):
            if level==5 and u==-1: continue
            ax,ay=coords(3.094,u*.47)
            screw(ax,ay,.064*sz,.158,s*u*.94)
        if level==4:
            # Mirrored foliate tendrils.
            for u in (-1,1):
                path([(*coords(x,u*y),.155) for x,y in [(1.74,.61),(1.95,.42),(2.18,.16),(2.38,.05),(2.73,0),(2.94,0)]],.018,brass)
                for j in (0,1):
                    pts=[]
                    for i in range(120):
                        a=i*.058
                        r=(.345-j*.145)*(1-i/138)
                        xx=2.16+j*.485+r*sin(a)
                        yy=.50-j*.195-r*cos(a)
                        pts.append((*coords(xx,u*yy),.153))
                    path(pts,.012,edge)
                    disk(pts[-1][0],pts[-1][1],.022,.177,.034,brass,.007)
                for j in range(3):
                    x=2.88+j*.09
                    y=.14+.032*j
                    plate([coords(x-.106,u*(y-.084)),coords(x,u*(y-.035)),coords(x+.045,u*(y+.032)),coords(x-.044,u*(y-.003))],.164,.018,brass,.003)
            disk(*coords(3.13,0),.102,.182,.047,old,.008)
            disk(*coords(3.13,0),.088,.2,.025,edge,.008)
            screw(*coords(3.13,0),.06,.22,-s*.43)
        else:
            for x,y in [(2.29,.17),(2.9,-.265),(2.068,-.57)]:
                disk(s*x,y,.2,.215,.08,old,.01)
            phase=.12 if s==1 else .27
            def mesh_phase(x,y,n):
                theta=atan2(y-.17,s*(x-2.29))
                return theta+pi-((.5-(theta-phase)*36/tau)%1)*tau/n
            wheel(s*2.29,.17,.487,36,.281,brass,phase,6)
            wheel(s*2.90,-.265,.307,22,.281,nickel,mesh_phase(2.90,-.265,22),5)
            wheel(s*2.068,-.57,.335,24,.281,brass,mesh_phase(2.068,-.57,24),5)
            # A blue steel bridge riveted into two bearing seats.
            bridge=[(1.64,.94),(1.77,1.01),(2.32,.835),(2.4,.74),(2.34,.66),(2.13,.676),(1.92,.687),(1.77,.67),(1.68,.64)]
            plate([(s*x,y) for x,y in bridge],.319,.182,brass,.026)
            plate([(s*x,y) for x,y in [(1.79,.904),(2.28,.792),(2.28,.748),(1.79,.77)]],.325,.014,old,.007)
            screw(1.79*s,.85,.075,.344,.7)
            screw(2.268*s,.758,.05,.342,.97)
            plate([(s*x,y) for x,y in [(2.015,-.431),(2.194,-.486),(2.3,-.67),(2.49,-.694),(2.936,-.5),(3.07,-.576),(2.4,-.888),(2.24,-.924),(1.96,-.655)]],.368,.052,steel,.017)
            disk(2.067*s,-.57,.13,.373,.065,brass,.01)
            screw(s*2.067,-.57,.078,.39,-s*.7)
            screw(s*2.423,-.777,.068,.39,-s*1.1)
            disk(s*2.90,-.265,.127,.326,.034,old,.008)
            screw(s*2.9,-.265,.075,.347,s*.64)
            disk(s*2.29,.17,.178,.331,.056,old,.008)
            teeth(s*2.29,.17,.177,.066,.379,.055,16,nickel,.028)
            disk(s*2.29,.17,.112,.391,.042,brass,.009)
            disk(s*2.29,.17,.069,.407,.031,gem,.014)
            path([(s*x,y,.393) for x,y in [(2.88,.5),(2.85,.405),(2.777,.32),(2.67,.253),(2.56,.212),(2.425,.186)]],.036,edge)
            disk(s*2.88,.483,.126,.399,.264,steel,.016)
            ring(.108,.397,.01,brass,s*2.88,.483)
            screw(s*2.88,.483,.064,.425,-s*.23)
            knurl(s*3.246,.048,.130,.274,.14,24)
            screw(s*3.246,.048,.063,.331,s*1.26)
            for i in range(3):
                disk(s*(2.49-.14*i),-.49+.05*i,.025,.183,.048,brass,.006)
    if level>=4:
        for u in (-1,1):
            y=1.48*u
            for dy in (-.058,.058):
                path([(-5,y+dy,.001),(5,y+dy,.001)],.009,old if u==1 else dark)
            for i in range(-27,28):
                if abs(i)<6: continue
                x=i*.158
                for j in (-1,1):
                    disk(x+.054*j,y+.008*j,.016,.005,.009,dark,.002,n=10)
                path([(x-.064,y-.009,0),(x-.044,y-.006,.012),(x+.047,y+.006,.012),(x+.064,y+.009,0)],.0105,cord)

def build(level):
    base(level)
    pointer(level)
    if level>=4: wings(level)

for alloy,lighting in product(alloys if alloy_arg=='*' else [alloy_arg],lights if lighting_arg=='*' else [lighting_arg]):
    for obj in list(scene.objects):
        if obj.type!='CAMERA': bpy.data.objects.remove(obj,do_unlink=True)
    setup_lights()
    setup_stock(alloy)
    for step in stages:
        f=home/f'{style}-{alloy}-{lighting}-{step}.png'
        if f.exists(): continue
        for obj in list(scene.objects):
            if obj.type not in ('LIGHT','CAMERA'): bpy.data.objects.remove(obj,do_unlink=True)
        for group in [bpy.data.meshes,bpy.data.curves,bpy.data.lights,bpy.data.materials]:
            for block in list(group):
                if block.users==0 and block not in (brass,edge,old,steel,nickel,dark,face,ink,leather,cord,gem):
                    group.remove(block)
        build(int(step))
        scene.render.filepath=str(f)
        bpy.ops.render.render(write_still=True)
        print('Rendered',f.name,flush=True)
