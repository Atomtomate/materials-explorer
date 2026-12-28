"""Evaluate the frozen jewel and background without either glass surface."""
from .. import module as glass


def apply(scene,name):
    if name!='air':
        raise ValueError(name)
    info = glass.build(scene)
    for k in ('Hollow crown','Dew'):
        scene.objects['Glass · '+k].hide_render = True
    info['omittedForReference'] = True
    return info
