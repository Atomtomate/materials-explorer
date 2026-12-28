"""Two passive returns from the sides of the oil opal, behind the straight glass."""
import bpy
from . import module as m, return_cell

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


def install(scene):
    parts=m._Parts(scene,"Silvered cheeks")
    mirror=return_cell._reflector()
    brass=bpy.data.materials[m.PREFIX+'Turned brass']
    blue=bpy.data.materials[m.PREFIX+'Blued bronze']
    for side in (-1,1):
        blade(parts,side,mirror,brass,blue)
    return dict(name="Silvered cheeks",depth_mm=[START,END],centre_mm=PIVOT,
        halfWidth_mm=HALF,rake=RAKE,curve_per_mm=BEND,stock_mm=STOCK,
        inset_mm=INSET,roughness=.045)
