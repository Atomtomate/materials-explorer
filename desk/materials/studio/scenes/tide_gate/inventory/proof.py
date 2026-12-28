"""Short CPU-only bench crops of changed hardware. Never renders the harbour."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import time

import bpy
from mathutils import Vector

from cycles_device import configure
from .. import frame, port, vault
from ..joinery import Hull, collection
from ..paint import palette
from . import module

# Eye and target in the signal's (u, v, Z) coordinates, horizontal field in m.
VIEWS = {
    "valve": ((-.80, -1.14, 1.94), (-.383, -.134, 1.47), .597),
    "reader": ((-.383, -.976, 1.516), (-.263, -.333, 1.344), .424),
    "wheel": ((-.596, -.58, 2.12), (-.398, -.163, 1.614), .241),
    "pivots": ((1.24, -.77, 2.285), (.466, 0., 2.025), .302),
    "meridians": ((.23, -1.35, 2.57), (-.139, -.193, 2.358), .502),
    "staff": ((1.80, 2.26, 1.28), (2.12, 3.98, 1.18), .745),
    "scale": ((1.80, 2.26, 1.28), (2.12, 3.98, .672), .479),
    "cap": ((1.75, 2.23, .957), (2.12, 3.98, 1.424), .717),
    "buoys": ((6.18, 9.79, 1.53), (7.4, 12.4, .93), 2.74),
    "lantern": ((6.64, 10.76, 1.41), (7.4, 12.4, 1.18), 1.17),
    "stand": ((-.561, -1.361, 1.51), (-.093, -.21, 1.389), .435),
    "cleat": ((-.515, -.594, 1.276), (-.39, .349, .876), .487),
    "posts": ((-1.877, -.402, 1.451), (-2.32, .972, 1.157), .71),
}
CARRIERS = {"wheel": ["valve"], "scale": ["staff"], "cap": ["staff"],
            "lantern": ["buoys"], "pivots": ["pivots","meridians"],
            "meridians": ["pivots","meridians"], "posts": ["cleat"]}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bench(view, mood, width, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    device = configure(s, "CPU")
    r, c = s.render, s.cycles
    r.threads_mode, r.threads = "FIXED", 1
    r.resolution_x, r.resolution_y, r.resolution_percentage = width, width*3//4, 100
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
    c.samples, c.seed, c.use_adaptive_sampling = samples, 1827, False
    c.use_denoising, c.denoiser, c.denoising_use_gpu = True, "OPENIMAGEDENOISE", False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 12, 2, 4
    c.transmission_bounces, c.volume_bounces, c.sample_clamp_indirect = 10, 0, 36.
    s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"
    s["tideMood"] = mood
    s["tidePilot"] = s["tideStar"] = mood != "day"
    lighting = vault.build(s)
    m = palette()
    eye, aim, field = VIEWS[view]
    keys = CARRIERS.get(view, [view])
    if "buoys" in keys:
        for key in ("Near","Far","Beam"):
            s["tide"+key] = False
        s["tideBuoys"] = mood != "day"
        port.build(s, m, "control")
        # Isolate all three floats without mutating their glass or source.
        for obj in s.objects:
            if obj.name not in ("T0 · Mooring lights",lighting["source"]):
                obj.hide_render = True
        world = Vector
    elif "cleat" in keys:
        from .. import quay
        quay.build(s, m, "control")
        world = Vector
    elif "staff" in keys:
        col = collection(s, "Staff study")
        h = Hull(col, m, "Tide staff")
        port.rule(h)
        h.finish()
        world = Vector
    else:
        from ..glass import module as glass
        from ..signal import module as signal
        frame.build(s, m, "control")
        glass.build(s)
        signal.build(s)
        if "valve" in keys or "stand" in keys or "reader" in keys:
            from ..dust import module as dust
            from ..fluids import module as fluids
            dust.build(s, "control")
            fluids.build(s)
        def world(p):
            return frame.ORIGIN+p[0]*frame.U+p[1]*frame.V+p[2]*frame.Z
    lens = bpy.data.cameras.new("Tide • Detail")
    cam = bpy.data.objects.new(lens.name, lens)
    s.collection.objects.link(cam)
    s.camera = cam
    cam.location = world(eye)
    direction = world(aim)-cam.location
    cam.rotation_euler = direction.to_track_quat("-Z","Y").to_euler()
    lens.sensor_fit, lens.sensor_width, lens.lens = "HORIZONTAL", 36, 36*direction.length/field
    lens.clip_start, lens.clip_end = .01, 1000.
    return s, keys, dict(view=view, mood=mood, eye=list(cam.location), target=list(world(aim)),
                         field=field, lens=lens.lens, seed=c.seed, samples=c.samples,
                         size=[r.resolution_x,r.resolution_y], device=device,
                         threads=r.threads, version=bpy.app.version_string, light=lighting)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("view", choices=VIEWS)
    parser.add_argument("--mood", choices=vault.KEY, default="day")
    parser.add_argument("--width", type=int, default=416)
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument("--states", nargs="+", choices=("control", "field"),
                        default=["control", "field"])
    a = parser.parse_args()
    if not 96 <= a.width <= 768 or not 1 <= a.samples <= 32:
        parser.error("Use a small proof (96–768 px, 1–32 samples)")
    a.dest.mkdir(parents=True, exist_ok=True)
    prefix = a.view+"-"+a.mood
    files = {key:a.dest/(prefix+"-"+key+".png") for key in a.states}
    record = a.dest/(prefix+".json")
    if any(p.exists() for p in (record, *files.values())):
        raise FileExistsError("Use a fresh scratch name for this pair.")
    s, keys, data = bench(a.view, a.mood, a.width, a.samples)
    data["states"] = {}
    root = Path(__file__).resolve().parents[1]
    import sys
    for key, path in files.items():
        fit = module.build(s, key, keys)
        bpy.context.view_layer.update()
        assert s.cycles.device == "CPU" and s.render.threads == 1
        s.render.filepath = str(path.resolve())
        start = time.monotonic()
        if "FINISHED" not in bpy.ops.render.render(write_still=True):
            raise RuntimeError("Proof interrupted")
        data["states"][key] = dict(fit=fit, file=path.name, sha256=digest(path),
                                   seconds=round(time.monotonic()-start, 2))
    data["source"] = {p.relative_to(root).as_posix():digest(p)
                      for pkg in list(sys.modules.values()) if getattr(pkg, "__file__", None)
                      for p in (Path(pkg.__file__).resolve(),) if root in p.parents and p.suffix==".py"}
    record.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
