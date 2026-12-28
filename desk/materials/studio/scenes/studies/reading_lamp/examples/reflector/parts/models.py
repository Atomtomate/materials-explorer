"""Select one controlled lamp interior and an independent brass operation."""
import bpy
from . import study as base,outer,source,turn
DEFAULTS=base.DEFAULTS.copy()
resolve=base.resolve
aim_light=base.aim_light
CHOICE='cut'
TRIALS=dict(base.TRIALS)
for key in outer.COATS:
    TRIALS[key]=('opal','opal',key)
    TRIALS[key+'disk']=('opal','disk',key)
    TRIALS[key+'tin']=('satin','disk',key)
TRIALS['disk']=('opal','disk',None)
TRIALS['tin']=('satin','disk',None)


def apply(root,version):
    if version not in TRIALS:
        raise ValueError(version)
    if version in base.TRIALS:
        return base.apply(root,version)
    bowl,light,operation=TRIALS[version]
    base.apply(root,bowl)
    if light=='disk':
        source.button(turn.parts(root))
    if operation:
        outer.apply(root,operation)
    return root


def experiment(m,settings=None,version=CHOICE):
    if version not in TRIALS:
        raise ValueError(version)
    pools=(bpy.data.meshes,bpy.data.materials)
    existing={item for ids in pools for item in ids}
    root=apply(base.fitting.build(m,settings),version)
    for ids in pools:
        blanks=[item for item in ids if item not in existing and not item.users]
        if blanks:
            bpy.data.batch_remove(ids=blanks)
    return root


def build(m,settings=None):
    return experiment(m,settings,CHOICE)
