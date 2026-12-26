r"""Extract lazy live-preview packs from the unmodified host builders.

From studio: .\run.ps1 library/mechanism/extract_hosts.py [--check] [--host HOST]
Only the disposable Blender scene and host-mesh-*.js outputs are affected.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import bpy
import numpy as np

import studio
from library.mechanism.extract import SCALE as DECODER_SCALE, compact, pack, stream
from library.scenes import hosts

HERE = Path(__file__).resolve().parent
CATALOG = json.loads((HERE.parent / "scenes" / "hosts.json").read_text(encoding="utf-8"))
HOSTS = {host["id"]: host for host in CATALOG["hosts"]}
# The floor and the body need different metric resolutions. Cover the entire
# 1040 mm square plate without sacrificing precision at small bevels.
BODY_SCALE = 256
FLOOR_SCALE = 32
CENTRES = {"control": (0, 0, 0), "cuff": (13, 0, -14), "cabinet": (0, -12, 0)}
FLOORS = {"control": 0, "cuff": -29, "cabinet": -13}
DECOR_TYPES = {"gold": "metal", "bronze": "metal", "copper": "metal", "ruby": "gemstone",
               "enamel": "enamel", "celadon": "enamel", "peacock": "enamel", "ivory": "enamel"}
# A single representative linear colour for each view-dependent enamel,
# interpolated between the two glaze endpoints in chasing.Garden.cast.
GLAZES = {"celadon": [.2195, .4665, .3865], "peacock": [.0155, .1585, .2345]}


def decoration(mat):
    key = mat.name
    bs = mat.node_tree.nodes.get("Principled BSDF")
    rgb = [round(x, 6) for x in bs.inputs["Base Color"].default_value[:3]]
    return {"id": "decor." + key, "version": 1, "name": key.capitalize(),
            "type": DECOR_TYPES[key], "linearRGB": GLAZES.get(key, rgb),
            "roughness": round(bs.inputs["Roughness"].default_value, 6),
            "metallic": round(bs.inputs["Metallic"].default_value, 6), "wear": 0}


def build(host):
    base = studio.start("new")
    bound = {s["id"]: bpy.data.materials.new("bound." + s["id"]) for s in HOSTS[host]["slots"]}
    root = hosts.build(host, bound, base)
    assert root["socket"] == "instrument"
    objects = sorted((o for o in bpy.context.scene.objects if o.type in {"MESH", "CURVE", "FONT"}),
                     key=lambda o: o.name)
    for obj in objects:
        # Keep the original samples for the cuff and all stitched / piped
        # curves. The mobile preview can afford these far more visible edges.
        if obj.type == "FONT":
            obj.data.bevel_resolution = min(1, obj.data.bevel_resolution)
            obj.data.resolution_u = min(4, obj.data.resolution_u)
        if obj.type == "MESH" and host == "cabinet" and len(obj.data.polygons) > 4000:
            # Thin ornamental geometry far below a pixel at the full cabinet
            # framing. Modify only evaluated copies in this throwaway scene.
            modifier = obj.modifiers.new("Live inspection detail", "DECIMATE")
            modifier.ratio = .32 if obj.get("nocturne_mount") else .45
    return objects, {mat.name: slot for slot, mat in bound.items()}


def read_array(collection, attribute, dtype, width=1):
    values = np.empty((len(collection), width), dtype=dtype)
    collection.foreach_get(attribute, values.ravel())
    return values if width > 1 else values.ravel()


def corners(mesh, matrix, scale, origin):
    """Split by evaluated face material and keep smooth and hard loop normals."""
    mesh.calc_loop_triangles()
    xyz = read_array(mesh.vertices, "co", np.float32, 3)
    basis = np.asarray(matrix.to_3x3(), dtype=np.float64)
    xyz = xyz @ basis.T + np.asarray(matrix.translation)
    q = np.rint((xyz - origin) * scale)
    assert np.abs(q).max() < 32768, (mesh.name, xyz.min(0), xyz.max(0))
    loops = read_array(mesh.loop_triangles, "loops", np.int32, 3)
    polygons = read_array(mesh.loop_triangles, "polygon_index", np.int32)
    mat_ids = read_array(mesh.polygons, "material_index", np.int32)[polygons]
    # The paired insect mounts use a negative X scale. Reverse winding once
    # when baking a reflected instance into the shared world coordinate system.
    if np.linalg.det(basis) < 0:
        loops = loops[:, ::-1]
    vertex_ids = read_array(mesh.loops, "vertex_index", np.int32)
    triangles = vertex_ids[loops]
    a, b, c = np.moveaxis(q[triangles], 1, 0)
    snapped = np.cross(b - a, c - a)
    a, b, c = np.moveaxis(xyz[triangles], 1, 0)
    keep = (snapped * np.cross(b - a, c - a)).sum(axis=1) > 0
    normals = read_array(mesh.corner_normals, "vector", np.float32, 3)
    normals = normals @ np.linalg.inv(basis)
    normals /= np.maximum(1e-12, np.abs(normals).sum(axis=1, keepdims=True))
    # Match the gauge's octahedral codec, including the negative Z pole.
    xy = normals[:, :2].copy()
    folded = normals[:, 2] < 0
    south = xy[folded]
    xy[folded] = (1 - np.abs(south[:, ::-1])) * np.where(south >= 0, 1, -1)
    attributes = np.column_stack((q[vertex_ids], np.rint(xy * 127))).astype(np.int16)
    for index in np.unique(mat_ids[keep]):
        selected = loops[keep & (mat_ids == index)].ravel()
        yield mesh.materials[index], attributes[selected]


def batches(slot, records, scale, origin):
    """Partition only at triangle boundaries to stay within unsigned short indices."""
    if len(records) > 65535:
        keys = np.ascontiguousarray(records).view(np.dtype("V10")).ravel()
        if len(np.unique(keys)) > 65535:
            cut = (len(records) // 6) * 3
            yield from batches(slot, records[:cut], scale, origin)
            yield from batches(slot, records[cut:], scale, origin)
            return
    vertices, indices = compact(records)
    binary = stream(vertices, indices)
    yield {"slot": slot, "scale": scale, "originMm": origin, "count": len(vertices),
           "length": len(indices), "bytes": len(binary), "data": pack(binary)}


def extract(host):
    row = HOSTS[host]
    objects, bindings = build(host)
    graph = bpy.context.evaluated_depsgraph_get()
    groups, decorative = defaultdict(list), {}
    for obj in objects:
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        try:
            floor = obj.name == "Charcoal slate"
            origin = (0, 0, FLOORS[host]) if floor else CENTRES[host]
            scale = FLOOR_SCALE if floor else BODY_SCALE
            count = 0
            for mat, values in corners(mesh, evaluated.matrix_world, scale, origin):
                slot = bindings.get(mat.name)
                if not slot:
                    assert host == "cabinet" and mat.name in DECOR_TYPES, (obj.name, mat.name)
                    slot = "decor." + mat.name
                    decorative[slot] = decoration(mat)
                assert (slot == "ground") == floor
                groups[slot].append(values)
                count += len(values)
            assert count > 0, obj.name
        finally:
            evaluated.to_mesh_clear()
    slots = [slot["id"] for slot in row["slots"]]
    assert set(groups) == set(slots) | set(decorative)
    pieces, ranges = [], {}
    for slot in slots + sorted(decorative):
        values = np.concatenate(groups[slot])
        origin = (0, 0, FLOORS[host]) if slot == "ground" else CENTRES[host]
        scale = FLOOR_SCALE if slot == "ground" else BODY_SCALE
        ranges[slot] = np.array([values[:, :3].min(0), values[:, :3].max(0)]) / scale + origin
        pieces.extend(batches(slot, values, scale, origin))

    def bounds(include_ground):
        pairs = [value for slot, value in ranges.items() if include_ground or slot != "ground"]
        if not pairs:
            return None
        return {"min": np.min(pairs, axis=(0, 1)).tolist(), "max": np.max(pairs, axis=(0, 1)).tolist()}

    result = {"id": host, "component": row["component"], "units": "mm",
              "boundsMm": bounds(True), "bodyBoundsMm": bounds(False), "slots": slots,
              "decorations": decorative, "pieces": pieces}
    print(f"{host} built from {len(objects)} objects, {len(pieces)} batches, "
          f"{sum(p['length'] for p in pieces)//3:,} triangles")
    return result

RUNTIME = r"""
// Generated from library/scenes/hosts.py by mechanism/extract_hosts.py.
// Requires the shared mesh.js decoder. One batch per slot or 16-bit index budget.
(function(root,data){
  'use strict';
  const common=typeof module==='object'&&module.exports;
  const mesh=common?require('./mesh.js'):root.InstrumentMesh;
  if(!mesh)throw new Error('Load mesh.js before the host geometry');
  const pieces=data.pieces.map(piece=>{
    const {slot,originMm,scale}=piece;
    const {positions,normals,indices}=mesh.decode(piece);
    // Recover the quantised integers before converting from the local packing
    // resolution to world mm. This buffer belongs exclusively to this pack.
    for(let i=0;i<positions.length;i++)
      positions[i]=Math.round(positions[i]*__DECODER_SCALE__)/scale+originMm[i%3];
    return Object.freeze({slot,positions,normals,indices});
  });
  const pack=Object.freeze({...data,pieces:Object.freeze(pieces)});
  if(common)module.exports=pack;
  else (root.InstrumentHosts??=Object.create(null))[pack.id]=pack;
})(globalThis,__PACK__);
"""


def write(host, check):
    data = extract(host)
    encoded = json.dumps(data, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
    text = RUNTIME.strip().replace("__DECODER_SCALE__", str(DECODER_SCALE)).replace("__PACK__", encoded)
    result = (text + "\n").encode("ascii")
    dest = HERE / f"host-mesh-{host}.js"
    if check:
        if result != dest.read_bytes():
            raise SystemExit(f"{dest.name} differs from the Blender extraction")
    else:
        dest.write_bytes(result)
    print(f"{dest.name} {len(result):,} bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Bake the live host preview packs.")
    parser.add_argument("--check", action="store_true", help="Compare to disk without writing")
    parser.add_argument("--host", choices=list(HOSTS), help="Extract a single host")
    args = parser.parse_args()
    for host_id in ([args.host] if args.host else ["control", "cuff", "cabinet"]):
        write(host_id, args.check)
