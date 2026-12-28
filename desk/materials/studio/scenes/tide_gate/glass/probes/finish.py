"""One-variable sight window controls."""
from pathlib import Path
from .. import shoulder, window

SOURCES = [Path(window.__file__)]


def apply(scene,name):
    info = shoulder.shape(scene,55)
    if name == 'both':
        return window.faces(scene,info,index=1.38)
    rear = {'ar':0.,'satin':.24,'cut':.24,'precise':0.,'mist':.32,'matte':.32}[name]
    window.faces(scene,info,rear=rear)
    if name in ('cut','precise','matte'):
        window.bevels(scene,info)
    return info
