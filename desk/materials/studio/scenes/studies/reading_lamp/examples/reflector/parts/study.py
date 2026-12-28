"""One independent interior for the fixed 4707801d0309 fitting."""
import bpy
from scenes.studies.reading_lamp.examples.fitting import study as fitting
from . import bowl,bulb,turn

DEFAULTS=fitting.DEFAULTS.copy()
resolve=fitting.resolve
aim_light=fitting.aim_light
CHOICE='opal'
TRIALS={
    'fitting':(None,None),
    'passive':('passive',None),
    'single':('single',None),
    'source':('single','opal'),
    'opal':('opal','opal'),
    'satin':('satin','opal'),
}


def apply(root,version):
    """Trial a liner or an envelope on just the newly made lamp."""
    line,light=TRIALS[version]
    parts=turn.parts(root)
    if line:
        bowl.line(parts,line)
    if light:
        bulb.fit(parts,light)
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
