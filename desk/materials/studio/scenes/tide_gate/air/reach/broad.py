"""Fitted angular control only. Keep the low public field, vary just HG g.

For the comparison script's --wind override slot. No integration uses this.
"""


def build(scene, state="field"):
    from scenes.tide_gate.air import module
    if state!='field':
        raise ValueError('This is the low, broad angular control only')
    broad = module._banks(low=True,focused=False)
    field = module._banks(low=True,focused=True)
    changed = []
    for a,b in zip(broad,field,strict=True):
        assert a._replace(g=b.g)==b
        if a.g!=b.g:
            assert a.g==.68 and b.g==.87
            changed.append(a.name)
    assert changed==['Skimming drift','Windward strand','Sounding strand']
    return dict(module._install(scene,broad,'field'),variant='broad',changed=changed)
