"""Opt-in T4 crown. The public module and its two states remain unchanged."""
from . import module, shoulder, window


def build(scene, state="field"):
    """Build the 55° shoulder with a clear 1.23 film on both window faces."""
    if state == 'control':
        return module.build(scene, state)
    if state != 'field':
        raise ValueError('Expected control or field')
    info = shoulder.shape(scene, 55)
    return window.faces(scene, info, index=1.23)
