"""An opt-in fitting for an assembled Tide Gate scene. No import-time edits.

Call build(scene, 'field') after expose.assemble, and 'control' to restore the
same meshes. All changes are local to the selected carriers. No new lights.
"""
from .armillary import meridians, seats
from .buoy import fitting as buoy
from .landing import landing
from .metal import Casting, stock
from .pedestal import pedestal
from .reader import reader
from .staff import staff
from .valve import valve

CARRIERS = {
    "pivots": ("Polar mounts", seats),
    "meridians": ("Meridians", meridians),
    "valve": ("Hydraulic lines", valve),
    "staff": ("Tide staff", staff),
    "buoys": ("Mooring lights", buoy.draw),
    "stand": ("Enamel stand", pedestal),
    "cleat": ("Fenders", landing),
    "reader": ("Oil reader", reader),
}
ORIGINAL, STUDY = "tideOriginalMesh", "tideStudyMesh"


def build(scene, state="field", only=None):
    if state not in ("control", "field"):
        raise ValueError("Choose field or control")
    keys = tuple(CARRIERS) if only is None else tuple(only)
    if not keys or len(set(keys)) != len(keys) or set(keys)-CARRIERS.keys():
        raise ValueError("Select distinct carriers from " + ", ".join(CARRIERS))
    objects = {}
    for key in keys:
        title, _ = CARRIERS[key]
        obj = scene.objects.get("T0 · " + title)
        if obj is None or obj.type != "MESH":
            raise ValueError("Missing Tide Gate carrier " + title)
        if ORIGINAL in obj and obj.data not in (obj[ORIGINAL], obj[STUDY]):
            raise ValueError("Carrier changed outside this study " + title)
        objects[key] = obj

    # Prepare the complete selection before making any change to a carrier.
    replacements = {}
    if state == "field":
        mats = stock()
        for key, obj in objects.items():
            if STUDY not in obj:
                title, draw = CARRIERS[key]
                fitting = Casting(mats, title)
                draw(fitting)
                replacements[key] = fitting.commit()
    receipt = {}
    for key, obj in objects.items():
        if key in replacements:
            obj[ORIGINAL], obj[STUDY] = obj.data, replacements[key]
        base = obj.get(ORIGINAL, obj.data)
        if ORIGINAL in obj:
            obj.data = obj[STUDY] if state == "field" else base
        receipt[key] = dict(object=obj.name, originalFaces=len(base.polygons),
                            faces=len(obj.data.polygons), vertices=len(obj.data.vertices))
    return dict(state=state, carriers=receipt)
