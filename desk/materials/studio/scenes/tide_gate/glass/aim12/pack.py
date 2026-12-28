"""Assemble the supplied model-12 host without rendering. Freeze evaluated triangles."""
from hashlib import sha256
from importlib import import_module
from pathlib import Path
import sys
from types import ModuleType

import bpy
import cycles_device
import numpy as np

from .prepare import LAB, HOST, CODE, check, digest, read, dump

FLAGS = (
    "--fit drift ledge smalt octant kite cartridge "
    "--fittings pivots meridians valve staff buoys stand cleat reader "
    "--craft transit sockets high spillway wake slivers azure wick rain hill spring launch "
    "bracket footlight whitewater turnwake abutment roses boarding race ridge petals "
    "departure tracery torrent loggia cleatlight breakers foils causeway limb sight bow belts inspection "
    "--focus chord --spectrum quiet --sub 4 --linear-print --dawn-key 21 8.2"
).split()
MOODS = ("dawn", "night", "day")
SHELL, DEW = "Glass · Hollow crown", "Glass · Dew"
RING, OLD = "T0 · Meridians", "Prior meridians"
STAR = "Signal · Wind rose"


def load():
    pins = check()["source"]
    assert digest(cycles_device.__file__) == pins["cycles_device.py"]
    package = ModuleType("t4frozen12")
    package.__path__ = [str(CODE / "scenes/tide_gate")]
    sys.modules[package.__name__] = package
    return (import_module("t4frozen12.expose"), import_module("t4frozen12.glass.cool_return"))


def assemble(exp, paired, args, mood, pinned):
    reference = read(HOST / "day-test.json")
    invoke = exp.fitting.build
    count = []

    def choose(scene, tag, fit):
        if tag != "glass":
            return invoke(scene, tag, fit)
        assert not count and fit == "octant"
        count.append(tag)
        return paired.build(scene, "field")

    try:
        exp.fitting.build = choose
        # The frozen assemble function resets Blender and calls cycles_device.configure.
        scene, rec = exp.assemble(args, mood, pinned)
    finally:
        exp.fitting.build = invoke
    assert count == ["glass"]
    assert args.linear_print and args.view == "inlet" and args.width == 1280
    assert args.dawn_key == [21., 8.2] and args.spectrum == "quiet" and args.sub == 4
    assert args.focus == "chord" and args.flux_seed == 609
    for key in ("craft", "fittings", "fit", "version", "device", "view", "seed"):
        assert rec[key] == reference[key], key
    assert rec["camera"] == exp.VIEWS["inlet"] and scene.camera.data.sensor_width == 36.
    assert rec["parts"]["bow"] == reference["parts"]["bow"]
    assert rec["parts"]["bow"]["bearingRad"] == -1.10
    assert rec["parts"]["bow"]["verticesMoved"] == 4512
    assert rec["parts"]["sockets"]["checks"] == reference["parts"]["sockets"]["checks"]
    assert not any(rec["parts"]["sockets"]["checks"]["intersections"].values())
    assert all(v == (mood != "day") for v in rec["lights"].values())
    if mood == "day":
        assert rec["objects"] == reference["objects"] and rec["faces"] == reference["faces"]
        assert rec["vertices"] == reference["vertices"]
        assert not any(o.type == "LIGHT" and o.data.type != "SUN" and o.data.energy for o in scene.objects)
    item = rec["parts"]["glass"]
    assert item["bevels"] == 8 and item["bevelRoughness"] == .12
    assert item["cuts"] == 24 and item["startPolarDeg"] == 55 and item["drops"] == 15
    assert item["rearRoughness"] == .08 and item["film_ior"] == 1.23 and not item["emitters"]
    assert item["rearSurfaceRGB"] == [.68, .78, .9] and not item["rearVolume"]
    assert rec["parts"]["signal"]["cut"] == "kite"
    assert rec["parts"]["signal"]["horizontalMm"] == 149.
    assert rec["parts"]["signal"]["active"] == (mood != "day")
    assert [rec["natural"][k] for k in ("azimuth", "elevation")] == {
        "dawn": [21., 8.2], "night": [119., 29.], "day": [38., 37.]}[mood]
    rec["frozenFit"] = rec["fit"].copy()
    rec["fit"]["glass"] = "cool_return.build"
    rec["settings"] = {k: v for k, v in vars(args).items() if k != "dest"}
    rec["flags"] = FLAGS
    rec["requestedCalls"] = count
    rec["snapshot"] = digest(LAB / "snapshot.json")
    rec["harness"] = digest(__file__)
    return scene, rec


def vector(data, key, n, typ):
    flat = np.empty(n * len(data), typ)
    data.foreach_get(key, flat)
    return flat.reshape(-1, n) if n != 1 else flat


def arrays(mesh, matrix, shell=False):
    mesh.calc_loop_triangles()
    xyz = vector(mesh.vertices, "co", 3, np.float32)
    xyz = (xyz @ np.asarray(matrix.to_3x3()).T + np.asarray(matrix.translation)).astype(np.float32)
    ids = vector(mesh.loop_triangles, "vertices", 3, np.int32)
    slots = vector(mesh.loop_triangles, "material_index", 1, np.int32)
    details = {}
    if shell:
        corner = vector(mesh.loop_triangles, "loops", 3, np.int32)
        normal = vector(mesh.corner_normals, "vector", 3, np.float32)
        polygons = vector(mesh.loop_triangles, "polygon_index", 1, np.int32)
        details = dict(corner=normal[corner], polygons=polygons,
                       smooth=vector(mesh.polygons, "use_smooth", 1, bool)[polygons])
    return xyz, ids, slots, details


def volume(material):
    if not material or not material.node_tree:
        return False
    out = [n for n in material.node_tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output]
    return bool(out) and all(n.inputs["Volume"].is_linked and not n.inputs["Surface"].is_linked for n in out)


def archive(scene, rec, output):
    """Object-space, indexed triangles for all opaque or specularly visible meshes."""
    scene.view_layers[0].update()
    graph = bpy.context.evaluated_depsgraph_get()
    root = scene.objects[SHELL]
    ref = root.matrix_world.inverted()
    cam = ref @ scene.camera.matrix_world
    prior = scene.objects[RING]["tideBowPriorStudy"]
    assert prior != scene.objects[RING].data
    records, chunks, skipped = [], {}, []
    ray_types = ("visible_camera", "visible_glossy", "visible_shadow", "visible_transmission")
    nonmesh = []
    objects = sorted(scene.objects, key=lambda o: o.name)
    for obj in objects:
        if obj.type != "MESH":
            if obj.type not in ("CAMERA", "LIGHT", "EMPTY"):
                nonmesh.append([obj.type, obj.name])
            continue
        if obj.hide_render or not any(getattr(obj, key) for key in ray_types):
            skipped.append([obj.name, "hidden"])
            continue
        prepared = obj.evaluated_get(graph)
        mesh = prepared.data
        if not mesh.polygons:
            continue
        if mesh.materials and all(volume(m) for m in mesh.materials):
            skipped.append([obj.name, "volume without surface"])
            continue
        for name, data in ((obj.name, mesh), (OLD, prior)) if obj.name == RING else ((obj.name, mesh),):
            transform = ref @ prepared.matrix_world
            if name == SHELL:
                # The shell is the exact local frame. Avoid inverting its own float transform twice.
                transform.identity()
            xyz, ids, slots, parts = arrays(data, transform, name == SHELL)
            tag = f"mesh{len(records)}"
            group = {"xyz": xyz, "ids": ids, "slots": slots, **parts}
            h = sha256()
            for field, a in group.items():
                h.update(a.tobytes())
                chunks[tag + "_" + field] = a
            materials = [m.name if m else None for m in data.materials]
            records.append(dict(name=name, tag=tag, material=materials, vertices=len(xyz),
                                triangles=len(ids), geometry=h.hexdigest(), bounds=[xyz.min(0).tolist(),
                                xyz.max(0).tolist()], rays={k: getattr(obj, k) for k in ray_types}))
    assert not nonmesh, nonmesh
    assert all(k in {x["name"] for x in records} for k in (SHELL, DEW, RING, OLD, STAR))
    rec["geometry"] = dict(camera=[list(row) for row in cam], objectToWorld=[list(row) for row in root.matrix_world],
                           objects=records, ignored=skipped, frame="Crown coordinates in metres",
                           projection=scene.camera.data.type, lens=scene.camera.data.lens,
                           width=scene.render.resolution_x, height=scene.render.resolution_y,
                           sensorWidth=scene.camera.data.sensor_width)
    np.savez(output, **chunks)
    rec["archive"] = digest(output)
    print("Packed", rec["mood"], len(records), "meshes including prior meridian",
          sum(r["triangles"] for r in records), "triangles", flush=True)


def main():
    exp, paired = load()
    original = exp.run
    prior_argv = sys.argv
    def cpu(args, mood, pinned):
        print("Assembling", mood, flush=True)
        scene, rec = assemble(exp, paired, args, mood, pinned)
        dest = LAB / (mood + ".npz")
        archive(scene, rec, dest)
        dump(dest.with_suffix(".json"), rec)
        return rec["device"]
    try:
        exp.run = cpu
        sys.argv = ["model-12", str(LAB), *MOODS, *FLAGS]
        exp.main()
    finally:
        sys.argv = prior_argv
        exp.run = original
    check()
    print("Confirmed all assemblies, no render.")


if __name__ == "__main__":
    main()
