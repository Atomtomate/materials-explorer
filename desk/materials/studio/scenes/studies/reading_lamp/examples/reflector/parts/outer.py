"""One-variable comparisons of the metal above the cobalt."""
from . import dome,tooling,turn

COATS={
    'dense':('same',None),
    'metric':('stock','metric'),
    'plain':('plain',None),
    'reed':('reed',None),
    'plainmetric':('plain','metric'),
    'sateen':('stock','satin'),
    'buff':('stock','buff'),
    'cut':('plain','satin'),
    'lapped':('plain','buff'),
    'flute':('reed','satin'),
}


def apply(root,version):
    die,coat=COATS[version]
    shade=turn.parts(root)['shade']
    if die=='stock':
        if root['finish']=='brass':
            dome.mark(shade)
    else:
        dome.sample(shade,die)
    if coat and root['finish']=='brass':
        metal,=[s for s in shade.material_slots if 'Worked sheet' in s.material.name]
        if coat=='metric':
            tooling.metric(metal)
        else:
            tooling.form(metal,coat)
    return root
