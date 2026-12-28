"""An optional passive colour on the existing outer bevel of Kite."""
from .. import kite, module


COBALT=(.001,.014,.21)


def _tint(stone,colour):
    mat=stone.data.materials[module.PREFIX+'Girdle']
    assert mat.users==1
    shader=mat.node_tree.nodes.get('Principled BSDF')
    mat.diffuse_color=shader.inputs['Base Color'].default_value=(*colour,1)


def build(scene,state="field",*,balance=False):
    """Use once instead of Kite. Only the passive base colour of Girdle changes."""
    info=kite.build(scene,state,balance=balance)
    group=scene.collection.children[info['collection']]
    _tint(group.objects[module.PREFIX+'Wind rose'],COBALT)
    info.update(bevelBase=list(COBALT))
    return info
