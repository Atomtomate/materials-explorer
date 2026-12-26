"""Bake the live inspection library from the actual local Blender geometry.

From studio: .\run.ps1 library/mechanism/extract.py [--check]
The signed render sources are read-only. Only temporary Blender modifiers change.
"""
import base64
import json
from pathlib import Path
import sys

import bpy
import numpy as np

from library.components import gauge
from library.components.machining import link
from library.components.mechanism import active_parts, FRAMES, SPEC

HERE = Path(__file__).resolve().parent
SCALE = 800  # Steps per millimetre. Signed 16-bit spans +/-40.96 mm.


def unsigned(values):
    """Unsigned base-128 integers. Input values fit in 17 bits."""
    u = np.asarray(values, dtype=np.int32)
    assert u.min() >= 0 and u.max() < (1 << 21)
    out = np.empty((len(u), 3), dtype=np.uint8)
    out[:, 0] = (u & 127) | ((u >= 128).astype(np.int32) << 7)
    out[:, 1] = ((u >> 7) & 127) | ((u >= 16384).astype(np.int32) << 7)
    out[:, 2] = u >> 14
    return out[u[:, None] >= np.array([0, 128, 16384])].tobytes()


def stream(vertices, indices):
    """Separate five delta-coded channels, followed by a high-water index stream."""
    channels = []
    for field in vertices.T:
        d = np.diff(field.astype(np.int32), prepend=0)
        channels.append(unsigned((d << 1) ^ (d >> 31)))
    # Vertices are ordered by first use. A new vertex is always a zero.
    high = np.maximum.accumulate(indices) + 1
    channels.append(unsigned(np.r_[0, high[:-1]] - indices))
    return b"".join(channels)


def pack(data):
    """Short runs of literals and 16-bit backwards references. No runtime library."""
    out, seen = bytearray(), {}
    start = i = 0

    def literals(stop):
        for j in range(start, stop, 128):
            chunk = data[j:min(j+128, stop)]
            out.append(len(chunk)-1)
            out.extend(chunk)

    while i+4 <= len(data):
        key = data[i:i+4]
        prev = seen.get(key, -65536)
        seen[key] = i
        distance = i-prev
        if distance >= 65536:
            i += 1
            continue
        length = 4
        limit = min(131, len(data)-i)
        while length < limit and data[prev+length] == data[i+length]:
            length += 1
        literals(i)
        out.extend((128+length-4, distance & 255, distance >> 8))
        i += length
        start = i
    literals(len(data))
    return base64.b64encode(out).decode("ascii")


def attributes(mesh, matrix):
    """Keep polygon winding and split vertices only at changes of corner normal."""
    mesh.calc_loop_triangles()
    xyz = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get("co", xyz.ravel())
    xyz = xyz @ np.array(matrix.to_3x3()).T + np.array(matrix.translation)
    q = np.rint(xyz * SCALE)
    assert np.abs(q).max() < 32768
    q = q.astype(np.int32)
    loops = np.empty((len(mesh.loop_triangles), 3), dtype=np.int32)
    mesh.loop_triangles.foreach_get("loops", loops.ravel())
    corners = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.loops.foreach_get("vertex_index", corners)
    # Omit only collapsed or inverted slivers below quantization precision.
    triangles = corners[loops]
    a, b, c = np.moveaxis(q[triangles].astype(np.float64), 1, 0)
    snapped = np.cross(b-a, c-a)
    a, b, c = np.moveaxis(xyz[triangles], 1, 0)
    loops = loops[(snapped * np.cross(b-a, c-a)).sum(axis=1) > 0].ravel()
    normals = np.empty((len(mesh.loops), 3), dtype=np.float32)
    mesh.corner_normals.foreach_get("vector", normals.ravel())
    normals = normals @ np.array(matrix.to_3x3().inverted())
    normals /= np.maximum(1e-12, np.abs(normals).sum(axis=1, keepdims=True))
    # Octahedral map to two signed bytes. Preserve south pole -Z.
    xy = normals[:, :2].copy()
    folded = normals[:, 2] < 0
    south = xy[folded]
    xy[folded] = (1 - np.abs(south[:, ::-1])) * np.where(south >= 0, 1, -1)
    return np.column_stack((q[corners], np.rint(xy * 127)))[loops].astype(np.int16)


def geometry(obj, graph):
    evaluated = obj.evaluated_get(graph)
    mesh = evaluated.to_mesh()
    try:
        # Child offsets include the lettering position. The parent joint itself
        # stays at zero, with its translation stored only in the part record.
        return attributes(mesh, evaluated.matrix_local)
    finally:
        evaluated.to_mesh_clear()


def compact(corners):
    """Reindex corner records by first appearance, retaining hard edges."""
    keys = np.ascontiguousarray(corners).view(np.dtype("V10")).ravel()
    _, first, inverse = np.unique(keys, return_index=True, return_inverse=True)
    order = np.argsort(first)
    remap = np.empty(len(order), dtype=np.int32)
    remap[order] = np.arange(len(order))
    vertices = corners[first[order]]
    indices = remap[inverse.ravel()]
    assert len(vertices) <= 65535
    return vertices, indices


def bounds(vertices):
    xyz = vertices[:, :3]
    return {"min": (xyz.min(axis=0)/SCALE).tolist(), "max": (xyz.max(axis=0)/SCALE).tolist()}


def label_meshes(source, register):
    """Triangulate Cinzel once per printable character, preserving Blender spacing."""
    def sample(body, align="LEFT", size=1):
        data = source.data.copy()
        data.body, data.align_x, data.size = body, align, size
        return link("letter", data=data)

    chars = [chr(i) for i in range(32, 127)]
    glyphs = {c: sample(c) for c in chars if c != " "}
    # A final bar contributes identical ink bounds in each sample.
    ends = {c: sample(c + "|") for c in chars}
    middle = sample("H", "CENTER")
    terminal = sample("3A", "CENTER", 2.06)
    terminal.location = source.location
    graph = bpy.context.evaluated_depsgraph_get()
    letters = {}
    for c in chars:
        advance = ends[c].bound_box[6][0] - glyphs["|"].bound_box[6][0]
        piece = register("ivory", geometry(glyphs[c], graph)) if c != " " else None
        letters[c] = [round(advance, 6), piece]
    track = letters["H"][0] - 2*(glyphs["H"].bound_box[0][0] - middle.bound_box[0][0])
    assert abs(track) < .15
    terminal_geometry = geometry(terminal, graph)
    return letters, round(track, 6), terminal_geometry


def extract():
    stock, by_content, by_shape, parts, variants = [], {}, {}, {}, {}

    def register(slot, corners):
        key = slot, corners.tobytes()
        if key in by_content:
            return by_content[key]
        vertices, idx = compact(corners)
        binary = stream(vertices, idx)
        index = by_content[key] = len(stock)
        stock.append({"slot": slot, "count": len(vertices), "length": len(idx),
                      "bytes": len(binary), "data": pack(binary)})
        return index

    for level in range(1, 6):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mats = {s["id"]: bpy.data.materials.new(s["id"]) for s in SPEC["slots"]}
        root = gauge.build({"gauge.construction": level, "gauge.ornament": "dense"}, mats)
        available = {p["partId"]: p for p in root.children}
        for part in root.children:
            if "jointId" in part:
                part.rotation_euler.z = 0
            for obj in part.children:
                for modifier in obj.modifiers:
                    if modifier.type == "BEVEL":
                        modifier.segments = 1
        graph = bpy.context.evaluated_depsgraph_get()
        keys = {}
        for name, spec in active_parts(level, "dense").items():
            part = available[name]
            assert abs(part.rotation_euler.z) < 1e-7
            frame = spec.get("attachment", "mount.back")
            np.testing.assert_allclose(part.location[:], FRAMES[frame], atol=1e-5)
            groups = {}
            for obj in sorted(part.children, key=lambda o: o["pieceId"]):
                groups.setdefault(obj["slotId"], []).append(geometry(obj, graph))
            payload = {slot:np.concatenate(arrays) for slot, arrays in groups.items()}
            pieces = [register(slot, vertices) for slot, vertices in payload.items()]
            signature = name, tuple(pieces)
            if signature not in by_shape:
                key = by_shape[signature] = name + "@" + str(level)
                parts[key] = {"id":name, "originMm":FRAMES[frame], "attachment":frame,
                              "jointId":part.get("jointId"), "pieces":pieces,
                              "boundsMm":bounds(np.concatenate(list(payload.values())))}
            keys[name] = by_shape[signature]
        # The Blender regression verifies that dense engraving only adds parts.
        for density in ("sparse", "dense"):
            variants[f"{level}-{density}"] = [keys[k] for k in active_parts(level, density)]
        print(f"Level {level}: {len(parts)} distinct parts, {len(stock)} surface batches")
    label = available["scale.label"].children[0]
    letters, tracking, terminal = label_meshes(label, register)
    parts["scale.label@3A"] = {**parts[keys["scale.label"]], "boundsMm":bounds(terminal),
                               "pieces":[register("ivory", terminal)]}
    return {"id":SPEC["id"], "label":"VOLUME", "units":"mm", "scale":SCALE,
            "slots":[s["id"] for s in SPEC["slots"]], "boundsMm":SPEC["boundsMm"],
            "parts":parts, "variants":variants, "stock":stock, "letters":letters, "tracking":tracking}


RUNTIME = r"""// Generated from Blender by library/mechanism/extract.py. Local millimetres. Joints at zero.
(function (root, data) {
  'use strict';
  const cache = new WeakMap(), custom = new Map();
  const {id, label, units, slots, boundsMm, variants, parts, stock, letters, tracking, scale} = data;
  for (const part of Object.values(parts)) part.pieces = part.pieces.map(i => stock[i]);

  function unpack(piece) {
    const source = atob(piece.data), bytes = new Uint8Array(piece.bytes);
    let offset = 0, dest = 0;
    while (offset < source.length) {
      const tag = source.charCodeAt(offset++);
      if (tag < 128) {
        for (let i = 0; i <= tag; i++) bytes[dest++] = source.charCodeAt(offset++);
      } else {
        const distance = source.charCodeAt(offset++) | (source.charCodeAt(offset++) << 8);
        if (!distance || distance > dest) throw Error('Invalid mesh reference');
        for (let i = 0; i < tag - 124; i++, dest++) bytes[dest] = bytes[dest-distance];
      }
    }
    if (dest !== bytes.length) throw Error('Incomplete mesh stream');
    return bytes;
  }

  function decode(piece) {
    const saved = cache.get(piece);
    if (saved) return saved;
    const bytes = unpack(piece);
    let cursor = 0;
    function read() {
      const a = bytes[cursor++];
      if (a < 128) return a;
      const b = bytes[cursor++];
      return (a & 127) | ((b & 127) << 7) | (b < 128 ? 0 : bytes[cursor++] << 14);
    }
    const positions = new Float32Array(piece.count*3), normals = new Float32Array(positions.length);
    for (let channel = 0; channel < 5; channel++) {
      const target = channel < 3 ? positions : normals;
      let value = 0;
      for (let i = channel%3; i < target.length; i+=3) {
        const v = read();
        value += (v >>> 1) ^ -(v & 1);
        target[i] = value / (channel < 3 ? scale : 127);
      }
    }
    for (let i = 0; i < normals.length; i+=3) {
      let x = normals[i], y = normals[i+1], z = 1 - Math.abs(x) - Math.abs(y);
      if (z < 0) {
        const a = x;
        x = (1 - Math.abs(y)) * (x < 0 ? -1 : 1);
        y = (1 - Math.abs(a)) * (y < 0 ? -1 : 1);
      }
      const inv = 1 / Math.sqrt(x*x+y*y+z*z);
      normals[i] = x*inv;
      normals[i+1] = y*inv;
      normals[i+2] = z*inv;
    }
    const indices = new Uint16Array(piece.length);
    let next = 0;
    for (let i = 0; i < indices.length; i++) {
      const code = read();
      indices[i] = next - code;
      if (code === 0) next++;
    }
    if (next !== piece.count || cursor !== bytes.length) throw Error('Invalid mesh index stream');
    const result = {positions,normals,indices};
    cache.set(piece,result);
    return result;
  }

  const supportsLabel = text => typeof text === 'string' && text.length <= 12 && !/[^\x20-\x7e]/.test(text);
  function lettering(text) {
    if (!supportsLabel(text) || !text.trim()) return null;
    if (text === '3A') return parts['scale.label@3A'];
    if (custom.has(text)) return custom.get(text);
    const glyphs = Array.from(text, c => letters[c]);
    const size = Math.min(2.06, 11.96 / text.length);
    let count = 0, length = 0, width = -tracking;
    for (const [advance, index] of glyphs) {
      width += advance;
      if (index !== null) {
        count += stock[index].count;
        length += stock[index].length;
      }
    }
    if (count > 65535) throw Error('Label exceeds the inspection vertex budget');
    const positions = new Float32Array(count*3), normals = new Float32Array(count*3);
    const indices = new Uint16Array(length), min = [Infinity,Infinity,Infinity], max = [-Infinity,-Infinity,-Infinity];
    let x = -width/2, vertex = 0, index = 0;
    for (const [advance, key] of glyphs) {
      if (key !== null) {
        const mesh = decode(stock[key]);
        for (let j = 0; j < mesh.positions.length; j+=3) {
          const i = vertex*3 + j;
          positions[i] = (mesh.positions[j]+x)*size;
          positions[i+1] = mesh.positions[j+1]*size - 7.45;
          positions[i+2] = mesh.positions[j+2]+8.055;
          for (let k = 0; k < 3; k++) {
            min[k] = Math.min(min[k],positions[i+k]);
            max[k] = Math.max(max[k],positions[i+k]);
          }
        }
        normals.set(mesh.normals, vertex*3);
        for (const v of mesh.indices) indices[index++] = v + vertex;
        vertex += mesh.positions.length/3;
      }
      x += advance;
    }
    const piece = {slot:'ivory', count, length};
    cache.set(piece, {positions,normals,indices});
    const result = {...parts['scale.label@3A'], pieces:[piece], boundsMm:{min,max}};
    if (custom.size >= 16) custom.delete(custom.keys().next().value);
    custom.set(text,result);
    return result;
  }

  function getParts(level, ornament, text = label) {
    const keys = variants[level+'-'+ornament];
    if (!keys) throw RangeError('Unknown construction or engraving density');
    return keys.map(k => parts[k].id === 'scale.label' && text !== label
      ? lettering(text) : parts[k]).filter(Boolean);
  }
  const api = Object.freeze({id, label, units, slots, boundsMm, variants, parts, getParts, supportsLabel, decode});
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.InstrumentMesh = api;
})(globalThis, __PACK__);
"""


def write(data, check=False):
    packed = json.dumps(data, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
    result = RUNTIME.replace("__PACK__", packed).encode("ascii")
    assert len(result) <= 4_000_000, f"Inspection library is {len(result):,} bytes"
    dest = HERE / "mesh.js"
    if check:
        if result != dest.read_bytes():
            raise SystemExit("mesh.js differs from the Blender extraction")
    else:
        dest.write_bytes(result)
    print(f"{dest.name}: {len(result):,} bytes, {len(data['parts'])} parts, {len(data['letters'])} glyph slots")


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        raise SystemExit("Use extract.py [--check]")
    write(extract(), check="--check" in sys.argv)
