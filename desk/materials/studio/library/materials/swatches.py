"""Render and audit paired local swatches. Run from studio with run.ps1."""
import argparse
import json
from math import cos, radians, sin
from pathlib import Path
import subprocess

import bpy
import numpy as np
from mathutils import Vector

import studio
from library.environments import rig
from library.materials import stock

OUT = Path(__file__).resolve().parents[2] / ".work" / "stock-rig"
SPAN = 106
CENTER = (0, 0, 6)
CASES = {
    "parlour": {"environment.id": "parlour"},
    "platform": {"environment.id": "platform"},
    "right": {"environment.id": "parlour", "light.azimuthDeg": 18},
    "turn": {"environment.id": "parlour"},
    "clear": {"environment.id": "platform", "medium.density": 0},
    "bench": {"environment.id": "bench"},
    "print": {"environment.id": "bench", "presentation.style": "print"},
    "clean": {"environment.id": "bench", "materials.wear": 0},
    "stored": {"environment.id": "bench", "materials.wear": 1},
    "copper": {"materials.alloy": "copper", "materials.leather": "oxblood"},
    "nickel": {"materials.alloy": "nickel", "materials.leather": "forest"},
}


def brass(mats):
    """Broad face, rounded bead, a low crown and a stepped bevel."""
    def turn(radius, bottom, height, bevel):
        bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=radius, depth=height,
                                           location=(-SPAN/4, 0, bottom + height/2))
        part = bpy.context.object
        part.data.materials.append(mats["housing"])
        studio.soften(part, bevel, 6)
        part.modifiers.new("Flat face", "WEIGHTED_NORMAL").keep_sharp = True

    turn(20, 0, 5, 1.65)
    turn(18.9, 4.9, 1.25, 0.43)
    turn(17.7, 6.05, 0.68, 0.25)
    for radius, section in [(18.2, 0.31), (15.9, 0.33), (9.5, 0.57)]:
        bpy.ops.mesh.primitive_torus_add(major_segments=128, minor_segments=18,
                                       major_radius=radius, minor_radius=section,
                                       location=(-SPAN/4, 0, 6.2 if radius > 18 else 6.72))
        rim = bpy.context.object
        rim.data.materials.append(mats["housing"])
        for face in rim.data.polygons:
            face.use_smooth = True
    studio.ball("Crown", (-SPAN/4, 0, 6.43), (8.64, 8.64, 6.17), mats["housing"], 96)


def hide(mats, angle):
    """A 47 mm long strip cut from a 3.2 mm hide, bent over a cylindrical last."""
    verts, faces, slots = [], [], []
    radius, steps = 24, 84
    for i in range(steps + 1):
        a = (2 * i / steps - 1) * 0.98
        for r, y in ((radius,-15), (radius,15), (radius-3.2,15), (radius-3.2,-15)):
            verts.append((r * sin(a), y, r * cos(a) - (radius - 3.2) * cos(0.98)))
        if i:
            for j in range(4):
                p = (i - 1) * 4 + j
                q = (i - 1) * 4 + (j + 1) % 4
                faces.append((p, p + 4, q + 4, q))
                slots.append(int(j != 0))
    faces.extend([(0, 1, 2, 3), tuple(steps*4 + j for j in (3, 2, 1, 0))])
    strip = studio.mesh("Saddle", verts, faces, mats["leather"], True)
    strip.data.materials.append(mats["leatherEdge"])
    strip.data.polygons.foreach_set("material_index", slots + [1, 1])
    strip.location.x = SPAN/4
    strip.rotation_euler.z = radians(angle)
    studio.soften(strip, 0.43, 4)
    strip.modifiers.new("Rounded edge", "WEIGHTED_NORMAL").keep_sharp = True

def resolve():
    # Keep the JS defaults and inheritance rules as the sole source of truth.
    code = """
    const I = require('./library/scenes/engine.js')
    const rv = Object.fromEntries(Object.entries(JSON.parse(process.argv[1])).map(([k,p])=>{
      const r = I.resolve(I.create({'scene.yawDeg':0,'scene.tiltDeg':0,...p}))
      return [k, {values:r.values, environment:r.environment, materials:r.spec.materials}]
    }))
    console.log(JSON.stringify(rv))
    """
    raw = subprocess.check_output(["node", "-e", code, json.dumps(CASES)])
    return json.loads(raw)


def describe(obj):
    data = obj.data
    return {
        "name": obj.name, "positionMm": list(obj.location),
        "sizeMm": [data.size, data.size_y], "powerW": data.energy,
        "colorLinearRGB": list(data.temperature_color if data.use_temperature else data.color),
        "kelvin": data.temperature if data.use_temperature else None,
    }


def render(name, resolved, width, samples):
    from library.scenes.worker import expose
    values = resolved["values"]
    angle = 26 if name == "turn" else 0
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = stock.build(values)
    brass(mats)
    hide(mats, angle)
    floor = studio.mesh("Backdrop", [(-120,-90,0),(120,-90,0),(120,90,0),(-120,90,0)],
                        [(0,1,2,3)], mats["ground"])
    floor.visible_shadow = False
    lights = rig.build(values, CENTER, SPAN)
    camera = dict(spanMm=SPAN, centerMm=CENTER, tiltDeg=0, yawDeg=0, rollDeg=0)
    job = dict(camera=camera, seed=23, width=width, samples=samples, output=str(OUT / (name + ".png")))
    scene = bpy.context.scene
    expose(scene, job)
    assert scene.view_settings.exposure == np.float32(1.35)
    receipt = dict(resolved, turnDeg=angle, camera=camera, width=width, samples=samples,
                   seed=23, exposureEV=1.35, key=describe(lights["key"]),
                   fill=[describe(light) for light in lights["fills"]])
    (OUT / (name + ".json")).write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")

def pixels(name):
    image = bpy.data.images.load(str(OUT / (name + ".png")))
    image.colorspace_settings.name = "Non-Color"
    values = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(values)
    return values.reshape(image.size[1], image.size[0], 4)


def compare():
    window, warm, reverse = (pixels(n) for n in ("parlour", "platform", "right"))
    size = window.shape[1]
    result = bpy.data.images.new("Parlour and platform", width=size, height=size)
    result.colorspace_settings.name = "Non-Color"
    result.pixels.foreach_set(np.concatenate((warm, window)).ravel())
    result.filepath_raw = str(OUT / "swatches.png")
    result.file_format = "PNG"
    result.save()
    y, x = np.indices(window.shape[:2])
    dx = (x - size / 4) * SPAN / size
    dy = (y - size / 4) * SPAN / size
    crown = dx ** 2 + dy ** 2 < 8 ** 2
    offsets = []
    for frame in (window, reverse):
        brightness = frame[:, :, :3].mean(axis=-1)
        highlight = crown & (brightness >= np.percentile(brightness[crown], 94))
        offsets.append(float(dx[highlight].mean()))
    print("Crown highlights in mm", offsets)
    assert offsets[0] < -1 and offsets[1] > 1, "The reflection should track the key"
    assert np.abs(pixels("clear") - warm).mean() > 0.003, "Check the steam bank"
    # The grain should travel with the object. Undo the turn in the sample
    # coordinates, then compare local contrast inside the curved face.
    strip_x = x - size * 0.75
    strip_y = y - size * 0.25
    mask = (np.abs(strip_x) < size * 0.138) & (np.abs(strip_y) < size * 0.11)
    angle = radians(26)
    tx = np.rint(size * 0.75 + strip_x * cos(angle) - strip_y * sin(angle)).astype(int)
    ty = np.rint(size * 0.25 + strip_x * sin(angle) + strip_y * cos(angle)).astype(int)
    turn = pixels("turn")
    def detail(frame):
        gray = frame[:, :, :3].mean(axis=-1)
        return gray - 0.25 * sum(np.roll(gray, shift, axis)
                                 for shift in (-7, 7) for axis in (0, 1))
    original = detail(window)[mask]
    rotated = detail(turn)
    anchored = np.corrcoef(original, rotated[ty[mask], tx[mask]])[0, 1]
    stationary = np.corrcoef(original, rotated[mask])[0, 1]
    print(f"Turned leather detail correlation {anchored:.3f} in object space, {stationary:.3f} fixed")
    assert anchored > stationary + 0.1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Include bench, dye, alloy, wear and print plates")
    parser.add_argument("--compare", action="store_true", help="Read existing swatches and repeat checks")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    if not args.compare:
        fixtures = resolve()
        for case in list(CASES)[:None if args.full else 5]:
            print("Rendering", case)
            render(case, fixtures[case], 800, 9)
    compare()
