"""Two positions of the same area light above the window workbench.

All lengths use the drawing's millimetres. Y is vertical, +Z faces the viewer.
The card calibration is independent of the subject and the viewing camera.
"""
from math import atan2, degrees, hypot, sqrt

import bpy
from mathutils import Vector

from library.environments.rig import _area


TARGET = (0, -6, 0)
# Equal distance and height. Both luminous faces clear the sash and shelf.
KEYS = {"left": (-84, 105, -115), "right": (84, 105, -115)}
SIZE = (51.5, 33.5)
KELVIN = 5100
WATTS = 138300
AMBIENT = (.115, .142, .185)
STRENGTH = .34
# Rectangular fills at fixed positions. Their size is independent of framing.
FILLS = (
    ("Sash", (-70, 66, 60), (60, 78), 9450, 7800),
    ("Warm return", (85, 60, 113), (68, 86), 13400, 3590),
    ("Strip", (5, 177, -74), (89, 15), 12700, 6400),
)

# Scene-linear card readings. Recheck with library.trial.bench_meter.
# rawY uses nominal power, fillY mutes the key. Y and rgb include the gain.
# directY is a separate zero-bounce pass. bounceY estimates the remainder.
METER = {
    "left": {"gain": 1., "rawY": .07073625, "fillY": .02370563,
             "Y": .07073625, "rgb": [.08079190, .06860924, .06219612],
             "directY": .06989953, "bounceY": .00083672},
    "right": {"gain": .99874495, "rawY": .07079535, "fillY": .02370563,
              "Y": .07073644, "rgb": [.08080873, .06860525, .06218872],
              "directY": .06983867, "bounceY": .00089777},
}


def _lamp(name, xyz, size, power, temperature):
    ray = Vector(xyz) - Vector(TARGET)
    obj = _area(name, Vector(TARGET), ray.length, ray.normalized(), *size,
                power / ray.length_squared, kelvin=temperature)
    # Keep the entered energy exact to Blender precision.
    obj.location = xyz
    obj.data.energy = power
    return obj


def _setup(light, gain):
    """Build a clean lighting stage. Calibration can mute the key alone."""
    if light not in KEYS:
        raise ValueError("Choose left or right for the bench key.")
    world = bpy.data.worlds.new("Bench · sky")
    world.use_nodes = True
    sky = world.node_tree.nodes["Background"]
    sky.inputs["Color"].default_value = (*AMBIENT, 1)
    sky.inputs["Strength"].default_value = STRENGTH
    bpy.context.scene.world = world
    key = _lamp("Bench · key", KEYS[light], SIZE, WATTS * gain, KELVIN)
    fills = [_lamp("Bench · " + name, xyz, size, watts, kelvin)
             for name, xyz, size, watts, kelvin in FILLS]
    bpy.context.view_layer.update()
    return key, fills


def _source(obj):
    xyz = list(obj.location)
    x, y, z = (p - q for p, q in zip(xyz, TARGET))
    length = sqrt(x*x + y*y + z*z)
    return {
        "name": obj.name, "positionMm": xyz, "targetMm": list(TARGET),
        "direction": [v/length for v in (x, y, z)],
        "azimuthDeg": degrees(atan2(x, -z)), "elevationDeg": degrees(atan2(y, hypot(x, z))),
        "shape": obj.data.shape, "sizeMm": [obj.data.size, obj.data.size_y],
        "powerW": obj.data.energy,
        "kelvin": obj.data.temperature,
    }


def build(values, light):
    """Add the calibrated world and lights after window.build(values)."""
    if values["scene.host"] != "cuff" or light not in METER:
        raise ValueError("The bench comparison needs the cuff and a left or right key.")
    reading = METER[light]
    key, fills = _setup(light, reading["gain"])
    return {
        "id": light, **_source(key), "nominalPowerW": WATTS, "gain": reading["gain"],
        "axes": "Y up, +Z viewer. Direction from target to source. Azimuth from -Z toward +X.",
        "powerUnits": "Blender area light energy in W at 1 scene unit per mm.",
        "exposureEV": 1.35,
        "fillLights": [_source(obj) for obj in fills],
        "ambient": {"linearRGB": list(AMBIENT), "strength": STRENGTH},
        "reflectors": ["Oak bench", "Lime plaster", "Glazed sash"],
        "greyCard": {**reading, "rgb": reading["rgb"][:],
                     "method": "Lambert card replacing cuff, central 48 of 64 px, linear Rec.709 Y.",
                     "albedo": .18, "centerMm": list(TARGET),
                     "normal": [0, 1, 0], "sizeMm": [32, 32], "samples": 96, "seed": 23},
    }
