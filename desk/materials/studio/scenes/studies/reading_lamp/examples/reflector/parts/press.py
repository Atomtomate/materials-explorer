"""One convex sweep. Each choice keeps the original host and adjustment."""
import bpy
from . import ablation,aperture,edge,milk,models,planish,scoop,tooling,turn,turning

DEFAULTS=turning.DEFAULTS.copy()
resolve=turning.resolve
aim_light=turning.aim_light
fitting=turning.fitting
TRIALS=dict(turning.TRIALS)
CHOICE='broadgold'

# Match the warm brass controls at the same 160 x 1728 outer sampling.
for die in ('round','broad','drop','high'):
    for metal,scale in (('gold',0),('rub',.48),('taps',.84)):
        for name,skin,stop in [
            ('','etch',(8.14,3.81)),('milk',.386,(8.14,3.81)),
            ('opal',.325,(8.14,4.92)),('short','etch',(8.14,4.92)),
        ]:
            key=die+metal+name
            assert key not in TRIALS
            TRIALS[key]=(die,scale,skin,stop)


def apply(root,version):
    if version not in TRIALS:
        raise ValueError(version)
    if version in turning.TRIALS:
        return turning.apply(root,version)
    die,scale,skin,guard=TRIALS[version]
    models.apply(root,'disk')
    parts=turn.parts(root)
    slots=parts['globe.envelope'].material_slots
    if skin=='etch':
        milk.etch(slots[0])
    else:
        milk.milk(slots,skin)
    scoop.reform(parts['shade.liner'],'inward')
    shade=parts['shade']
    edge.sample(shade,die)
    if scale:
        planish.apply(shade,scale)
    if root['finish']=='brass':
        slot,=[s for s in shade.material_slots if 'Worked sheet' in s.material.name]
        tooling.metric(slot)
        ablation.constant(slot)
    aperture.emitter(parts,*guard)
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
