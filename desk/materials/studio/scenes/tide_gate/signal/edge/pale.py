"""Light-catching, passive alternative for the edge of Kite."""
from .. import kite, module
from .option import _tint

PALE = (.95, .988, 1.)


def build(scene, state="field", *, balance=False):
    """Use once in place of Kite. The emission colour and area are untouched."""
    info = kite.build(scene, state, balance=balance)
    group = scene.collection.children[info['collection']]
    _tint(group.objects[module.PREFIX+'Wind rose'], PALE)
    info.update(bevelBase=list(PALE))
    return info
