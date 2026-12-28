"""Short upward water flicks at the swept struts of the Tide Gate launch."""
from math import cos, sin
from random import Random

import bpy
from mathutils import Vector

from . import ferry as F, spring, tracery, turnwake


_PART = "Heel spray"
_NAME = F._PREFIX+_PART
_DOWN = Vector((0.,0.,-9.81))


def _flick(mesh,level,front,side,rand):
    """Shed a thin, torn fan from the trailing heel, then a few separate beads."""
    foot = turnwake._opening(front,side,level)
    root = Vector(foot)
    track = turnwake._track(foot,front,side)
    xy = track(.024)
    stream = Vector((xy[0]-root.x,xy[1]-root.y,0.)).normalized()
    rake = (Vector(F._runner(front,side,root.z+.10))-root).normalized()
    # Flow projected across the inclined strut supplies the upward component.
    # The upper lip turns through a larger angle than the bed of the sheet.
    lift = -stream.dot(rake)*rake
    across = Vector((0.,float(side),0.))
    scale = (2.52 if front else 2.69) if side<0 else (2.26 if front else 2.28)

    def jet(q):
        origin = root+stream*(.079-.022*q)+across*(.009+.044*q)
        origin.z = level(origin.x,origin.y)-.0035
        v = (stream+lift*(1.14+.72*q)+across*(.057+.117*q))*scale
        return origin,v

    def position(origin,v,t):
        return origin+v*t+_DOWN*(.5*t*t)

    # Unequal break-up ages give the free edge two narrow fingers. The
    # lower rim is partly transparent and the rolled upper lip is aerated.
    ages = (.68,.89,.73,.60,.92,.78,.62,.98,.85)
    jets = []
    for j,age in enumerate(ages):
        q = j/(len(ages)-1)
        origin,velocity = jet(q)
        velocity += across*(.077*sin(j*1.63)+rand(-.021,.021))
        jets.append((origin,velocity,age*.147*scale/2.6*rand(.94,1.06)))
    first = len(mesh.faces)
    rows = [[position(o,v,end*k/10) for o,v,end in jets] for k in range(11)]
    mesh.skin(rows,lambda i,j:"wet" if j<2 else "foam" if j<5 else "white",
              loop=False,caps=False)
    count = len(mesh.faces)-first
    apex = max(p.z-level(p.x,p.y) for row in rows for p in row)

    # Fragments continue on short trajectories tangent to the opening sheet.
    # Stagger the ages and drift so the beads separate from one another.
    flights = ((.49,.136),(.78,.147),(.86,.172),(1.04,.140),(1.07,.179),
               (.92,.158),(.68,.175)) if side<0 else ((.62,.128),(.94,.146),(1.06,.181),(.77,.190))
    for j,(q,age) in enumerate(flights):
        o,v = jet(q)
        v += across*rand(.035,.565)+Vector((0.,0.,rand(.015,.122)))
        t = age*(scale/2.6)*rand(.91,1.07)*(.91 if front else 1.)
        point = position(o,v,t)
        r = rand(.009,.015) if side<0 else rand(.008,.013)
        tracery._drop(mesh,point,v+_DOWN*t,r,rand(1.47,2.52),"white" if j!=1 else "foam")
    return dict(front=front,side=side,startFace=first,sheetFaces=count,beads=len(flights),
                faces=len(mesh.faces)-first,sheetHeight_m=round(apex,5),
                rootLocal_m=list(foot),streamLocal=list(stream),strutAxisLocal=list(rake))


def build(scene,water):
    """Add after tracery.build. Preserve the runner crests and both long traces."""
    if scene.objects.get(_NAME):
        raise ValueError("Restore the fitted foil spray before rebuilding it")
    wake = scene.objects[turnwake._OBJ]
    height,sample = spring._waterline(scene,water)
    c,s = cos(F._YAW),sin(F._YAW)
    def level(x,y):
        return height(F._ORIGIN[0]+c*x-s*y,F._ORIGIN[1]+s*x+c*y)
    mesh = F._Part()
    rand = Random(26088).uniform
    fans = [_flick(mesh,level,front,side,rand) for front in (False,True) for side in (-1,1)]
    palette = {key:wake.data.materials[F._PREFIX+name] for key,name in
               (("wet","Wash"),("foam","Aerated crests"),("white","Whitecap"))}
    col = wake.users_collection[0]
    faces = mesh.finish(_PART,col,palette)
    obj = col.objects[_NAME]
    obj["tideCircuit"] = wake.get("tideCircuit","Cabin")
    if wake.lightgroup:
        obj.lightgroup = wake.lightgroup
    return dict(faces=faces,vertices=len(mesh.vertices),water=sample,lights=0,
                fans=fans,beads=sum(f["beads"] for f in fans))


def restore(scene):
    """Detach just the four fans. The prior meshes and materials are shared."""
    obj = scene.objects.get(_NAME)
    if obj is None:
        return False
    mesh = obj.data
    bpy.data.objects.remove(obj,do_unlink=True)
    if not mesh.users:
        bpy.data.meshes.remove(mesh)
    return True
