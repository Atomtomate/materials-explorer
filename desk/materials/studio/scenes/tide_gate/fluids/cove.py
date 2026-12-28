"""Opt-in opal core, porcelain seats and two reflecting cheeks behind the oil."""
from . import basin,wings


def fit(scene):
    mark=basin.fit(scene)
    mark['wings']=wings.install(scene)
    return mark


def build(scene,state='field'):
    rec=basin.build(scene,state)
    other=len(scene.objects)-rec['objects']
    rec['fitting']['wings']=wings.install(scene)
    rec['objects']=len(scene.objects)-other
    return rec
