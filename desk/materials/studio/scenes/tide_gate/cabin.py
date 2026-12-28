"""Two equal RGB budgets for the Tide Gate launch, after launch.replace.

The first increases the four cabin boxes. The second divides their budget
between the boxes and four hooded boarding lamps below the brass chine.
All geometry is in metres in the coordinate system of the original ferry.
"""
import bpy

from . import ferry as F, launch


_PORTS = "Boarding ports"
_NAME = F._PREFIX + _PORTS
_RAIL = (-.416, -.146, .122, .390)
_CHANNELS = ("Saloon opal", "Honey edge")
_STORED = "cabinStudyStartingStrengths"
_PITCH = .019
_DEPTH = .118
_AFT = .046
_DROP = .0155
_HALF = .086
_BLADE = .00125


def _inputs(mat):
    return launch._body(mat).inputs


def _boxes(car):
    return [car.data.materials[F._PREFIX+name] for name in _CHANNELS]


def _energy(obj):
    """Geometric source budget, counting one contribution per emitting face."""
    areas = [0.]*len(obj.data.materials)
    for face in obj.data.polygons:
        areas[face.material_index] += face.area
    total, rgb = 0., [0.,0.,0.]
    for area,mat in zip(areas,obj.data.materials):
        inp = _inputs(mat)
        strength = inp["Emission Strength"].default_value
        if not strength:
            continue
        total += area
        for i in range(3):
            rgb[i] += area*strength*inp["Emission Color"].default_value[i]
    return {"m2":total, "areaRGB":rgb, "areaY":sum(k*v for k,v in zip(launch._Y,rgb))}


def _position(x):
    # The rail rises as the hull narrows. Stay below its inset stars and
    # outside the flank even at the wider end of each canted fixture.
    samples = [F._waterlines(x+offset) for offset in (-.10,0.,.10)]
    y = -.643*max(w for w,_,_ in samples)-.013
    top = min(z-.70*d for _,z,d in samples)-.010
    return y,top-3*_PITCH


def _housing(part, x):
    y,z = _position(x)

    def extrusion(x0,x1,lo,hi,key,back=False):
        # Four uprights and the three shallow openings all lean aft.
        # The inboard end of the cast shoe is seated inside the keel.
        def strip(u):
            if back:
                return [(u,y+.0007,z+lo),(u,y+.118,z+lo),
                        (u,y+.118,z+hi),(u,y+.0007,z+hi)]
            return [(u-_AFT,y-_DEPTH,z+lo-_DROP),(u,y+.001,z+lo),
                    (u,y+.001,z+hi),(u-_AFT,y-_DEPTH,z+hi-_DROP)]
        part.skin([strip(x0),strip(x1)],key,smooth=False)

    lo, hi = x-_HALF, x+_HALF
    h = 3*_PITCH
    extrusion(lo-.007,hi+.007,-.003,h+.003,"blue",True)
    for a,b in ((lo-.007,lo),(hi,hi+.007)):
        extrusion(a,b,-.003,h+.003,"blue")
    for j in range(4):
        z0 = j*_PITCH
        extrusion(lo,hi,z0-_BLADE,z0+_BLADE,"bronze" if j in (0,3) else "dark")
    # Each polished lip belongs to the housing. The vanes and cheeks block
    # upward sightlines to the amber inserts without any ray-type shader.
    part.tube([(lo-_AFT,y-_DEPTH,z+h-_DROP),(hi-_AFT,y-_DEPTH,z+h-_DROP)],
              .0023,"brass",6)
    for j in range(3):
        a,b = z+j*_PITCH+_BLADE, z+(j+1)*_PITCH-_BLADE
        i = len(part.vertices)
        part.vertices.extend(((lo,y,a),(hi,y,a),(hi,y,b),(lo,y,b)))
        part.face((i,i+1,i+2,i+3),"opal",False)


def _ports(car, rgb):
    part = F._Part()
    for x in _RAIL:
        _housing(part,x)
    area = len(_RAIL)*3*(2*_HALF)*(_PITCH-2*_BLADE)
    peak = max(rgb)
    colour = tuple(v/peak for v in rgb) if peak else (1.,.352,.017)
    opal = launch._finish(_boxes(car)[0],"Boarding opal",colour,.31,strength=peak/area)
    palette = {"opal":opal}
    for key,name in (("dark","Blackened ribs"),("brass","Spun brass"),
                     ("blue","Keel blue"),("bronze","Smoked bronze")):
        palette[key] = car.data.materials[F._PREFIX+name]
    collection = car.users_collection[0]
    part.finish(_PORTS,collection,palette)
    obj = collection.objects[_NAME]
    obj["tideCircuit"] = "Cabin"
    if car.lightgroup:
        obj.lightgroup = car.lightgroup
    return obj


def build(scene, state="windows", *, gain=2.4):
    """Use once after launch.replace. Omit for the original or use restore."""
    if state not in ("windows","ports","control") or not 1. <= gain <= 4.:
        raise ValueError("Choose windows, ports or control, with gain from 1 to 4")
    car = scene.objects[launch._CAR]
    if _STORED in car or scene.objects.get(_NAME):
        raise ValueError("Restore the previous lighting trial before starting a new one")
    prior = _energy(car)
    lit = bool(prior["areaY"] and scene.get("tideCabin",True)
               and scene.get("tideMood","dawn") != "day")
    multiplier = 1. if state == "control" else gain
    kept = (2./3. if state == "ports" else 1.)*multiplier
    opal = None
    if state != "control":
        boxes = _boxes(car)
        original = [_inputs(m)["Emission Strength"].default_value for m in boxes]
        car[_STORED] = original
        for material,strength in zip(boxes,original):
            _inputs(material)["Emission Strength"].default_value = strength*kept if lit else 0.
        if state == "ports":
            opal = _ports(car,[v*(multiplier-kept) if lit else 0. for v in prior["areaRGB"]])
    saloon = _energy(car)
    ports = _energy(opal) if opal else {"m2":0., "areaRGB":[0.]*3, "areaY":0.}
    total = [a+b for a,b in zip(saloon["areaRGB"],ports["areaRGB"])]
    if lit:
        assert all(abs(v0*multiplier-v1)<1e-5 for v0,v1 in zip(prior["areaRGB"],total))
    else:
        assert not any(total)
    return dict(state=state,lit=lit,windowGain=kept,sourceGain=multiplier,
                before=prior,windows=saloon,ports=ports,totalAreaRGB=total,
                totalAreaY=saloon["areaY"]+ports["areaY"],
                circuit="Cabin",navigation="unchanged",lightObjects=0)


def restore(scene):
    """Recover the original boxes and remove just the optional boarding lights."""
    car = scene.objects[launch._CAR]
    if _STORED not in car:
        return False
    for m,s in zip(_boxes(car),car[_STORED]):
        _inputs(m)["Emission Strength"].default_value = s
    del car[_STORED]
    obj = scene.objects.get(_NAME)
    if obj:
        mesh = obj.data
        mat = mesh.materials[F._PREFIX+"Boarding opal"]
        bpy.data.objects.remove(obj,do_unlink=True)
        if not mesh.users:
            bpy.data.meshes.remove(mesh)
        if not mat.users:
            bpy.data.materials.remove(mat)
    return True
