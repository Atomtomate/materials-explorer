"""Extra reflection on the returns, with the same clear central glass."""
from pathlib import Path
from .. import shoulder, window, inlay

SOURCES = [Path(window.__file__),Path(inlay.__file__)]


def apply(scene,name):
    rear = {'clear':0.,'satin':.24,'broad':.32}[name]
    info = shoulder.shape(scene)
    window.faces(scene,info,rear=rear)
    window.bevels(scene,info)
    return inlay.stripe(scene,info)
