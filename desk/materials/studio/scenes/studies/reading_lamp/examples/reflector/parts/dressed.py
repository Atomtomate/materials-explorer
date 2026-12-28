"""A matched pass of the buff. Keep the previous shoulder, light and finish."""
import bpy
from . import cloth,polish,turn

DEFAULTS=polish.DEFAULTS.copy()
resolve=polish.resolve
aim_light=polish.aim_light
fitting=polish.fitting
TRIALS=dict(polish.TRIALS)
CHOICE='dressed'
for key,name in [('broadgold','burnish'),('pearl','cross'),('pearlwipe','dressed'),('softpearlwipe','light')]:
    assert name not in TRIALS and name+'short' not in TRIALS
    TRIALS[name]=key,1.
    TRIALS[name+'short']=key,0.


def apply(root,version):
    if version not in TRIALS:
        raise ValueError(version)
    if version in polish.TRIALS:
        return polish.apply(root,version)
    model,scale=TRIALS[version]
    polish.apply(root,model)
    if root['finish']=='brass':
        cloth.trace(turn.parts(root)['shade'],scale)
    return root


def experiment(m,settings=None,version=CHOICE):
    if version not in TRIALS:
        raise ValueError(version)
    pools=(bpy.data.meshes,bpy.data.materials)
    existing={item for ids in pools for item in ids}
    root=apply(fitting.build(m,settings),version)
    for ids in pools:
        blanks=[item for item in ids if item not in existing and not item.users]
        if blanks:
            bpy.data.batch_remove(ids=blanks)
    return root


def build(m,settings=None):
    return experiment(m,settings,CHOICE)
