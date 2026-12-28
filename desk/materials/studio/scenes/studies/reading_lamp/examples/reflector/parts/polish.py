"""Paired treatments of the warm convex blank, independent of the room."""
import bpy
from . import pearl,press,turn

DEFAULTS=press.DEFAULTS.copy()
resolve=press.resolve
aim_light=press.aim_light
fitting=press.fitting
TRIALS=dict(press.TRIALS)
CHOICE='pearl'

for model,prefix in [('broadgold',''),('broadrub','soft'),('broadtaps','tap'),('roundgold','round')]:
    for cover,suffix in [((.235,.56),'pearl'),((.31,.605),'mist'),((.19,.611),'clear')]:
        for rag,end in [(False,''),(True,'wipe')]:
            key=prefix+suffix+end
            assert key not in TRIALS
            TRIALS[key]=model,cover,rag
    TRIALS[prefix+'wipe']=model,None,True


def apply(root,version):
    if version not in TRIALS:
        raise ValueError(version)
    if version in press.TRIALS:
        return press.apply(root,version)
    model,cover,rag=TRIALS[version]
    press.apply(root,model)
    parts=turn.parts(root)
    if cover:
        pearl.flash(parts['globe.envelope'],*cover)
    if rag and root['finish']=='brass':
        pearl.wipe(parts['shade'])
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
