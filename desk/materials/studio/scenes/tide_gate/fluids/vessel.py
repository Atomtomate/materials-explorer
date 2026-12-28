"""Optional T6 instrument. Install once in place of the public sight or arc.

Only the original module and its arc cartridge are required. The experimental
renderers, meters and rejected variations are independent of this build.
"""
from math import cos,pi,radians,sin
import bpy
from . import module as m, candidate

ANGLE,BACK,SHIFT=50.,2.85,-9.     # degrees, mm from jacket, oil boss offset
ALBEDO=(.97,.94,.88)
SCATTER,LIMIT,LOSS=8.,.60,1.55   # inverse mm, mm, inverse mm


def materials():
    # A two-flux core with symmetric smoke. For slab thickness d in mm,
    # c=min(d,LIMIT), T=exp(-LOSS*(d-c))/(1+SCATTER*c), R=SCATTER*c*T.
    # Apply once at the front of the pressed shell. Both branches are diffuse.
    mat,tree,out=m._tree("White pressed opal")
    def node(kind,x,y):
        item=tree.nodes.new('ShaderNode'+kind)
        item.location=(x,y)
        return item
    def op(name,src,value,x,y):
        item=node('Math',x,y)
        item.operation=name
        for i,v in enumerate((src,value)):
            if isinstance(v,(int,float)):
                item.inputs[i].default_value=v
            elif v is not None:
                tree.links.new(v,item.inputs[i])
        return item
    d=node('Attribute',-1350,60)
    d.attribute_name="pressedThickness_mm"
    layer=op('MINIMUM',d.outputs['Fac'],LIMIT,-1150,80)
    den=op('MULTIPLY_ADD',layer.outputs[0],SCATTER,-940,270)
    den.inputs[2].default_value=1.
    split=op('DIVIDE',1.,den.outputs[0],-720,270)
    extra=op('SUBTRACT',d.outputs['Fac'],layer.outputs[0],-940,-70)
    loss=op('MULTIPLY',extra.outputs[0],-LOSS,-720,-70)
    a=op('EXPONENT',loss.outputs[0],None,-500,-70)
    mix=node('MixShader',50,50)
    tree.links.new(split.outputs[0],mix.inputs[0])
    for i,kind in enumerate(('BsdfDiffuse','BsdfTranslucent')):
        bs=node(kind,-225,80-200*i)
        tree.links.new(a.outputs[0],bs.inputs['Color'])
        tree.links.new(bs.outputs[0],mix.inputs[1+i])
    tree.links.new(mix.outputs[0],out.inputs[0])
    back,tree,out=m._tree('Opal exit')
    bs=tree.nodes.new('ShaderNodeBsdfTransparent')
    bs.inputs['Color'].default_value=(1,1,1,1)
    tree.links.new(bs.outputs[0],out.inputs[0])
    return mat,back


def seat(parts,spec):
    label,x,v,R,bore,lo,hi,level,lift,*_=spec
    gilt=bpy.data.materials[m.PREFIX+'Burnished edges']
    parts.turn(label+" heel lip",(x,v,lo),
               [(R+.4,.3),(R+.85,.48),(R+.81,.86),(R+.1,1.05)],gilt,caps=False,n=80)
    old=bpy.data.objects[m.PREFIX+label+' jacket']
    mat=old.data.materials[0]
    # The outer jacket flares between collar and barrel. Dry and wet rings
    # retain exactly the same coordinates as the public tube.
    # Two support rings keep the long straight section exactly radial.
    profile=[(R-1.6,lo),(R-.35,lo+.72),(R+.6,lo+1.55),(R+1.23,lo+2.7),
             (R+1.32,lo+3.65),(R+1.08,lo+4.6),(R+.59,lo+5.25),(R+.13,lo+6.1),
             (R,lo+7.8),(R,lo+9.),(R,hi-5.2),(R,hi-4),(R-.24,hi-2),(R-.95,hi-.65),
             (R-1.5,hi),(bore,hi),(bore,level+lift)]
    new=parts.turn(label+" rolled sight",(x,v,0),profile,mat,n=80,caps=False)
    contact=zip(new.data.vertices[-80:],old.data.vertices[-80:])
    assert all(a.co==b.co for a,b in contact)
    oldmesh=old.data
    bpy.data.objects.remove(old,do_unlink=True)
    if not oldmesh.users:
        bpy.data.meshes.remove(oldmesh)
    # Clear the 1.32 mm roll with the original 2.25 mm stay.
    stay=bpy.data.objects[m.PREFIX+label+' stay']
    for vertex in stay.data.vertices:
        vertex.co.x+=.00125


def finish():
    # Keep the cast side and rim, diameter, seat height and liquid unchanged.
    # Only the existing flat surface looking up into the bore is replaced.
    mat,tree,out=m._tree('Porcelain heel')
    bs=tree.nodes.new('ShaderNodeBsdfDiffuse')
    bs.inputs['Color'].default_value=(*ALBEDO,1.)
    tree.links.new(bs.outputs[0],out.inputs[0])
    faces={}
    for label,_,_,_,_,lo,*rest in m.COLUMNS:
        mesh=bpy.data.objects[m.PREFIX+label+' gasket'].data
        top=[p for p in mesh.polygons if p.normal.z>.999]
        assert len(top)==1
        face=top[0]
        assert len(face.vertices)==48 and abs(1000*face.center.z-lo-.6)<.001
        assert len(mesh.materials)==1
        mesh.materials.append(mat)
        face.material_index=1
        faces[label]=face.index
    return dict(name='Porcelain heel',reflectanceRGB=ALBEDO,faces=faces,overSeat_mm=.6)


def section(a,q,shift):
    """Radial thickness (mm) of a moulded filter. q spans the two seats."""
    t=max(0.,min(1.,(q-.55)/.45))
    shoulder=1.46*t*t*(3-2*t)
    bulge=.40*max(0.,1-((a-shift)/23.)**2-((q-.41)/.54)**2)**2
    # Matched shallow oval recesses, symmetric about the centre. Both sizes
    # share the same tooling layout, a third of the way up the span.
    seat=max(0.,1-((abs(a)-18.)/7.5)**2-((q-1/3)/.047)**2)**2
    return (.315+shoulder+bulge)*(1-.78*seat)


def stations():
    """Concentrate samples around the paired milled recesses and grips."""
    a=(0.,2.5,5.,7.5,9.)+tuple(10.5+.9375*i for i in range(17))+(28.,31.,35.,40.,45.,47.,49.,50.)
    q=(0.,.09,.135,.18,.225,.26,.28)+tuple(1/3+.047*(i/8-1) for i in range(17))
    q+=(.39,.415,.445,.475,.505,.53)+tuple(.55+.025*i for i in range(18))+(1.,)
    return tuple(-v for v in reversed(a[1:]))+a,q


def envelope(parts,spec,mat,back):
    label,x,v,R,_,lo,hi,*_=spec
    verts,faces=[],[]
    angles,heights=stations()
    nu,nz=len(angles)-1,len(heights)-1
    shift=SHIFT if label=='Oil' else 0.
    def index(i,j,k):
        return (i*(nz+1)+j)*2+k
    for i in range(nu+1):
        a=angles[i]
        theta=radians(a)
        # Gently scallop the polished bottom edge and uncover the rolled heel.
        lower=lo+9.+2.55*cos(pi*a/ANGLE)
        for j in range(nz+1):
            z=lower if j==0 else hi-1 if j==nz else lo+heights[j]*(hi-lo)
            thickness=section(a,(z-lo)/(hi-lo),shift)
            assert .04<thickness<1.90
            for radius in (R+BACK-thickness,R+BACK):
                verts.append((x+radius*sin(theta),v+radius*cos(theta),z))
            if i>0 and j>0:
                for k in (0,1):
                    face=(index(i-1,j-1,k),index(i,j-1,k),index(i,j,k),index(i-1,j,k))
                    faces.append(face if not k else face[::-1])
    for i in range(nu):
        for j in (0,nz):
            face=(index(i,j,0),index(i+1,j,0),index(i+1,j,1),index(i,j,1))
            faces.append(face if j else face[::-1])
    for j in range(nz):
        for i in (0,nu):
            face=(index(i,j,0),index(i,j,1),index(i,j+1,1),index(i,j+1,0))
            faces.append(face if i else face[::-1])
    obj=parts.mesh(label+" crown",verts,faces,mat,True)
    obj.data.set_sharp_from_angle(angle=.65)
    mesh=obj.data
    depths=[]
    for i in range(0,len(mesh.vertices),2):
        d=(mesh.vertices[i].co-mesh.vertices[i+1].co).length*1000
        depths.extend((d,d))
    depth=mesh.attributes.new('pressedThickness_mm','FLOAT','POINT')
    depth.data.foreach_set('value',depths)
    mesh.materials.append(back)
    mesh.polygons.foreach_set('material_index',
        [int(any(i%2 for i in face.vertices)) for face in mesh.polygons])
    return len(mesh.polygons)


def catches(parts,spec):
    """Four short retaining straps from the lip of the insert to the carrier beads."""
    label,x,v,R,_,lo,hi,*_=spec
    gilt=bpy.data.materials[m.PREFIX+'Burnished edges']
    verts,faces=[],[]
    # Follow the back radius. Turn behind the end bead outside the opal panel.
    path=[(47.,2.83),(48.,2.83),(49.,2.83),(50.,2.83),(51.,2.83),
          (52.5,2.83),(52.5,4.05),(51.2,4.05),(51.2,3.21),(47.,3.21)]
    for sign in (-1,1):
        for z in (lo+17,hi-17):
            start=len(verts)
            footprint=path if sign>0 else path[::-1]
            for h in (z-3,z+3):
                for a,d in footprint:
                    u=sign*radians(a)
                    verts.append((x+(R+d)*sin(u),v+(R+d)*cos(u),h))
            n=len(footprint)
            faces.extend((tuple(reversed(range(start,start+n))),tuple(range(start+n,start+2*n))))
            faces.extend((start+i,start+(i+1)%n,start+(i+1)%n+n,start+i+n) for i in range(n))
    parts.mesh(label+' catches',verts,faces,gilt,bevel=.075)


def _reflector():
    mat,tree,out=m._tree('Silvered brass')
    bs=tree.nodes.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Base Color'].default_value=(.94,.89,.77,1)
    bs.inputs['Metallic'].default_value=1
    bs.inputs['Roughness'].default_value=.045
    tree.links.new(bs.outputs[0],out.inputs[0])
    return mat


# Bent brass blanks in the gap between the rolled barrel and its rear beads.
# y measures depth from the glass axis. A common rake tilts both blanks.
START,END,PIVOT=9.5,22.,14.
HALF,RAKE,BEND=32.5,-.15,-.020
STOCK=.44
INSET=21.


def profile(side,y):
    t=y-PIVOT
    return side*(HALF+BEND*t*t)+RAKE*t


def blade(parts,side,mirror,brass,blue):
    _,x,v,R,_,lo,hi,*_=m.COLUMNS[0]
    n=48
    verts,faces,slots=[],[],[]
    def face(ids,slot):
        faces.append(ids if side>0 else ids[::-1])
        slots.append(slot)
    for i in range(n+1):
        y=START+(END-START)*i/n
        for k in (0,1):
            u=x+profile(side,y)+side*STOCK*k
            verts.extend(((u,v+y,lo+INSET),(u,v+y,hi-INSET)))
        if i:
            a=4*(i-1)
            face((a,a+1,a+5,a+4),0)
            face((a+2,a+6,a+7,a+3),2)
            face((a,a+4,a+6,a+2),1)
            face((a+1,a+3,a+7,a+5),1)
    face((0,2,3,1),1)
    a=4*n
    face((a,a+1,a+3,a+2),1)
    obj=parts.mesh("Oil wing",verts,faces,mirror,True)
    obj.data.materials.append(brass)
    obj.data.materials.append(blue)
    obj.data.polygons.foreach_set('material_index',slots)
    obj.data.set_sharp_from_angle(angle=.64)
    # A short tab at either end grips the shield bead, clear of the white arc.
    a,b=28.99,abs(profile(side,21.82))+.26
    for z in (lo+27,hi-27):
        parts.plaque("Wing clasp",(x+side*(a+b)/2,v+22.17,z),
                    (b-a,1.08,4.2),brass,.085,.24)


def install_wings(scene):
    parts=m._Parts(scene,"Silvered cheeks")
    mirror=_reflector()
    brass=bpy.data.materials[m.PREFIX+'Turned brass']
    blue=bpy.data.materials[m.PREFIX+'Blued bronze']
    for side in (-1,1):
        blade(parts,side,mirror,brass,blue)
    return dict(name="Silvered cheeks",depth_mm=[START,END],centre_mm=PIVOT,
        halfWidth_mm=HALF,rake=RAKE,curve_per_mm=BEND,stock_mm=STOCK,
        inset_mm=INSET,roughness=.045)


TIP=205.25
HEAD=5.5
HT_MINOR,HT_MAJOR=4.8,5.2


def outline(j):
    """Flat-sided inlay with a broader, chamfered head on the outer edge."""
    z=1278+10*j
    left=204.5-(12.7,7,9,7,9)[j%5]
    minor=bool(j%5)
    stem=1.075 if minor else 1.325
    h=(HT_MINOR if minor else HT_MAJOR)*.5
    neck=TIP-HEAD
    lower=[(left,-stem),(neck-1.10,-stem),(neck,-h),(TIP-.46,-h),(TIP,-h+.46)]
    return [(u,z+d) for u,d in lower]+[(u,z-d) for u,d in reversed(lower)]


def graduations(scene):
    parts=m._Parts(scene,"Inlaid divisions")
    ink=bpy.data.materials[m.PREFIX+'Index ink']
    old=[obj for obj in scene.objects if obj.name.startswith(m.PREFIX+'Division')]
    assert len(old)==21 and all(obj.data.materials[0]==ink for obj in old)
    for obj in old:
        candidate._remove(obj)
    for j in range(21):
        # The back sits inside the rounded porcelain edge. The front stops
        # .09 mm short of the two copper pointers, as on the straight strokes.
        parts.extrude("Division",outline(j),-292.15,-292.91,ink,.055)
    return dict(name='Chamfered inlay',pitch_mm=10.,tip_mm=TIP,head_mm=HEAD,
                height_mm=[HT_MINOR,HT_MAJOR],front_mm=-292.91)


def fit(scene):
    """Fit the passive parts immediately after the arc in a fresh scene."""
    parts=m._Parts(scene,"White formed glass")
    glass,back=materials()
    faces={}
    for spec in m.COLUMNS:
        seat(parts,spec)
        faces[spec[0]]=envelope(parts,spec,glass,back)
        catches(parts,spec)
    mark=dict(name='Opal core',scatter_mm_inv=SCATTER,maximumOpal_mm=LIMIT,
              smokeLoss_m_inv=1000*LOSS,roll_mm=1.32,supportRings=2,
              back_mm=BACK,halfAngle_deg=ANGLE,oilBoss_deg=SHIFT,oilRecesses=True,
              crownFaces=faces,heel=finish())
    mark["wings"]=install_wings(scene)
    mark["divisions"]=graduations(scene)
    return mark


def build(scene,state="field"):
    """Build the whole unit. Control removes only the two liquid absorbers."""
    rec=candidate.build(scene,state)
    other=len(scene.objects)-rec['objects']
    rec['fitting']=fit(scene)
    rec['objects']=len(scene.objects)-other
    return rec
