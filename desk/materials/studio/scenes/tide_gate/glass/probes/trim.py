"""One outer return per octant, tested on the clear 55° glass."""
from pathlib import Path
from .. import option, window, turn

SOURCES = [Path(m.__file__) for m in (window,turn,option)]


def apply(scene,name):
    if name!='clear':
        raise ValueError(name)
    return turn.build(scene,'field')
