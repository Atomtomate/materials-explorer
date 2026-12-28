"""Opal core and porcelain end faces, with no front work-lamp collector."""
from . import core


def fit(scene):
    return core.install(scene)


def build(scene,state='field'):
    from . import candidate
    rec=candidate.build(scene,state)
    other=len(scene.objects)-rec['objects']
    rec['fitting']=fit(scene)
    rec['objects']=len(scene.objects)-other
    return rec
