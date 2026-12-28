"""Hooded, downward-facing opal boarding lights for the Tide Gate ferry.

Install instead of cabin.build, after launch.replace. Retain the cabin
circuit, navigation lamps and the previous 2.4x source budget.
"""

from math import cos, sin, sqrt, tau

import bpy

from . import cabin, ferry as F, launch


_PART = "Hooded boarding lights"
_NAME = F._PREFIX + _PART
_CENTRES = (-.414,-.066,.282)
_N = 32
_RX = .098
_RY = .036
_RISE = .014
_SOURCE = "Recessed boarding glass"
_LINING = "Oxidised lamp interior"


def _shell(p, x):
    # The broad shoe follows the upsweep of the chine, proud of the enamel.
    # Aft rake is shared by the glass, throat and metal rim.
    w,rail,depth = F._waterlines(x)
    y = -.602*w
    z = rail-.70*depth-.050

    def oval(rx,ry,centre,h,tilt=0.):
        ring = []
        for j in range(_N):
            angle = tau*j/_N
            offset = centre+ry*sin(angle)
            ring.append((x+rx*cos(angle)+.416*offset, y+offset, z+h-tilt*sin(angle)))
        return ring

    # Starting at the tilted opal lens, walk out to the deep open mouth and
    # then up the outside of the cowl. The lower edge has a real rounded
    # return. No horizontal blade spans the mouth.
    rings = [
        oval(_RX,_RY,-_RY,_RISE/2,_RISE/2),
        oval(.118,.100,-.046,.012),
        oval(.124,.120,-.051,.002),
        oval(.128,.124,-.051,.001),
        oval(.132,.128,-.051,.0035),
        oval(.133,.129,-.051,.009),
        oval(.130,.122,-.048,.020),
        oval(.125,.115,-.044,.023),
        oval(.115,.101,-.035,.030),
        oval(.083,.070,-.016,.040),
    ]
    finishes = ("lining","lining","lining","bronze","blue","blue","bronze","blue","blue")
    p.skin(rings,lambda i,j:finishes[i],smooth=False)
    p.skins[-2] = "opal"
    p.skins[-1] = "blue"
    # A short spigot beds the top of each casting inside the hull.
    p.tube([(x,y+.012,z+.025),(x+.024,y+.148,z+.026)],.014,"blue",10)
    for dx in (-.050,.050):
        p.bead((x+dx-.063,y-.156,z+.024),(.007,.007,.006),"brass",8)


def build(scene, *, gain=2.4):
    """Fit once to the upgraded observation car. No separate light objects."""
    if scene.objects.get(_NAME) or not 1.5 <= gain <= 4.:
        raise ValueError("Fit once and choose a source gain between 1.5 and 4")
    car = scene.objects[launch._CAR]
    kept = gain*(2./3.)
    original = cabin.build(scene,"windows",gain=kept)
    source = original["before"]
    lit = bool(original["lit"] and scene.get("tideCabin",True)
               and scene.get("tideMood","dawn") != "day")
    rgb = [v*(gain-kept) if lit else 0. for v in source["areaRGB"]]
    area = len(_CENTRES)*_N*.5*sin(tau/_N)*_RX*sqrt(_RY**2+(_RISE/2)**2)
    peak = max(rgb)
    tint = tuple(v/peak for v in rgb) if peak else (1.,.352,.017)
    lens = launch._finish(cabin._boxes(car)[0],_SOURCE,tint,.31,strength=peak/area)
    lining = launch._finish(car.data.materials[F._PREFIX+"Blackened ribs"],_LINING,
                            (.017,.012,.008),.61,.21)
    cabin._inputs(lining)["Coat Weight"].default_value = 0.
    palette = {"opal":lens, "lining":lining}
    for key, name in (("bronze","Smoked bronze"),("blue","Keel blue"),("brass","Spun brass")):
        palette[key] = car.data.materials[F._PREFIX+name]
    p = F._Part()
    for x in _CENTRES:
        _shell(p,x)
    group = car.users_collection[0]
    faces = p.finish(_PART,group,palette)
    obj = group.objects[_NAME]
    obj["tideCircuit"] = "Cabin"
    if car.lightgroup:
        obj.lightgroup = car.lightgroup
    ports = cabin._energy(obj)
    total = [a+b for a,b in zip(original["windows"]["areaRGB"],ports["areaRGB"])]
    assert all(abs(a*gain-b)<1e-5 for a,b in zip(source["areaRGB"],total))
    return dict(state="boarding", lit=lit, windowGain=kept, sourceGain=gain,
                before=source, windows=original["windows"], ports=ports,
                totalAreaRGB=total, totalAreaY=original["windows"]["areaY"]+ports["areaY"],
                circuit="Cabin",navigation="unchanged",lightObjects=0,faces=faces)


def restore(scene):
    """Remove only these fittings, then restore the original window strengths."""
    obj = scene.objects.get(_NAME)
    if obj is None:
        return False
    mesh = obj.data
    finishes = [mesh.materials[F._PREFIX+k] for k in (_SOURCE,_LINING)]
    bpy.data.objects.remove(obj,do_unlink=True)
    if mesh.users == 0:
        bpy.data.meshes.remove(mesh)
    for mat in finishes:
        if mat.users == 0:
            bpy.data.materials.remove(mat)
    return cabin.restore(scene)
