"""Neutral control for the T6 vessel tests. Same foot and glass as depth."""
from math import cos, radians, sin
import bpy
from . import module as m, depth

TRANSMISSION=.45


def sheet():
    mat,tree,out=m._tree('Neutral foil')
    bs=tree.nodes.new('ShaderNodeBsdfTransparent')
    bs.inputs['Color'].default_value=(TRANSMISSION,)*3+(1.,)
    tree.links.new(bs.outputs[0],out.inputs[0])
    return mat


def seat(parts,spec):
    label,x,v,R,_,lo,*_=spec
    gilt=bpy.data.materials[m.PREFIX+'Burnished edges']
    parts.turn(label+" heel lip",(x,v,lo),
               [(R+.4,.3),(R+.85,.48),(R+.81,.86),(R+.1,1.05)],gilt,caps=False,n=80)
    depth._rolled_glass(parts,spec)


def fit(scene):
    parts=m._Parts(scene,"Plain diffusers")
    mat=sheet()
    for spec in m.COLUMNS:
        seat(parts,spec)
        label,x,v,R,_,lo,hi,*_=spec
        verts,faces=[],[]
        for k in range(49):
            a=radians(-51+102*k/48)
            for z in (lo+9,hi-1):
                verts.append((x+(R+2.55)*sin(a),v+(R+2.55)*cos(a),z))
            if k:
                i=2*k
                faces.append((i-2,i-1,i+1,i))
        parts.mesh(label+' continuous foil',verts,faces,mat,True)
    return dict(name="Plain 45 percent foil",transmittance=TRANSMISSION,openFoot_mm=9,roll_mm=1.32)
