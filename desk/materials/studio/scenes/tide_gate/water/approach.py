"""Private rigid placement for a fully fitted turned landing, including its staff."""
from . import turned as t

DX,DY=-.055,-.120
WATER_PARTS=("Stair core","Limestone","Cobalt rim","Star rule","Dark edge","Shingle","Kelp","Long eelgrass")
HOST_PARTS=("T0 · Tally marks under the tide","T0 · Eelgrass and river stones","T0 · Tide staff")


def point(j,x,v=0,z=0):
    """Same local x, inboard and vertical coordinates as turned.point."""
    X,Y,Z=t.point(j,x,v,z)
    return X+DX,Y+DY,Z


def apply(scene):
    """For the in-memory frozen fixture only, after the host has fitted the garden."""
    objects=[scene.objects[t.P+k] for k in WATER_PARTS]+[scene.objects[k] for k in HOST_PARTS]
    assert all(o.parent is None for o in objects)
    token=[(o,o.location.copy()) for o in objects]
    for o,_ in token:
        o.location.x+=DX
        o.location.y+=DY
    return token


def restore(token):
    for obj,loc in token:
        obj.location=loc
