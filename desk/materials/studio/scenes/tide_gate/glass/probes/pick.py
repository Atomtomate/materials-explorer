"""Exercise the actual opt-in call at the original glass construction point."""
from pathlib import Path
from .. import option,window

SOURCES = [Path(m.__file__) for m in (option,window)]


def apply(scene,name):
    if name!='ar':
        raise ValueError(name)
    return option.build(scene,'field')
