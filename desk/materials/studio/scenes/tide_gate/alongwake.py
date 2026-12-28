"""Passive air-water finishes for the fresh part of the four crossing wakes."""
from collections import Counter
from math import hypot

import bpy
from mathutils import Vector

from . import ferry as F, foils, launch, turnwake


_EARLIER = "tideEarlierSpume"
_PARTS = (foils._NAME,F._PREFIX+launch._CONTACT,turnwake._OBJ)
# Colour, roughness, clear-water share inside the dielectric, diffuse
# transmission outside it. The remainder is light returned by bubbles.
_FROTH = {
    "heart":("Entrained air",(.977,.993,1.),.212,.016,.093),
    "film":("Broken water film",(.965,.989,1.),.46,.27,.39),
    "bead":("Beaded spume",(.989,.997,1.),.176,.066,.136),
    "veil":("Shedding bubbles",(.997,.993,1.),.465,.224,.563),
}


def _finish(label,colour,rough,clear,scatter):
    mat = bpy.data.materials.new(F._PREFIX+label)
    mat.diffuse_color = (*colour,1.)
    if mat.node_tree is None:
        mat.use_nodes = True
    tree = mat.node_tree
    make,link = tree.nodes.new,tree.links.new
    body = tree.nodes.get("Principled BSDF")
    body.location = (-305,10)
    body.inputs["Base Color"].default_value = (*colour,1.)
    body.inputs["Roughness"].default_value = rough
    body.inputs["IOR"].default_value = 1.333
    body.inputs["Transmission Weight"].default_value = clear
    air = make("ShaderNodeBsdfTranslucent")
    air.location = (-305,310)
    air.inputs["Color"].default_value = (*colour,1.)
    mix = make("ShaderNodeMixShader")
    mix.location = (35,120)
    mix.inputs[0].default_value = scatter
    link(body.outputs[0],mix.inputs[1])
    link(air.outputs[0],mix.inputs[2])
    output = tree.nodes.get("Material Output")
    output.location = (275,120)
    link(mix.outputs[0],output.inputs["Surface"])
    return mat


def _age(local,tracks):
    """Local radius, signed run, cross-flow distance and parent spray height."""
    def from_root(row):
        p,u,h = row
        q = local-p
        d = q.dot(u)
        across = abs(q.x*u.y-q.y*u.x)
        return hypot(d,across),d,across,h
    return min(from_root(row) for row in tracks)


def _choices(obj,tracks):
    """Follow intact groups of eight triangular faces on each tiny droplet."""
    source = obj.data
    names = [m.name.removeprefix(F._PREFIX) for m in source.materials]
    result = {}
    j = 0
    while j<len(source.polygons):
        face = source.polygons[j]
        original = names[face.material_index]
        if len(face.vertices)==3:
            drops = [source.polygons[k] for k in range(j,j+8)]
            verts = {v for f in drops for v in f.vertices}
            assert len(verts)==6 and all(len(f.vertices)==3 for f in drops)
            centre = sum((source.vertices[k].co for k in verts),Vector())/6
            r,d,b,h = _age(centre,tracks)
            if d>=-.006 and r<=.93 and original!="Spindrift":
                result.update((f.index,"bead" if h>.145 else "veil") for f in drops)
            j += 8
            continue
        r,d,b,h = _age(face.center,tracks)
        j += 1
        if d<-.012 or original=="Wash":
            continue
        if obj.name==foils._NAME:
            result[face.index] = "film"
        elif obj.name==turnwake._OBJ:
            if r>=1.12 or b>=.315:
                continue
            # The lower, narrower plumes carry less air than the high heels.
            if original=="Whitecap":
                if h<=.145:
                    result[face.index] = "veil"
                elif r<.82-.38*b:
                    result[face.index] = "heart"
                elif abs(face.normal.z)>.24:
                    result[face.index] = "film"
            elif original=="Aerated crests" and r<.68 and h>.145:
                result[face.index] = "heart"
        elif original in ("Aerated crests","Foam troughs") and r<.61:
            result[face.index] = "heart" if original=="Aerated crests" else "film"
    return result


def build(scene,placement):
    """Fit once after outboard.build with its four-fan receipt."""
    targets = [scene.objects[name] for name in _PARTS]
    if any(_EARLIER in obj or obj.hide_render or obj.data.users!=1 for obj in targets):
        raise ValueError("Fit once to a visible crossing")
    if not placement.get("active") or len(placement.get("fans",()))!=4:
        raise ValueError("Pass the fitted four-foil outboard receipt")
    if any((obj.location-Vector(placement["centre_m"])).length>1e-5 for obj in targets):
        raise ValueError("Wrong launch placement")
    tracks = [(Vector(f["rootLocal_m"]),Vector(f["streamLocal"]),f["sheetHeight_m"])
              for f in placement["fans"]]
    selections = [(obj,_choices(obj,tracks)) for obj in targets]
    used = {role for _,changes in selections for role in changes.values()}
    palette = {k:_finish(*recipe) for k,recipe in _FROTH.items() if k in used}
    try:
        for obj,changes in selections:
            mesh = obj.data
            slots = {}
            # Store only the index buffer. There is still just one mesh for
            # each assembly, with its linked materials, UVs and vertex IDs.
            obj[_EARLIER] = dict(slots=len(mesh.materials),added=0,
                                 indices=[f.material_index for f in mesh.polygons])
            for role,material in palette.items():
                if role in changes.values():
                    slots[role] = len(mesh.materials)
                    mesh.materials.append(material)
                    obj[_EARLIER]["added"] += 1
            for i,role in changes.items():
                mesh.polygons[i].material_index = slots[role]
            mesh.update()
    except Exception:
        restore(scene)
        raise
    return dict(lights=0,geometry=0,faces={o.name:dict(Counter(p.values())) for o,p in selections},
                finishes=[m.name for m in palette.values()])


def restore(scene):
    """Restore before removing the outboard placement."""
    fitted = []
    for name in _PARTS:
        obj = scene.objects.get(name)
        if obj and _EARLIER in obj:
            mesh = obj.data
            old = obj[_EARLIER]
            mesh.polygons.foreach_set("material_index",list(old["indices"]))
            for i in reversed(range(old["slots"],old["slots"]+old["added"])):
                fitted.append(mesh.materials.pop(index=i))
            mesh.update()
            del obj[_EARLIER]
    for mat in set(fitted):
        if not mat.users:
            bpy.data.materials.remove(mat)
    return bool(fitted)
