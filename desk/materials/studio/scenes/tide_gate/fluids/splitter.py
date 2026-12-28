"""An opt-in light return with a thin semi-reflective collector and wire supports."""
from math import atan2,cos,radians,sin,sqrt,tau
import bpy
from mathutils import Vector
from . import module as m, drawn, return_cell as cell

FRACTION=.45
WIRE=.31


def _coating():
    # Reciprocal thin-sheet approximation. The same 45:55 split applies
    # from either side. No ray-type selectors or camera-facing normals.
    mat,tree,out=m._tree('Partly silvered collector')
    spec=tree.nodes.new('ShaderNodeBsdfPrincipled')
    spec.inputs['Metallic'].default_value=1
    spec.inputs['Base Color'].default_value=(1,1,1,1)
    spec.inputs['Roughness'].default_value=.045
    air=tree.nodes.new('ShaderNodeBsdfTransparent')
    mix=tree.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=FRACTION
    tree.links.new(air.outputs[0],mix.inputs[1])
    tree.links.new(spec.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],out.inputs[0])
    return mat


def _foil(parts):
    x,y,a,b,c,d=cell.FACETS[0]
    nu,nz=16,32
    verts,faces=[],[]
    for j in range(nz+1):
        t=cell.HEIGHT*(j/nz-.5)
        rise=max(0.,abs(t)-cell.HEIGHT/2+1.5)
        for i in range(nu+1):
            u=(cell.WIDTH[0]/2-1.5+sqrt(max(0.,1.5**2-rise*rise)))*(2*i/nu-1)
            v=y+a*u+b*t+c*u*u+d*t*t
            verts.append((x+u,v,cell.CENTRE+t))
            if i<nu and j<nz:
                k=j*(nu+1)+i
                faces.append((k,k+nu+1,k+nu+2,k+1))
    parts.mesh('Collector film',verts,faces,_coating(),True)


def _spring(parts,sign,finish):
    x,y,_,b,_,d=cell.FACETS[0]
    h=sign*cell.HEIGHT/2
    v=y+b*h+d*h*h
    angle0,angle1=radians(-9),atan2(-290-v,247-x)
    tail=sqrt((247-x)**2+(290+v)**2)
    centres=[]
    for i in range(25):
        t=i/24
        a=angle0+(angle1-angle0)*t
        r=tail+(41.3-tail)*(1-t)**3
        centres.append(Vector((247-r*cos(a),-290-r*sin(a),cell.CENTRE+h*(.62+.38*t))))
    verts,faces=[],[]
    n=10
    for i,p in enumerate(centres):
        tangent=(centres[min(i+1,24)]-centres[max(i-1,0)]).normalized()
        u=tangent.cross(Vector((0,0,1))).normalized()
        v=tangent.cross(u)
        for j in range(n):
            angle=tau*j/n
            verts.append(tuple(p+WIRE*(u*cos(angle)+v*sin(angle))))
            if i:
                q=(i-1)*n
                k=(j+1)%n
                faces.append((q+j,q+k,q+k+n,q+j+n))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))))
    parts.mesh('Light spring',verts,faces,finish,True).data.set_sharp_from_angle(angle=.75)


def install(scene):
    parts=m._Parts(scene,"Silvered collector")
    brass=bpy.data.materials[m.PREFIX+'Turned brass']
    blue=bpy.data.materials[m.PREFIX+'Blued bronze']
    _foil(parts)
    cell._mirror(parts,1,cell._reflector(),brass,blue)
    parts.plaque("Return pivot",(207.20,-276.15,cell.CENTRE),(2.3,2.1,10.5),brass,.23,.55)
    for sign in (-1,1):
        _spring(parts,sign,brass)
    return dict(name="Thin splitter",centre_mm=cell.CENTRE,widths_mm=cell.WIDTH,height_mm=cell.HEIGHT,
                coefficient_mm=cell.FACETS,roughness=.045,reflectingFraction=FRACTION,wireRadius_mm=WIRE)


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
