"""Passive porcelain facing on the existing wet ends of the two lower seals."""
import bpy
from . import module as m

ALBEDO=(.97,.94,.88)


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
