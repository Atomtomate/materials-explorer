"""Visual placement check only. Use T0's actual dawn vault with the bank alone."""
import argparse
import json
from pathlib import Path

import bpy
import cycles_device
from mathutils import Vector
from concepts.transport.bench.run import prepare, compositor, digest
from .. import paint, vault
from . import module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    dest = parser.parse_args().dest.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    if any(dest.glob("context.*")):
        raise FileExistsError("Use a fresh destination")
    s = prepare(768, 32)
    device = cycles_device.configure(s)
    s["tideMood"] = "dawn"
    s.render.resolution_y, s.cycles.volume_bounces = 216, 4
    cam = bpy.data.cameras.new("Study")
    cam.sensor_fit, cam.sensor_width, cam.lens = "HORIZONTAL", 36, 32
    cam.shift_y, cam.clip_end = .140625, 1200
    s.camera = bpy.data.objects.new(cam.name, cam)
    s.collection.objects.link(s.camera)
    s.camera.location = (0, -3.4, 1.64)
    s.camera.rotation_euler = Vector((0, 1, .012)).to_track_quat("-Z", "Y").to_euler()
    key = vault.build(s)
    bank = module.build(s)
    assert len(bpy.data.lights) == 1
    compositor(s, dest, "context")
    s.render.filepath = str(dest / "context.png")
    sources = [Path(p) for p in (module.__file__, __file__, paint.__file__, vault.__file__)]
    record = dict(component=bank, key=key, device=device, version=bpy.app.version_string,
                  size=[s.render.resolution_x,s.render.resolution_y], samples=s.cycles.samples,
                  seed=s.cycles.seed, volumeBounces=s.cycles.volume_bounces,
                  source={p.name:digest(p) for p in sources})
    if "FINISHED" not in bpy.ops.render.render(write_still=True):
        raise RuntimeError("Render cancelled")
    record["files"] = {p.name:digest(p) for p in (dest/"context.png",dest/"context.exr")}
    (dest/"context.json").write_text(json.dumps(record, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
