r"""Extract the panel and lamp in their separate local frames.

From Studio: .\run.ps1 library/station/extract.py [--only lamp|panel] [--check]
The browser decodes each batch with the existing instrument mesh codec.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import bpy
import numpy as np

import studio
from library.mechanism.extract_hosts import DECODER_SCALE, FLOOR_SCALE, RUNTIME, batches, corners
from library.station import lamp

HERE = Path(__file__).resolve().parent


def geometry(kind):
    studio.start("new")
    if kind == "lamp":
        spec, component, name = lamp.SPEC, lamp.SPEC["id"], "lamp"
    else:
        from library.station import panel
        spec, component, name = panel.HOST, panel.HOST["component"], "station"
    slots = [s["id"] for s in spec["slots"]]
    materials = {s: bpy.data.materials.new("bound." + s) for s in slots}
    by_name = {m.name: slot for slot, m in materials.items()}
    if kind == "lamp":
        root = lamp.build({"lamp.lens": "amber", "lamp.power": 0}, materials)
    else:
        root = panel.build(materials)
    objects = sorted((o for o in root.children_recursive if o.type in {"MESH", "FONT"}), key=lambda o: o.name)
    for obj in objects:
        if obj.type == "FONT":
            obj.data.resolution_u = min(4, obj.data.resolution_u)
        for mod in obj.modifiers:
            if mod.type == "BEVEL":
                mod.segments = 1
    graph = bpy.context.evaluated_depsgraph_get()
    groups = defaultdict(list)
    scales = {s: FLOOR_SCALE if s == "ground" else 800 if kind == "lamp" else 384 for s in slots}
    origin = (0, 0, 0)
    for obj in objects:
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        try:
            slot = by_name[obj.active_material.name]
            for material, records in corners(mesh, evaluated.matrix_world, scales[slot], origin):
                assert slot == by_name[material.name]
                groups[slot].append(records)
        finally:
            evaluated.to_mesh_clear()
    assert set(groups) == set(slots)
    pieces, ranges = [], {}
    for slot in slots:
        values = np.concatenate(groups[slot])
        xyz = values[:, :3] / scales[slot]
        ranges[slot] = (xyz.min(0), xyz.max(0))
        pieces.extend(batches(slot, values, scales[slot], origin))

    def bounds(include_ground):
        pairs = [pair for slot, pair in ranges.items() if include_ground or slot != "ground"]
        return {"min": np.min(pairs, (0, 1)).tolist(), "max": np.max(pairs, (0, 1)).tolist()}

    return {"id": name, "component": component, "units": "mm", "boundsMm": bounds(True),
            "bodyBoundsMm": bounds(False), "slots": slots, "decorations": {}, "pieces": pieces}


def write(kind, check):
    data = geometry(kind)
    packed = json.dumps(data, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
    text = RUNTIME.strip().replace("library/scenes/hosts.py by mechanism/extract_hosts.py",
                                   f"library/station/{kind}.py by station/extract.py")
    text = text.replace("require('./mesh.js')", "require('../mechanism/mesh.js')")
    text = text.replace("__DECODER_SCALE__", str(DECODER_SCALE)).replace("__PACK__", packed)
    output = (text + "\n").encode("ascii")
    dest = HERE / (kind + "-mesh.js")
    if check:
        if output != dest.read_bytes():
            raise SystemExit(dest.name + " differs from the Blender extraction")
    else:
        dest.write_bytes(output)
    print(f"{kind}: {len(output):,} bytes, {sum(x['length'] for x in data['pieces'])//3:,} triangles "
          f"in {len(data['pieces'])} draws, body {data['bodyBoundsMm']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build local panel and signal lamp meshes")
    parser.add_argument("--check", action="store_true", help="Compare extraction with the checked-in geometry")
    parser.add_argument("--only", choices=["panel", "lamp"])
    args = parser.parse_args()
    for item in ([args.only] if args.only else ("panel", "lamp")):
        write(item, args.check)
