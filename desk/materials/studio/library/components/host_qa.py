r"""Three-host contact and identity proof. Run .\run.ps1 -m library.components.host_qa"""
import json
from math import degrees
from pathlib import Path
import subprocess

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from .mechanism import SPEC
from .test_gauge import coordinates, snapshot, transformed
from ..scenes.worker import assemble

STUDIO = Path(__file__).resolve().parents[2]
TOL = 1e-4  # mm


def saved_scenes():
    """Use the same canonicalizer and link replay as the editor before building anything."""
    source = """
        const assert = require('node:assert/strict');
        const I = require('./library/scenes/engine.js');
        const results = [];
        for (const host of ['control', 'cuff', 'cabinet']) {
            const saved = I.canonical(require('./library/scenes/examples/' + host + '.json'));
            const initial = I.resolve(saved);
            const link = I.link(saved);
            const replay = I.resolve(I.fromHash(link.slice(link.indexOf('#'))));
            assert.deepEqual(replay, initial);
            for (const [k,v] of [['materials.alloy','nickel'],['materials.leather','forest'],['gauge.alloy','copper']]) {
                assert(saved.locks.includes(k));
                assert.throws(() => I.patch(saved, {[k]:v}), err => err.issue.code === 'LOCKED');
            }
            assert.deepEqual(I.resolve(saved), initial);
            results.push(replay);
        }
        process.stdout.write(JSON.stringify(results));
    """
    return json.loads(subprocess.check_output(["node", "-e", source], cwd=STUDIO))


def bvh(obj):
    mesh = obj.to_mesh()
    try:
        xyz = transformed(coordinates(mesh), obj.matrix_world)
        return BVHTree.FromPolygons(xyz.tolist(), [tuple(f.vertices) for f in mesh.polygons])
    finally:
        obj.to_mesh_clear()


def bounds(obj):
    box = transformed(np.asarray(obj.bound_box), obj.matrix_world)
    return box.min(axis=0), box.max(axis=0)


def verify_contact(host, instrument, parts, backing):
    # Every actual evaluated vertex on the mount plane must have host material
    # directly beneath it. The curved cuff's seam and all other relief stay clear.
    graph = bpy.context.evaluated_depsgraph_get()
    children = set(instrument.children_recursive)
    gauge = [o.evaluated_get(graph) for o in children if o.type != "EMPTY"]
    bodies, relief = [], []
    for obj in host.children_recursive:
        if obj in children or obj.type == "EMPTY":
            continue
        obj = obj.evaluated_get(graph)
        lo, hi = bounds(obj)
        if (hi[2] < -TOL or lo[0] > 36 or hi[0] < -36 or lo[1] > 23 or hi[1] < -23):
            continue
        if obj.active_material and obj.active_material.get("nocturne_slot") == backing:
            bodies.append(bvh(obj))
        if hi[2] > TOL:
            relief.append((obj, lo, hi))
    assert bodies, f"Missing {backing} under instrument"
    for obj, lo, hi in relief:
        test = None
        for other in gauge:
            a, b = bounds(other)
            if np.all(a < hi) and np.all(lo < b):
                if test is None:
                    test = bvh(obj)
                assert not test.overlap(bvh(other)), f"Host collision: {obj.name} with {other.name}"
    count = 0
    for key, pts in parts.items():
        assert pts[:, 2].min() >= -TOL, f"{key} penetrates the host"
        contacts = pts[np.abs(pts[:, 2]) < TOL]
        if len(contacts):
            assert key in ("case", "plates"), key
        for x, y, _ in contacts:
            distance = min((tree.ray_cast((x, y, 1), (0, 0, -1), 2)[3] or 10) for tree in bodies)
            assert abs(distance - 1) < TOL, f"Mount gap at {key} {x} {y} ({distance - 1} mm)"
            count += 1
    assert count > 0
    return count


def main():
    layered = None
    for resolved in saved_scenes():
        values = resolved["values"]
        kind = values["scene.host"]
        host, instrument = assemble(values, resolved["instances"])
        assert instrument.parent == host
        assert instrument["instanceId"] == "gauge"
        assert instrument["componentId"] == SPEC["id"]
        assert instrument["reading"] == 65 and instrument["pointerClockwiseDeg"] == 40.5
        assert values["gauge.alloy"] == values["materials.alloy"] == "brass"
        assert values["materials.leather"] == "saddle"
        np.testing.assert_allclose(instrument.matrix_world, host.matrix_world, atol=TOL)
        parts, geometry = snapshot(instrument)
        assert sorted(parts) == sorted(resolved["mechanism"]["parts"])
        for joint in instrument.children:
            if "jointId" in joint:
                target = resolved["mechanism"]["rotationDeg"][joint["jointId"]]
                assert abs(degrees(joint.rotation_euler.z) - target) < TOL
        slots = resolved["instances"][1]["bindings"]
        assert slots["housing"]["id"] == "brass"
        assert set(slots) == {s["id"] for s in SPEC["slots"]}
        for obj in instrument.children_recursive:
            if obj.type != "EMPTY":
                binding = slots[obj["slotId"]]
                material = obj.active_material
                assert material["nocturne_material"] == binding["id"]
                assert material["nocturne_version"] == binding["version"]
        if kind == "control":
            assert values["gauge.construction"] == 1
            assert resolved["output"] == {"width": 96, "height": 48}
        else:
            assert values["gauge.construction"] == 5
            assert resolved["instances"][0]["bindings"]["leather"]["id"] == "saddle"
            if layered is not None:
                assert geometry == layered, "Mounted geometry changed between physical hosts"
            layered = geometry
        count = verify_contact(host, instrument, parts, "ground" if kind == "control" else "leather")
        print(f"{kind}: {len(parts)} parts, {count} contacts within {TOL} mm, no collision, "
              "65% at 40.5° clockwise, replay and locked bindings verified.")


if __name__ == "__main__":
    main()
