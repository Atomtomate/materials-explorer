"""An optional lateral berth for the assembled Tide Gate launch.

Apply after launch, turnwake, tracery and the optional foil spray. Move the
rigid parts horizontally. Recast each active water contact at the new berth.
"""
from math import cos,degrees,isfinite,sin
from random import Random

import bpy
from mathutils import Vector

from . import ferry as F, foils, launch, spindrift, spring, tracery, turnwake


_CARRIER = F._PREFIX+"Enamel and gold"
_WAS = "tidePreviousBerth"
_DATA = "tidePreviousContact"
_RUNNERS = tuple((front,side) for front in (False,True) for side in (-1,1))
_FINISHES = {"wet":"Wash","water":"Wash","white":"Whitecap","ice":"Whitecap",
             "froth":"Aerated crests","foam":"Aerated crests","spray":"Spindrift"}


def _mesh(source,part):
    """Use the same material slots even if a flight ended a sample earlier."""
    slots = {key:source.materials.find(F._PREFIX+_FINISHES[key]) for key in set(part.skins)}
    if min(slots.values())<0:
        raise ValueError("Missing surface on the active wake")
    m = bpy.data.meshes.new(source.name+" · Outboard")
    m.from_pydata(part.vertices,[],part.faces)
    for material in source.materials:
        m.materials.append(material)
    m.polygons.foreach_set("material_index",[slots[key] for key in part.skins])
    m.polygons.foreach_set("use_smooth",part.smooth)
    m.update()
    return m


def _lips(source,old,new,roots):
    """Keep the original runner lips' cuts and follow each local surface."""
    shifts = {}
    for key in _RUNNERS:
        before = Vector(turnwake._opening(*key,old))
        shifts[key] = before,Vector(roots[key])-before
    m = source.copy()
    m.name = source.name+" · Outboard"
    # The detached tips are six-vertex flecks. Translate each as one piece
    # at its parent rib. All remaining vertices lie on the turning sheets.
    beads = sorted({v for f in source.polygons if len(f.vertices)==3 for v in f.vertices})
    assert len(beads)%6==0
    active = set(beads)
    def leg(p):
        return shifts[p.x>0,1 if p.y>0 else -1]
    for v in m.vertices:
        if v.index in active:
            continue
        p = v.co
        _,delta = leg(p)
        x,y = p.x+delta.x,p.y+delta.y
        v.co = (x,y,p.z+new(x,y)-old(p.x,p.y))
    for j in range(0,len(beads),6):
        group = [m.vertices[i] for i in beads[j:j+6]]
        p = sum((v.co for v in group),Vector())/6
        before,delta = leg(p)
        # launch._contacts offsets each fleck 13 mm across the rib.
        x,y = p.x,p.y-(.013 if p.y>before.y else -.013)
        dz = new(x+delta.x,y+delta.y)-old(x,y)
        for v in group:
            v.co += Vector((delta.x,delta.y,dz))
    m.update()
    return m


def build(scene,water,*,dx=0.,dy=0.):
    """Apply once. Distances are world metres right and out into the inlet."""
    if not isfinite(dx) or not isfinite(dy):
        raise ValueError("Expected finite berth coordinates")
    owner = scene.objects[_CARRIER]
    if _WAS in owner:
        raise ValueError("Restore the fitted berth before fitting a second one")
    if dx==0 and dy==0:
        return dict(active=False,dx_m=0.,dy_m=0.,centre_m=list(F._ORIGIN))
    group = owner.users_collection[0]
    craft = [o for o in group.objects if o.type=="MESH" and o.name.startswith(F._PREFIX)]
    collar = scene.objects[F._PREFIX+launch._CONTACT]
    turn = scene.objects[turnwake._OBJ]
    tips = scene.objects.get(foils._NAME)
    if turn.hide_render or not scene.objects[turnwake._BASE].hide_render:
        raise ValueError("Apply outboard to the visible breaking turn")
    height,water_info = spring._waterline(scene,water)
    initial = spindrift.tide(water)
    c,s = cos(F._YAW),sin(F._YAW)
    ox,oy,oz = F._ORIGIN
    def world(x,y):
        return ox+dx+c*x-s*y,oy+dy+s*x+c*y
    def old(x,y):
        return initial(ox+c*x-s*y,oy+s*x+c*y)
    def level(x,y):
        return height(*world(x,y))
    fine = tracery._EARLIER in turn
    if fine:
        wash,feet,detail = tracery._foam(level)
    else:
        wash,detail,feet = turnwake._turn(level)
    roots = dict(zip(_RUNNERS,feet))
    fans = []
    if tips is not None:
        spray = F._Part()
        rand = Random(26088).uniform
        fans = [foils._flick(spray,level,*key,rand) for key in _RUNNERS]
    # Prepare the three replaceable meshes before moving a single object.
    # Keep the old alternatives' mesh data intact for restoration.
    replacements = {}
    try:
        replacements[collar] = _lips(collar.data,old,level,roots)
        replacements[turn] = _mesh(turn.data,wash)
        if tips is not None:
            replacements[tips] = _mesh(tips.data,spray)
        for obj in craft:
            obj[_WAS] = tuple(obj.location)
            if obj in replacements:
                obj[_DATA] = obj.data
                obj.data = replacements[obj]
            obj.location.x += dx
            obj.location.y += dy
    except Exception:
        for obj in craft:
            if _WAS in obj:
                obj.location = obj[_WAS]
                del obj[_WAS]
            if _DATA in obj:
                obj.data = obj[_DATA]
                del obj[_DATA]
        for m in replacements.values():
            if not m.users:
                bpy.data.meshes.remove(m)
        raise
    return dict(active=True,dx_m=dx,dy_m=dy,centre_m=[ox+dx,oy+dy,oz],yaw_deg=degrees(F._YAW),
                objects=len(craft),water=water_info,lights=0,
                roots_m=[[*world(x,y),z] for x,y,z in feet],
                contacts=len(roots),wake="tracery" if fine else "turnwake",
                wakeFaces=len(wash.faces),wakeDetail=detail,fans=fans)


def restore(scene):
    """Reinstate the original berth before removing any earlier fitting."""
    owner = scene.objects.get(_CARRIER)
    if owner is None or _WAS not in owner:
        return False
    for obj in owner.users_collection[0].objects:
        if _WAS not in obj:
            continue
        obj.location = obj[_WAS]
        del obj[_WAS]
        if _DATA in obj:
            mesh = obj.data
            obj.data = obj[_DATA]
            del obj[_DATA]
            if not mesh.users:
                bpy.data.meshes.remove(mesh)
    return True
