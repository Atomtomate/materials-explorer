"""Isolate the shape of the scale inlays at unchanged lamp output."""
from . import cove as base, punch


def fit(scene):
    mark=base.fit(scene)
    mark['divisions']=punch.graduations(scene)
    return mark


def build(scene,state='field'):
    rec=base.build(scene,state)
    rec['fitting']['divisions']=punch.graduations(scene)
    return rec
