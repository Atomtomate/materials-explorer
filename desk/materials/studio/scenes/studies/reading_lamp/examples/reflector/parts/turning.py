"""Fourth set of independent trials, including a tight toe above the band."""
import bpy
from . import ablation,aperture,glaze,hand,milk,models,planish,scoop,sheet,spin,tooling,turn

DEFAULTS=spin.DEFAULTS.copy()
resolve=spin.resolve
aim_light=spin.aim_light
fitting=spin.fitting
TRIALS=dict(spin.TRIALS)
CHOICE='arcguard'
# The same aperture can be fitted without any change to the outer form.
for die in ('arc','roll','draw','fair','ridge','cut'):
    for label,guard,chamber in [
        ('flat',None,'cove'),
        ('guard',(8.14,3.81),'cove'),
        ('guarded',(6.74,2.77),'cove'),
        ('shield',(8.14,3.81),'press'),
        ('cup',(8.14,3.81),'dish'),
        ('post',(8.14,3.81),'etch'),
        ('clear',(8.14,3.81),'disk'),
        ('opal',None,''),
    ]:
        for mark in ('hand','both'):
            key=die+label+('taps' if mark=='both' else '')
            assert key not in TRIALS,key
            TRIALS[key]=(die,guard,chamber,mark)


TONED={key+'amber':(key,'toner') for key in TRIALS if key not in spin.TRIALS}
TRIALS.update(TONED)

# A second control keeps the original burnishing graph on the new blank.
# Either leave all 24 tint lobes or substitute their circumferential mean
# and make the six grain maps finite in the same step as the earlier test.
for die in ('arc','roll','draw'):
    for label,finish in [('stock','old'),('gold','finite'),('goldtaps','imprint')]:
        TRIALS[die+label]=(die,(8.14,3.81),'cove',finish)


def form(root,die,chamber,mark):
    if die not in ('arc','roll','draw'):
        return spin.apply(root,die+chamber+mark)
    if chamber=='dish':
        models.apply(root,'tin')
    else:
        models.apply(root,'disk' if chamber else 'opal')
    parts=turn.parts(root)
    if chamber in ('cove','dish','etch'):
        milk.etch(parts['globe.envelope'].material_slots[0])
    if chamber=='press':
        milk.milk(parts['globe.envelope'].material_slots)
    if chamber in ('cove','press','dish'):
        scoop.reform(parts['shade.liner'],'inward')
    shade=parts['shade']
    sheet.sample(shade,die)
    if mark in ('both','imprint'):
        planish.apply(shade)
    if root['finish']=='brass':
        slot,=[s for s in shade.material_slots if 'Worked sheet' in s.material.name]
        if mark in ('finite','imprint'):
            tooling.metric(slot)
            ablation.constant(slot)
        elif mark!='old':
            tooling.form(slot,'satin')
            hand.burnish(slot)
    return root


def apply(root,version):
    if version not in TRIALS:
        raise ValueError(version)
    if version in TONED:
        apply(root,TONED[version][0])
        if root['finish']=='brass':
            shade=turn.parts(root)['shade']
            slot,=[s for s in shade.material_slots if 'Snag and burnish' in s.material.name]
            glaze.toner(slot)
        return root
    if version in spin.TRIALS:
        return spin.apply(root,version)
    die,guard,chamber,mark=TRIALS[version]
    form(root,die,chamber,mark)
    if guard:
        aperture.emitter(turn.parts(root),*guard)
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
