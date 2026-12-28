"""An opt-in high-reflectance coating on the same thin two-sided collector."""
import bpy
from . import module as m, splitter

REFLECT=.90


def _coat(fitting):
    mat=bpy.data.materials[m.PREFIX+'Partly silvered collector']
    mix=next(n for n in mat.node_tree.nodes if n.type=='MIX_SHADER')
    assert not mix.inputs[0].is_linked
    mix.inputs[0].default_value=REFLECT
    fitting['return']['reflectingFraction']=mix.inputs[0].default_value
    return fitting


def fit(scene):
    return _coat(splitter.fit(scene))


def build(scene,state="field"):
    rec=splitter.build(scene,state)
    _coat(rec['fitting'])
    return rec
