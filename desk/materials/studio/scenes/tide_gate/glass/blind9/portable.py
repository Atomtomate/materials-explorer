"""Verify the short optional call against the frozen renderer. No rendering."""
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path

import bpy
import cycles_device
import numpy as np

from .. import cool_return, module, test
from ..probes.contact import Tracer
from .run import LAB, HOST, HOURS, content, digest, load, read


def material(mesh):
    h = sha256()
    indices = np.empty(len(mesh.polygons), np.int32)
    mesh.polygons.foreach_get("material_index", indices)
    h.update(indices.tobytes())
    for slot in mesh.materials:
        h.update(slot.name.encode())
        nodes = slot.node_tree.nodes
        for n in nodes:
            assert n.type not in ("EMISSION", "VOLUME_SCATTER", "VOLUME_ABSORPTION")
            label = (n.name, n.type, getattr(n,"operation",None), getattr(n,"blend_type",None),
                     getattr(n,"clamp",None), getattr(n,"interpolation_type",None))
            h.update(repr(label).encode())
            for p in n.inputs:
                if hasattr(p, "default_value"):
                    v = p.default_value
                    if hasattr(v, "__len__") and not isinstance(v,str):
                        v = tuple(v)
                    h.update(repr((p.identifier, v)).encode())
        for ln in slot.node_tree.links:
            h.update(repr((ln.from_node.name, ln.from_socket.identifier,
                           ln.to_node.name, ln.to_socket.identifier)).encode())
    return h.hexdigest()


def trial(hour, state, build):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    device = cycles_device.configure(s)
    s["tideMood"] = hour
    s["tideStar"] = hour != "day"
    world = s.world
    info = build(s, state)
    bpy.context.view_layer.update()
    assert s.world == world and not s.camera
    assert len(s.objects) == (2 if state == "field" else 1)
    assert all(o.type == "MESH" and o.name.startswith("Glass · ") for o in s.objects)
    assert not info["emitters"]
    shell = s.objects["Glass · Hollow crown"].data
    normals = Tracer(shell).details
    shapes = content(s)
    joins = 0
    if state == "field":
        dew = s.objects["Glass · Dew"].data
        water_join = test.boundary(dew)
        joins = len(water_join)
        assert joins == 360 and water_join == test.boundary(shell, 2)
        rec = read(LAB / "frames/paired" / (hour + ".json"))
        assert device == rec["device"] and info == rec["parts"]["glass"]
        assert {m.name: sum(p.material_index == i for p in shell.polygons)
                for i, m in enumerate(shell.materials)} == rec["record"]["slots"]
        for tag in ("water", "glass"):
            assert shapes[tag] == rec["record"]["geometry"][tag]
    else:
        assert not info["drops"] and not info["cuts"]
    return dict(info=info, device=device, shapes=shapes, contactEdges=joins, normals=normals,
                surfaces={o.name: material(o.data) for o in s.objects})


def main():
    load(LAB, HOST)
    quiet = import_module("model9glass.glass.quiet")
    turn = import_module("model9glass.glass.turn")

    def recipe(scene, state):
        return turn.polish(scene, quiet.build(scene, state, cool=True, roughness=.080))

    cases = {}
    for hour in HOURS:
        cases[hour] = trial(hour, "field", cool_return.build)
        assert cases[hour] == trial(hour, "field", recipe)
        print("Matched the optional glass to the frozen assembly for", hour, flush=True)
    cases["control"] = trial("day", "control", cool_return.build)
    assert cases["control"] == trial("day", "control", module.build)
    files = ("module.py", "option.py", "turn.py", "quiet.py", "tint.py", "window.py", "shoulder.py")
    parent = Path(cool_return.__file__).parent
    original = LAB / "code/scenes/tide_gate/glass"
    assert all(digest(parent/f) == digest(original/f) for f in files)
    data = dict(cases=cases, sources={f: digest(parent/f) for f in (*files, "cool_return.py")},
                test=digest(__file__), version=bpy.app.version_string)
    (LAB / "portable.json").write_text(json.dumps(data, ensure_ascii=False, allow_nan=False,
                                          indent=2) + "\n", encoding="utf-8")
    print("Control and material fingerprints passed")


if __name__ == "__main__":
    main()
