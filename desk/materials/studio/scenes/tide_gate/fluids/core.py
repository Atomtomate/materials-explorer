"""An opal core with two equal smoked skins, cut to the pressed wall."""
import bpy
from . import module as m, frit, pressed, heel, splitter, polished

SCATTER=8.0      # inverse mm in the opal
LIMIT=.60        # maximum opal thickness in mm
LOSS=pressed.ABSORPTION*.001  # loss in the smoked skins, inverse mm


def laminate(tree):
    # The layer is reciprocal. Crossing both skins or returning through one
    # twice traverses the same nominal neutral thickness, d - min(d, LIMIT).
    attr=next(n for n in tree.nodes if n.type=='ATTRIBUTE')
    den=next(n for n in tree.nodes if n.type=='MATH' and n.operation=='MULTIPLY_ADD')
    def math(operation,source,value=None):
        n=tree.nodes.new('ShaderNodeMath')
        n.operation=operation
        tree.links.new(source,n.inputs[0])
        if value is not None:
            n.inputs[1].default_value=value
        return n
    d=attr.outputs['Fac']
    opal=math('MINIMUM',d,LIMIT)
    tree.links.new(opal.outputs[0],den.inputs[0])
    extra=math('SUBTRACT',d)
    tree.links.new(opal.outputs[0],extra.inputs[1])
    optical=math('MULTIPLY',extra.outputs[0],-LOSS)
    survival=math('EXPONENT',optical.outputs[0])
    for n in tree.nodes:
        if n.type in ('BSDF_DIFFUSE','BSDF_TRANSLUCENT'):
            tree.links.new(survival.outputs[0],n.inputs['Color'])


def install(scene):
    mark=frit.install(scene,SCATTER)
    laminate(bpy.data.materials[m.PREFIX+'White pressed opal'].node_tree)
    mark.update(name='Opal core',maximumOpal_mm=LIMIT,smokeLoss_m_inv=1000*LOSS,
                heel=heel.finish())
    return mark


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
