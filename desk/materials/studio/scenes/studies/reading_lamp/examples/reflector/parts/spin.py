"""Paired experiments. Each recipe contains one die, polish, envelope and return."""
import bpy
from . import ablation,blank,hand,milk,models,planish,scoop,tooling,turn

DEFAULTS=models.DEFAULTS.copy()
resolve=models.resolve
aim_light=models.aim_light
fitting=models.base.fitting
CHOICE='ridge'
TRIALS={**models.TRIALS,**ablation.TRIALS}

for form in ('fair','ridge','cut','lapped'):
    for polish in ('satin','buff'):
        if form in ('cut','lapped') and polish!=('satin' if form=='cut' else 'buff'):
            continue
        key=form+('polish' if polish=='buff' and form not in ('cut','lapped') else '')
        for core,skin,returning,exterior,tag in (
            ('opal',None,None,'white',''),
            ('disk',None,None,'white','disk'),
            ('disk','etch',None,'white','etch'),
            ('disk','milk',None,'white','milk'),
            ('disk','etch',None,'satin','plate'),
            ('disk','etch','inward','white','cove'),
            ('disk','etch','outward','white','open'),
            ('disk','etch','inward','satin','dish'),
            ('disk','milk','inward','satin','flash'),
            ('disk','milk','inward','white','press'),
        ):
            if key+tag not in TRIALS:
                TRIALS[key+tag]=(form,polish,core,skin,returning,exterior)


# A second physical pass around the die. Store the base recipe beside
# the two switches so that each measured exposure can be replayed.
FINISH={}
for name in tuple(TRIALS):
    if not name.startswith(('cut','fair','ridge','lapped')):
        continue
    for suffix,burnished,tapped in (('hand',True,False),('tap',False,True),('both',True,True)):
        FINISH[name+suffix]=(name,burnished,tapped)
TRIALS.update(FINISH)


def apply(root,version):
    if version not in TRIALS:
        raise ValueError(version)
    if version in FINISH:
        base,burnished,tapped=FINISH[version]
        apply(root,base)
        shade=turn.parts(root)['shade']
        if tapped:
            planish.apply(shade)
        if burnished and root['finish']=='brass':
            slot,=[s for s in shade.material_slots if 'traverse' in s.material.name]
            hand.burnish(slot,base.startswith('ridge') and root['shade']=='bell')
        return root
    if version in ablation.TRIALS:
        return ablation.apply(models.apply(root,'opal'),version)
    if version in models.TRIALS:
        return models.apply(root,version)
    form,polish,core,skin,returning,lining=TRIALS[version]
    models.apply(root,'tin' if lining=='satin' else core)
    p=turn.parts(root)
    if skin=='etch':
        milk.etch(p['globe.envelope'].material_slots[0])
    elif skin=='milk':
        milk.milk(p['globe.envelope'].material_slots)
    if returning:
        scoop.reform(p['shade.liner'],returning)
    if form in ('fair','ridge'):
        shade=p['shade']
        blank.sample(shade,form=='ridge')
        if root['finish']=='brass':
            slot,=[s for s in shade.material_slots if 'Worked sheet' in s.material.name]
            tooling.form(slot,polish)
    else:
        models.outer.apply(root,form)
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
