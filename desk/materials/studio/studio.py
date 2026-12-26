"""Small parts and portrait lights for the Nocturne cabinet. X right, Y up, Z towards the eye."""
import bpy, math, os
from mathutils import Vector
from math import sin, cos, pi

def mesh(name,verts,faces,mat,smooth=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    if mat: data.materials.append(mat)
    if smooth: data.polygons.foreach_set('use_smooth',[True]*len(faces))
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    return obj

def soften(o,b,segments=4):
    mod=o.modifiers.new('Soft arris','BEVEL')
    mod.width=b
    mod.segments=segments
    mod.harden_normals=True
    return o

def box(name,center,size,mat,bevel=0):
    x,y,z=[v*.5 for v in size]
    v=[(a,b,c) for c in (-z,z) for a,b in [(-x,-y),(x,-y),(x,y),(-x,y)]]
    o=mesh(name,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    o.location=center
    if bevel: soften(o,bevel)
    return o

def tube(name,points,radius,mat,cyclic=False):
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.bevel_depth=radius
    data.bevel_resolution=3
    data.use_fill_caps=True
    sp=data.splines.new('POLY')
    sp.points.add(len(points)-1)
    for p,co in zip(sp.points,points):
        p.co=(*co[:3],1.)
        if len(co)>3:p.radius=co[3]
    sp.use_cyclic_u=cyclic
    data.materials.append(mat)
    o=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(o)
    return o

def ball(name,center,radii,mat,seg=32):
    if isinstance(radii,(float,int)):radii=[radii]*3
    x,y,z=radii
    n=seg//2
    v=[(x*cos(i*2*pi/seg)*sin(j*pi/n),y*sin(i*2*pi/seg)*sin(j*pi/n),z*cos(j*pi/n)) for j in range(1,n) for i in range(seg)]+[(0,0,z),(0,0,-z)]
    f=[]
    for i in range(seg):
        k=(i+1)%seg
        f.extend([(len(v)-2,i,k),(len(v)-1,k+(n-2)*seg,i+(n-2)*seg)])
        for j in range(n-2):
            a=i+j*seg;b=k+j*seg
            f.append((a,a+seg,b+seg,b))
    o=mesh(name,v,f,mat,True)
    o.location=center
    return o

def solid(name,col,metal=0,rough=.4,coat=0):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*col,1)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Coat Weight'].default_value=coat
    return mat

def start(finish='used'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    colors={
        'brass':((.59,.334,.107),.95,.28),
        'gold':((.91,.636,.255),1,.19),
        'bronze':((.19,.075,.026),.88,.34),
        'patina':((.019,.063,.052),.36,.54),
        'enamel':((.004,.064,.068),.20,.29,.45),
        'copper':((.68,.22,.077),.94,.27),
        'ruby':((.31,.005,.009),.3,.19,.64),
        'steel':((.32,.34,.36),.94,.31),
        'ivory':((.79,.65,.41),0,.41),
        'black':((.006,.005,.008),.19,.4),
        'plaque':((.67,.43,.16),.69,.39)}
    if finish=='oxblood':
        colors.update(brass=((.39,.45,.5),.97,.31),bronze=((.086,.092,.102),.85,.35),plaque=((.61,.62,.60),.77,.41))
    m={k:solid(k,*c) for k,c in colors.items()}
    if finish!='new' and os.path.isfile('alloy.py'):
        from alloy import age
        age(m,colors,finish)
    return m

def rig(name,loc,dimensions,energy,color,target):
    d=bpy.data.lights.new(name,'AREA')
    d.energy=energy
    d.color=color
    d.shape='RECTANGLE'
    d.size,d.size_y=dimensions
    o=bpy.data.objects.new(name,d)
    bpy.context.collection.objects.link(o)
    o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o

def room(mode):
    world=bpy.data.worlds.new('Studio walls')
    bpy.context.scene.world=world
    world.use_nodes=True
    bg=world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.069,.065,.069,1)
    bg.inputs['Strength'].default_value=.85
    target=(600,360,0)
    if mode=='flat':
        rig('Broad light',(600,560,1660),(1950,1240),5600000,(1,.91,.81),target)
        return
    if mode=='evening':
        bg.inputs['Color'].default_value=(.028,.036,.065,1)
        rig('Lamp',(1470,830,664),(270,444),4850000,(1,.56,.201),target)
        rig('Skylight',(-150,1310,540),(910,1340),4500000,(.32,.61,1),target)
        rig('Foot',(80,-390,820),(1070,87),780000,(.68,.7,.85),target)
        rig('Lantern',(1020,230,1350),(490,680),356000,(1,.63,.24),target)
        return
    if mode=='rake':
        rig('North slit',(-345,1080,470),(170,484),12750000,(1,.89,.75),target)
        rig('Return',(1680,508,327),(183,1060),2260000,(.55,.71,1),target)
        rig('Linen',(610,770,1450),(1390,996),824000,(1,.89,.67),target)
        return
    rig('Window',(-570,1490,964),(385,595),13400000,(1,.88,.71),target)
    rig('East strip',(2000,560,480),(240,1340),2840000,(.62,.79,1),target)
    rig('Return',(530,-610,390),(870,85),465000,(1,.61,.29),target)
    rig('Linen',(825,850,1700),(1300,890),1240000,(1,.95,.9),target)

def render(path,center=(600,360,0),size=(1200,720),width=1200,samples=6,threads=8,mode='day',slope=(0,0),distance=4600):
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    if os.getenv('CABINET_CUDA'):
        cp=bpy.context.preferences.addons['cycles'].preferences
        cp.compute_device_type='CUDA'
        cp.refresh_devices()
        for dev in cp.devices:dev.use=(dev.type=='CUDA')
        scene.cycles.device='GPU'
    scene.cycles.samples=samples
    scene.cycles.max_bounces=5
    scene.cycles.diffuse_bounces=2
    scene.cycles.glossy_bounces=3
    scene.cycles.use_denoising=True
    scene.cycles.sample_clamp_indirect=4
    scene.render.threads_mode='FIXED'
    scene.render.threads=threads
    scene.render.resolution_percentage=100
    scene.render.resolution_x=width
    scene.render.resolution_y=round(width*size[1]/size[0])
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=os.path.abspath(path)
    scene.view_settings.exposure=1.35
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    cam=bpy.data.cameras.new('Portrait lens')
    cam.clip_end=16000
    cam.clip_start=1
    cam.type='ORTHO'
    cam.ortho_scale=max(size)
    o=bpy.data.objects.new('Portrait lens',cam)
    bpy.context.collection.objects.link(o)
    vec=Vector((*slope,1)).normalized()*distance
    o.location=Vector(center)+vec
    o.rotation_euler=Vector((0,0,1)).rotation_difference(vec).to_euler()
    scene.camera=o
    room(mode)
    bpy.ops.render.render(write_still=True)


