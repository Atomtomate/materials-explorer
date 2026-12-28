"""Run a rear-wall trial on the exact same 55° glass faces."""
from pathlib import Path
from .. import quiet, tint, window

SOURCES = [Path(m.__file__) for m in (quiet,tint,window)]


def apply(scene,name):
    tint_on,rough = {'soft':(False,.115),'blue':(True,.115),'fine':(True,.080)}[name]
    return quiet.build(scene,cool=tint_on,roughness=rough)
