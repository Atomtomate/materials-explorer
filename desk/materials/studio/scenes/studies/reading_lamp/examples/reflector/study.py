"""Reading lamp with a continuous spun bell and a guarded opal cover.

Use this separate module as the lamp in a fresh room. The same four
component settings and two host light controls remain in effect.
"""
from .parts import dressed as release


CHOICE='dressed'
DEFAULTS=release.DEFAULTS.copy()
resolve=release.resolve
aim_light=release.aim_light
fitting=release.fitting


def build(m,settings=None):
    """Assemble the entire lamp before the ordinary room lighting call."""
    return release.experiment(m,settings,CHOICE)
