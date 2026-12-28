"""An isolated passive graduation change. The opal scale itself stays fixed."""
import bpy
from . import module as m, candidate

TIP=205.25
HEAD=5.5
HT_MINOR,HT_MAJOR=4.8,5.2


def outline(j):
    """Flat-sided inlay with a broader, chamfered head on the outer edge."""
    z=1278+10*j
    left=204.5-(12.7,7,9,7,9)[j%5]
    minor=bool(j%5)
    stem=1.075 if minor else 1.325
    h=(HT_MINOR if minor else HT_MAJOR)*.5
    neck=TIP-HEAD
    lower=[(left,-stem),(neck-1.10,-stem),(neck,-h),(TIP-.46,-h),(TIP,-h+.46)]
    return [(u,z+d) for u,d in lower]+[(u,z-d) for u,d in reversed(lower)]


def graduations(scene):
    parts=m._Parts(scene,"Inlaid divisions")
    ink=bpy.data.materials[m.PREFIX+'Index ink']
    old=[obj for obj in scene.objects if obj.name.startswith(m.PREFIX+'Division')]
    assert len(old)==21 and all(obj.data.materials[0]==ink for obj in old)
    for obj in old:
        candidate._remove(obj)
    for j in range(21):
        # The back sits inside the rounded porcelain edge. The front stops
        # .09 mm short of the two copper pointers, as on the straight strokes.
        parts.extrude("Division",outline(j),-292.15,-292.91,ink,.055)
    return dict(name='Chamfered inlay',pitch_mm=10.,tip_mm=TIP,head_mm=HEAD,
                height_mm=[HT_MINOR,HT_MAJOR],front_mm=-292.91)
