"""An alternative to the broad stamped ends at the original 10 mm pitch."""
import bpy
from . import module as m, vessel


def outline(j):
    """Truncated lozenge on a fine stem. The shoulder marks the original axis."""
    z=1278+10*j
    left=204.5-(12.7,7,9,7,9)[j%5]
    stem,wide,point=(.9,1.90,.85) if j%5 else (1.10,2.1,1.)
    lower=[(left,-stem),(199.5,-stem),(200.9,-wide),(203.8,-wide),(205.25,-point)]
    return [(u,z+d) for u,d in lower]+[(u,z-d) for u,d in reversed(lower)]


def form(scene,mark):
    stamps=[obj for obj in scene.objects if obj.name.startswith(m.PREFIX+'Division')]
    assert len(stamps)==21
    for obj in stamps:
        mesh=obj.data
        assert len(mesh.vertices)==20
        h=sum(p.co.z for p in mesh.vertices)*50
        j=round((h-1278)/10)
        assert abs(h-(1278+10*j))<.001
        shape=outline(j)
        for k,vertex in enumerate(mesh.vertices):
            u,z=shape[k%10]
            vertex.co.x,vertex.co.z=.001*u,.001*z
        mesh.update()
    mark['divisions']=dict(name='Truncated lozenge',pitch_mm=10.,tip_mm=205.25,
        shoulders_mm=[200.9,203.8],height_mm=[3.8,4.2],front_mm=-292.91)
    return mark


def fit(scene):
    return form(scene,vessel.fit(scene))


def build(scene,state="field"):
    rec=vessel.build(scene,state)
    form(scene,rec['fitting'])
    return rec
