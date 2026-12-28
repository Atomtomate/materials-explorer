"""Optional passive sleeve on top of the arc. Imported only on request."""
from math import cos, radians, sin
import bpy
from . import module as m


def _screen():
    # A thin neutral-density film. This proxy transmits a fixed fraction at
    # every incidence. There is no ray type, eye position or fluid-level input.
    mat,tree,out=m._tree("Smoked insert")
    node=tree.nodes.new('ShaderNodeBsdfTransparent')
    node.inputs['Color'].default_value=(.165,.165,.165,1.)
    tree.links.new(node.outputs[0],out.inputs[0])
    return mat


def _sleeve(parts,spec,smoke,gilt):
    label,x,v,R,_,lo,hi,*_=spec
    base,top=lo+9,hi-1
    slots=(-45,-27,-9,9,27,45)
    # Punched windows between seven absorbing leaves. A small rake runs
    # continuously between the end collars. The lowest 9 mm are left open.
    def strip(name,mat,radius,i,lower,upper,nu):
        verts,faces=[],[]
        nz=20
        for j in range(nz+1):
            t=j/nz
            tilt=4*(t-.5)
            gap=.59+(.79 if label=='Oil' else 1.07)*(1-t)**2
            a=lower(tilt,gap)
            b=upper(tilt,gap)
            for k in range(nu+1):
                theta=radians(a+(b-a)*k/nu)
                verts.append((x+radius*sin(theta),v+radius*cos(theta),base+t*(top-base)))
                if k<nu and j<nz:
                    h=j*(nu+1)+k
                    faces.append((h,h+1,h+nu+2,h+nu+1))
        parts.mesh(label+' '+name+str(i),verts,faces,mat,True)
    for i in range(len(slots)+1):
        def start(tilt,gap):
            return slots[i-1]+tilt+gap if i else -51.
        def end(tilt,gap):
            return slots[i]+tilt-gap if i<len(slots) else 51.
        strip("leaf ",smoke,R+2.55,i,start,end,8)
        if i:
            strip("gilt fold ",gilt,R+2.40,i,start,lambda t,g:start(t,g)+.57,1)
    # One physical bead on the side facing the scale and a recessed lower rim.
    parts.turn(label+" heel lip",(x,v,lo),
               [(R+.4,.3),(R+.85,.48),(R+.81,.86),(R+.1,1.05)],gilt,caps=False,n=80)


def _rolled_glass(parts,spec):
    label,x,v,R,bore,lo,hi,level,lift,*_=spec
    old=bpy.data.objects[m.PREFIX+label+' jacket']
    mat=old.data.materials[0]
    # The outer jacket flares between collar and barrel. Dry and wet rings
    # retain exactly the same coordinates as the public tube.
    profile=[(R-1.6,lo),(R-.35,lo+.72),(R+.6,lo+1.55),(R+1.23,lo+2.7),
             (R+1.32,lo+3.65),(R+1.08,lo+4.6),(R+.59,lo+5.25),(R+.13,lo+6.1),
             (R,lo+7.8),(R,hi-4),(R-.24,hi-2),(R-.95,hi-.65),
             (R-1.5,hi),(bore,hi),(bore,level+lift)]
    new=parts.turn(label+" rolled sight",(x,v,0),profile,mat,n=80,caps=False)
    assert all(a.co==b.co for a,b in zip(new.data.vertices[-80:],old.data.vertices[-80:]))
    oldmesh=old.data
    bpy.data.objects.remove(old,do_unlink=True)
    if not oldmesh.users:
        bpy.data.meshes.remove(oldmesh)
    # Clear the 1.32 mm roll with the original 2.25 mm stay.
    stay=bpy.data.objects[m.PREFIX+label+' stay']
    for vertex in stay.data.vertices:
        vertex.co.x+=.00125


def fit(scene):
    """Call once after the optional arc. No power, source or liquid changes."""
    parts=m._Parts(scene,"Slotted sleeves")
    smoke=_screen()
    gilt=bpy.data.materials[m.PREFIX+'Burnished edges']
    for spec in m.COLUMNS:
        _sleeve(parts,spec,smoke,gilt)
        _rolled_glass(parts,spec)
    return dict(name="Slotted sleeve",slots=6,transmittance=.165,openFoot_mm=9,roll_mm=1.32)


def build(scene,state="field"):
    from . import candidate
    rec=candidate.build(scene,state)
    other=len(scene.objects)-rec['objects']
    rec['sleeve']=fit(scene)
    rec['objects']=len(scene.objects)-other
    return rec
