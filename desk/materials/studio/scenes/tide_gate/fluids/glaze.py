"""Isolate the finish of the existing wet lower seals on the white insert."""
from . import frit,heel


def fit(scene):
    mark=frit.fit(scene)
    mark['heel']=heel.finish()
    return mark


def build(scene,state='field'):
    rec=frit.build(scene,state)
    rec['fitting']['heel']=heel.finish()
    return rec
