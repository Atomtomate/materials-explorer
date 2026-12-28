"""An opt-in white scattering insert on the existing pressed mould.

The two-flux approximation acts once, at the front of the layer. The back
face is clear. Use this instead of an absorbing lens, never on top of it.
"""
import bpy
from . import module as m, barrel, pressed as p, collar, drawn, polished, splitter

S=5.5    # authored two-flux scattering coefficient in inverse millimetres
DEPTH="pressedThickness_mm"


def materials(s):
    mat,tree,out=m._tree("White pressed opal")
    diffuse=tree.nodes.new('ShaderNodeBsdfDiffuse')
    forward=tree.nodes.new('ShaderNodeBsdfTranslucent')
    for node in (diffuse,forward):
        node.inputs['Color'].default_value=(1,1,1,1)
    # Lossless slab in the two-flux limit, T=1/(1+s*d), R=1-T.
    attr=tree.nodes.new('ShaderNodeAttribute')
    attr.attribute_name=DEPTH
    denom=tree.nodes.new('ShaderNodeMath')
    denom.operation='MULTIPLY_ADD'
    denom.inputs[1].default_value=s
    denom.inputs[2].default_value=1.
    tree.links.new(attr.outputs['Fac'],denom.inputs[0])
    through=tree.nodes.new('ShaderNodeMath')
    through.operation='DIVIDE'
    through.inputs[0].default_value=1.
    tree.links.new(denom.outputs[0],through.inputs[1])
    mix=tree.nodes.new('ShaderNodeMixShader')
    tree.links.new(through.outputs[0],mix.inputs[0])
    tree.links.new(diffuse.outputs[0],mix.inputs[1])
    tree.links.new(forward.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],out.inputs[0])
    back,tree,out=m._tree('Opal exit')
    bs=tree.nodes.new('ShaderNodeBsdfTransparent')
    bs.inputs['Color'].default_value=(1,1,1,1)
    tree.links.new(bs.outputs[0],out.inputs[0])
    return mat,back


def scatter(obj,back):
    # The generated inner/outer pair is radial. Use the actual wall thickness,
    # including the recessed windows. The backs and cut edges are pass-through.
    mesh=obj.data
    xyz=mesh.vertices
    values=[]
    for i in range(0,len(xyz),2):
        d=(xyz[i].co-xyz[i+1].co).length*1000
        assert .04<d<1.90
        values.extend((d,d))
    depth=mesh.attributes.new(DEPTH,'FLOAT','POINT')
    depth.data.foreach_set('value',values)
    mesh.materials.append(back)
    mesh.polygons.foreach_set('material_index',
        [int(any(i%2 for i in face.vertices)) for face in mesh.polygons])
    return [min(values),max(values)]


def install(scene,s=S):
    parts=m._Parts(scene,"White formed glass")
    glass,back=materials(s)
    depths={}
    for spec in m.COLUMNS:
        collar.seat(parts,spec)
        rule=drawn.profile if spec[0]=='Oil' else p.section
        obj=p.envelope(parts,spec,glass,rule)
        depths[spec[0]]=scatter(obj,back)
        p.catches(parts,spec)
    return dict(name="White pressed opal",scatter_mm_inv=s,depths_mm=depths,barrel=barrel.straighten(),
                back_mm=p.BACK,halfAngle_deg=p.ANGLE,oilBoss_deg=drawn.SHIFT,oilRecesses=True)


def fit(scene):
    mark=install(scene)
    mark['return']=splitter.install(scene)
    return polished._coat(mark)


def build(scene,state='field'):
    from . import candidate
    rec=candidate.build(scene,state)
    other=len(scene.objects)-rec['objects']
    rec['fitting']=fit(scene)
    rec['objects']=len(scene.objects)-other
    return rec
