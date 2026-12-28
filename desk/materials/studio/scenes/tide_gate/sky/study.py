"""Isolated Cycles tests. From Studio, launch through cycles_device. See README."""
import argparse
import json
from math import cos, radians, sin
from pathlib import Path
import time

import bpy
import cycles_device
from mathutils import Vector
from concepts.transport.bench.run import prepare, compositor, digest
from . import module

CLOSURE = (187, 395, 65, 30, 26, 22)
# Each series uses a fixed gate. The meter series removes indirect paths and sky.
TESTS = {
    # state, volume bounce limit
    "clear": ("control", 4),
    "single": ("field", 0),
    "unshadowed": ("field", 0),
    "two": ("field", 2),
    "open": ("field", 4),
    "eight": ("field", 8),
    "closed": ("field", 4),
    "across": ("field", 4),
    "meter-clear": ("control", 0),
    "meter-open": ("field", 0),
    "meter-closed": ("field", 0),
}


def link(scene, data, at):
    obj = bpy.data.objects.new(data.name, data)
    scene.collection.objects.link(obj)
    obj.location = at
    return obj


def rig(s, tag):
    meter = tag.startswith("meter-")
    cam = bpy.data.cameras.new("Study")
    cam.clip_end = 1200
    cam.sensor_fit, cam.sensor_width, cam.lens = "HORIZONTAL", 36, 32
    if meter:
        # White Lambertian receiver in the horizontal plane of the water.
        cam.type, cam.ortho_scale = "ORTHO", 192
        s.camera = link(s, cam, (0, 20, 6))
        mesh = bpy.data.meshes.new("Meter")
        mesh.from_pydata([(-100,-100,0),(100,-100,0),(100,100,0),(-100,100,0)], [], [(0,1,2,3)])
        mat = bpy.data.materials.new("Unit reflectance")
        mat.use_nodes = True
        tree = mat.node_tree
        bsdf = tree.nodes.new("ShaderNodeBsdfDiffuse")
        bsdf.inputs["Color"].default_value = (1, 1, 1, 1)
        bsdf.inputs["Roughness"].default_value = 0
        tree.links.new(bsdf.outputs[0], tree.nodes.get("Material Output").inputs["Surface"])
        mesh.materials.append(mat)
        link(s, mesh, (0, 0, 0))
        s.cycles.max_bounces = 0
        fill = (0, 0, 0)
    else:
        # Exact slice of the common 16:9 projection, with empty space trimmed.
        cam.shift_y = .140625
        s.camera = link(s, cam, (36 if tag == "across" else 0, -3.4, 1.64))
        s.camera.rotation_euler = Vector((0, 1, .012)).to_track_quat("-Z", "Y").to_euler()
        fill = (.17, .30, .56)
    # In 5.2 a World may already have a Background shader. Setting world.color
    # alone can leave a neutral 0.05 in Combined instead of the specified sky.
    s.world.use_nodes = True
    tree = s.world.node_tree
    tree.nodes.clear()
    bg = tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*fill, 1)
    bg.inputs["Strength"].default_value = 1
    tree.links.new(bg.outputs[0], tree.nodes.new("ShaderNodeOutputWorld").inputs["Surface"])
    light = bpy.data.lights.new("Dawn", "SUN")
    light.angle, light.energy, light.color = radians(.65), 4.8, (1, .68, .385)
    # Nonphysical diagnostic confined to this bench. Leave sky paths alone.
    light.use_shadow = tag != "unshadowed"
    a, e = radians(25), radians(8.2)
    d = Vector((sin(a)*cos(e), cos(a)*cos(e), sin(e)))
    link(s, light, (0, 0, 0)).rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    state, s.cycles.volume_bounces = TESTS[tag]
    info = module.build(s, state)
    if tag in ("closed", "meter-closed"):
        group = bpy.data.collections["sky • Broken bank"]
        module._billow(group, group.objects[0].data, "Over the gap", CLOSURE)
        info["closure"] = CLOSURE
    info["sunShadows"] = light.use_shadow
    info["world"] = fill
    return info


def render(args, tag, pinned):
    dest = args.dest
    png, raw, meta = [dest/(tag + ext) for ext in (".png", ".exr", ".json")]
    if not args.replace and any(p.exists() for p in (png, raw, meta)):
        raise FileExistsError(f"Existing files for {tag}. Use a fresh directory or --replace")
    s = prepare(args.width, args.samples)
    device = cycles_device.configure(s, pinned["backend"] if pinned else None)
    if pinned and device != pinned:
        raise RuntimeError("Device changed mid-series")
    s.render.resolution_y = args.width // 4
    if not tag.startswith("meter-"):
        s.render.resolution_y = args.width * 9 // 32
    s.cycles.seed = args.seed
    info = rig(s, tag)
    compositor(s, dest, tag)
    s.render.filepath = str(png)
    source = {p.name: digest(p) for p in (Path(module.__file__), Path(__file__))}
    # configure() installs the queue's render_pre callback before ours.
    marks = []
    def mark(*_):
        marks.append(time.perf_counter())
    handlers = bpy.app.handlers
    handlers.render_pre.append(mark)
    handlers.render_post.append(mark)
    start = time.perf_counter()
    try:
        if "FINISHED" not in bpy.ops.render.render(write_still=True):
            raise RuntimeError("Render cancelled")
    finally:
        handlers.render_pre.remove(mark)
        handlers.render_post.remove(mark)
    assert len(marks) == 2
    record = dict(tag=tag, component=info, version=bpy.app.version_string, device=device,
                  size=[s.render.resolution_x, s.render.resolution_y], samples=s.cycles.samples,
                  seed=s.cycles.seed, volumeBounces=s.cycles.volume_bounces, biased=s.cycles.volume_biased,
                  startDelay=round(marks[0]-start, 3), renderSeconds=round(marks[1]-marks[0], 3),
                  source=source, files={p.name:digest(p) for p in (raw, png)})
    meta.write_text(json.dumps(record, indent=2)+"\n", encoding="utf-8")
    print("METER", tag, record["renderSeconds"], "seconds excluding queue", flush=True)
    return device


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("tags", nargs="+", choices=list(TESTS))
    parser.add_argument("--width", type=int, default=768)
    parser.add_argument("--samples", type=int, default=64)
    parser.add_argument("--seed", type=int, default=173)
    parser.add_argument("--replace", action="store_true")
    args = parser.parse_args()
    args.dest = args.dest.resolve()
    if args.width % 32 or args.width < 128 or args.samples < 1:
        parser.error("Choose a multiple of 32 at least 128 px wide and a positive sample count")
    args.dest.mkdir(exist_ok=True, parents=True)
    pinned = None
    for tag in args.tags:
        pinned = render(args, tag, pinned)


if __name__ == "__main__":
    main()
