"""An optional named perspective in a private Tide Gate assembly.

Pass the unmodified host module, a new key and a VIEWS triple. The caller
owns scene creation. The camera registry is restored even on failure.
"""
from contextlib import contextmanager
import math


def coordinates(view):
    location,target,lens=view
    eye=tuple(map(float,location))
    aim=tuple(map(float,target))
    lens=float(lens)
    if len(eye)!=3 or len(aim)!=3 or not all(math.isfinite(x) for x in (*eye,*aim,lens)):
        raise ValueError('A VIEWS tuple requires finite metre coordinates and lens in mm')
    if lens<=0 or math.dist(eye,aim)<.1 or eye[2]<=0:
        raise ValueError('The visitor camera must be above the surface with a positive focal length')
    return eye,aim,lens


@contextmanager
def register(expose,name,pose):
    """Call expose.assemble or expose.run inside the context in an isolated worker."""
    previous=expose.VIEWS
    if name in previous:
        raise ValueError('Use a new name. Existing host views stay intact.')
    extended={**previous,name:coordinates(pose)}
    expose.VIEWS=extended
    try:
        yield extended[name]
    finally:
        expose.VIEWS=previous
