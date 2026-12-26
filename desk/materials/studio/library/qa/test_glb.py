"""Exercise the actual Blender glTF importer in a fresh background process.

From studio, run .\run.ps1 library/qa/test_glb.py. Requires bpy and Node.
"""
import json
from math import cos, radians, sin
from pathlib import Path
import struct
import subprocess
import tempfile

import bpy
from mathutils import Vector

from library.components.mechanism import active_parts, FRAMES, JOINTS, pose, SPEC

STUDIO = Path(__file__).resolve().parents[2]
LIBRARY = STUDIO / "library"


def export(directory, spec, locked):
    target = directory / ("locked.glb" if locked else "sweep.glb")
    result = subprocess.run(
        ["node", str(LIBRARY / "mechanism" / "export.cjs"), "-", "--out", str(target)],
        input=json.dumps(spec).encode(), cwd=STUDIO, stdout=subprocess.PIPE,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), check=True)
    metadata = json.loads(result.stdout)
    assert metadata["animationSeconds"] == (0 if locked else 8)
    with target.open("rb") as stream:
        magic, version, size, length, kind = struct.unpack("<4sIII4s", stream.read(20))
        assert (magic, version, size, kind) == (b"glTF", 2, metadata["bytes"], b"JSON")
        gltf = json.loads(stream.read(length))
    return target, gltf


def verify_pose(objects, reading):
    # glTF uses +Y for up and +Z for the face. Blender maps these to +Z and -Y.
    for joint, angle in pose(reading).items():
        obj = objects[JOINTS[joint]["part"]]
        local_x = obj.matrix_local.to_3x3() @ Vector((1, 0, 0))
        expected = Vector((cos(radians(angle)), 0, sin(radians(angle))))
        assert (local_x - expected).length < 1e-5, (joint, reading, local_x, expected)


def import_and_check(target, doc, spec, locked):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 25
    scene.render.fps_base = 1
    assert bpy.ops.import_scene.gltf(filepath=str(target)) == {"FINISHED"}
    root = bpy.data.objects[SPEC["id"]]
    values = spec["values"]
    start = values["gauge.reading"]
    assert root["component"] == SPEC["id"] and root["mount"] == "mount.back"
    assert root["reading"] == start and bool(root["readingLocked"]) == locked
    assert root["label"] == values["gauge.label"] and root["labelPresent"]
    parts = active_parts(values["gauge.construction"], values["gauge.ornament"])
    objects = {o.name: o for o in root.children}
    assert objects.keys() == parts.keys()
    assert len(bpy.data.objects) == len(objects) + 1
    materials = {m["slot"]: m for m in bpy.data.materials}
    bindings = spec["instances"][1]["bindings"]
    assert materials.keys() == bindings.keys()
    for slot, binding in bindings.items():
        assert materials[slot]["id"] == binding["id"]
        assert materials[slot]["version"] == binding["version"]
    triangles = 0
    for node in doc["nodes"][1:]:
        obj = objects[node["name"]]
        assert obj.type == "MESH" and obj["partId"] == obj.name
        mesh = doc["meshes"][node["mesh"]]
        count = sum(doc["accessors"][p["indices"]]["count"] // 3 for p in mesh["primitives"])
        assert len(obj.data.polygons) == count
        triangles += count
        part = parts[obj.name]
        slots = {p["extras"]["slot"] for p in mesh["primitives"]}
        assert {mat["slot"] for mat in obj.data.materials} == slots <= set(part["slots"])
        x, y, z = FRAMES[part.get("attachment", "mount.back")]
        assert (obj.location - Vector((x/1000, -z/1000, y/1000))).length < 1e-7
        if "attachment" in part:
            assert obj["attachment"] == part["attachment"]
    assert 0.039 < objects["case"].dimensions.x < 0.041
    for key, joint in JOINTS.items():
        assert objects[joint["part"]]["jointId"] == key
    if locked:
        assert len(bpy.data.actions) == 0
        for frame in (0, 65, 165, 200):
            scene.frame_set(frame)
            verify_pose(objects, start)
    else:
        action, = bpy.data.actions
        assert tuple(action.frame_range) == (0, 200)
        assert len(action.slots) == 3
        for frame in range(201):
            scene.frame_set(frame)
            reading = abs(frame - start)
            verify_pose(objects, reading if reading <= 100 else 200 - reading)
    print(f"{target.name} imported {len(objects)} parts, {len(materials)} slots, "
          f"{triangles:,} triangles and {len(bpy.data.actions)} action(s).")


def main():
    if not bpy.app.background:
        raise RuntimeError("Run as a standalone background test.")
    spec = json.loads((LIBRARY / "scenes/examples/cuff.json").read_text(encoding="utf-8"))
    work = (STUDIO / ".work").resolve()
    work.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work, prefix="glb-blender-") as directory:
        root = Path(directory).resolve()
        assert root.parent == work
        for locked in (False, True):
            if locked:
                spec["locks"].append("gauge.reading")
            target, doc = export(root, spec, locked)
            import_and_check(target, doc, spec, locked)
    print(f"Blender {bpy.app.version_string} verified all 201 sweep poses and the locked pose.")


if __name__ == "__main__":
    main()
