"""Passive two-mirror light return for the oil sight. No new emitters."""
from math import cos,radians,sin,sqrt
import bpy
from . import module as m, drawn

# Centre U,V and polynomial coefficients for y = v + a*x + b*z + c*x² + d*z².
# x,z are measured from the mirror centre in mm. Both plates are rigid and
# intercept the actual work lamp. There is no camera or level input.
FACETS=((216.25,-307.5,1.236,-.104,-.016,.004),
        (210.8,-274.,.680,.107,-.016,-.010))
CENTRE=1336.
WIDTH,HEIGHT=(3.2,6.6),16.


def _reflector():
    mat,tree,out=m._tree('Silvered brass')
    bs=tree.nodes.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Base Color'].default_value=(.94,.89,.77,1)
    bs.inputs['Metallic'].default_value=1
    bs.inputs['Roughness'].default_value=.045
    tree.links.new(bs.outputs[0],out.inputs[0])
    return mat


def _mirror(parts,number,finish,brass,back):
    x,y,a,b,c,d=FACETS[number]
    nu,nz=16,32
    verts,faces,slots=[],[],[]
    def face(ids,slot):
        faces.append(ids if number else ids[::-1])
        slots.append(slot)
    # First surface faces aft, second faces the barrel. The convex side of
    # each metal blank has a blued back and a small turned rim.
    for j in range(nz+1):
        for i in range(nu+1):
            t=HEIGHT*(j/nz-.5)
            rise=max(0.,abs(t)-HEIGHT/2+1.5)
            u=(WIDTH[number]/2-1.5+sqrt(max(0.,1.5**2-rise*rise)))*(2*i/nu-1)
            v=y+a*u+b*t+c*u*u+d*t*t
            verts_pair=[(x+u,v+(2*number-1)*.35*k,CENTRE+t) for k in (0,1)]
            verts.extend(verts_pair)
    def ix(i,j,k):
        return 2*(j*(nu+1)+i)+k
    for j in range(nz):
        for i in range(nu):
            for k in (0,1):
                ids=(ix(i,j,k),ix(i+1,j,k),ix(i+1,j+1,k),ix(i,j+1,k))
                inside=min(i,nu-1-i,j,nz-1-j)>0
                face(ids[::-1] if k else ids,(2 if inside else 1) if k else 0)
    for i in range(nu):
        for j in (0,nz):
            ids=(ix(i,j,0),ix(i,j,1),ix(i+1,j,1),ix(i+1,j,0))
            face(ids if j==0 else ids[::-1],1)
    for i in (0,nu):
        for j in range(nz):
            ids=(ix(i,j,0),ix(i,j+1,0),ix(i,j+1,1),ix(i,j,1))
            face(ids if i==0 else ids[::-1],1)
    obj=parts.mesh(('Collector','Return mirror')[number],verts,faces,finish,True)
    obj.data.materials.append(brass)
    obj.data.materials.append(back)
    obj.data.polygons.foreach_set('material_index',slots)
    obj.data.set_sharp_from_angle(angle=.65)


def _cradle(parts,sign,brass):
    # The front of each bracket follows the jacket. The rear widens into a
    # tongue held by the scale carrier, leaving the full rule visible.
    verts,faces=[],[]
    count=32
    for i in range(count+1):
        a=-28+62*i/count
        t=max(0.,min(1.,(3-a)/18.))
        span=37.25+5.6*t*t*(3-2*t)
        theta=radians(a)
        for r,z in ((32.84,-.41),(span,-.41),(span,.41),(32.84,.41)):
            verts.append((247-r*cos(theta),-290-r*sin(theta),CENTRE+sign*8.34+z))
        if i:
            p=4*(i-1)
            for j in range(4):
                q=(j+1)%4
                faces.append((p+j,p+j+4,p+q+4,p+q))
    end=4*count
    faces.extend(((0,1,2,3),(end+3,end+2,end+1,end)))
    parts.mesh("Fold bracket",verts,faces,brass,bevel=.11)


def install(scene):
    parts=m._Parts(scene,'Folding reflector')
    finish=_reflector()
    brass=bpy.data.materials[m.PREFIX+'Turned brass']
    blue=bpy.data.materials[m.PREFIX+'Blued bronze']
    for number in (0,1):
        _mirror(parts,number,finish,brass,blue)
    for sign in (-1,1):
        _cradle(parts,sign,brass)
    return dict(name="Silvered fold",centre_mm=CENTRE,widths_mm=WIDTH,height_mm=HEIGHT,
                coefficient_mm=FACETS,roughness=.045)


def fit(scene):
    mark=drawn.fit(scene)
    mark['return']=install(scene)
    return mark


def build(scene,state="field"):
    rec=drawn.build(scene,state)
    other=len(scene.objects)-rec['objects']
    rec['fitting']['return']=install(scene)
    rec['objects']=len(scene.objects)-other
    return rec
