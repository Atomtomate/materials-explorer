r"""Station assembly checks. From Studio run .\run.ps1 -m library.station.test_station"""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import unittest

import bpy
import bmesh
import numpy as np

from library.components import gauge
from library.components.host_qa import bounds, bvh
from library.components.test_gauge import snapshot
from library.station import lamp, panel, worker

STUDIO = Path(__file__).resolve().parents[2]
TOL = 1e-4


def resolve(changes):
    script = """
        const S=require('./library/station/engine.js');
        const spec=S.create(JSON.parse(process.argv[1]));
        const replay=S.fromHash(S.link(spec).slice('index.html'.length));
        process.stdout.write(JSON.stringify(S.resolve(replay)));
    """
    return json.loads(subprocess.check_output(
        ["node", "-e", script, json.dumps(changes)], cwd=STUDIO))


def evaluated(nodes, graph):
    return [o.evaluated_get(graph) for o in nodes if o.type in {"MESH", "FONT"}]


def check_seats(host, instrument, signal):
    graph = bpy.context.evaluated_depsgraph_get()
    body = set(host.children_recursive) - set(instrument.children_recursive) - set(signal.children_recursive)
    fittings = evaluated(body, graph)
    seats = [bvh(o) for o in fittings if o.get("slotId") == "leather"]
    relief = [(o, *bounds(o)) for o in fittings if bounds(o)[1][2] > TOL]
    assert len(seats) == 2
    count, extents = {}, {}
    for child in (instrument, signal):
        key = child["instanceId"]
        xyz = np.concatenate(list(snapshot(child)[0].values()))
        assert np.isfinite(xyz).all() and xyz[:, 2].min() >= -TOL, key
        extents[key] = (xyz.min(0), xyz.max(0))
        contacts = xyz[np.abs(xyz[:, 2]) < TOL]
        assert len(contacts) > 0
        for x, y, _ in contacts:
            distance = min((tree.ray_cast((x, y, 1), (0, 0, -1), 2)[3] or 10) for tree in seats)
            assert abs(distance-1) < TOL, f"{key} foot not seated at {x}, {y}"
        count[key] = len(contacts)
        for obj in evaluated(child.children_recursive, graph):
            lo, hi = bounds(obj)
            for fitting, a, b in relief:
                if np.all(lo < b) and np.all(a < hi):
                    assert not bvh(fitting).overlap(bvh(obj)), (fitting.name, obj.name)
    gap = extents["lamp"][0][0] - extents["gauge"][1][0]
    assert gap > 0
    print(f"Rear contact vertices {count} within {TOL} mm, horizontal clearance {gap:.3f} mm.")


def check_optic(signal):
    graph = bpy.context.evaluated_depsgraph_get()
    objects = evaluated(signal.children_recursive, graph)
    optic, = (o for o in objects if o["slotId"] == "lampLens")
    shell = bmesh.new()
    try:
        shell.from_mesh(optic.data)
        assert all(e.is_manifold and e.is_contiguous for e in shell.edges)
        assert shell.calc_volume(signed=True) > 0
    finally:
        shell.free()
    z = lamp.FRAMES["optic.seat"][2]
    tree, contacts = bvh(optic), []
    for obj in objects:
        if obj == optic:
            continue
        if tree.overlap(bvh(obj)):
            assert obj.parent["partId"] == "retainer" and obj["slotId"] == "steel", obj.name
            assert abs(bounds(obj)[1][2]-z) < TOL, "Only the seating annulus may touch the glass"
            contacts.append(obj)
    assert len(contacts) == 1
    assert abs(bounds(optic)[0][2]-z) < TOL
    print("Closed, outward-facing lens touches only its steel seat at 9 mm.")


class StationAssembly(unittest.TestCase):
    def test_graph(self):
        plan = resolve({})
        values, graph = plan["values"], plan["instances"]
        for field, bad in (("id", "gauge"), ("socket", "instrument"), ("frame", "optic.seat"),
                           ("component", "nocturne.lamp@2"), ("parent", "lamp"), ("bindings", {})):
            malformed = deepcopy(graph)
            malformed[2][field] = bad
            with self.assertRaises(ValueError):
                worker.check_graph(values, malformed)
        graph[2]["transform"]["translationMm"][2] = .01
        with self.assertRaises(ValueError):
            worker.check_graph(values, graph)
        for bad in (-1, 1.01, float("nan"), True):
            with self.assertRaisesRegex(ValueError, "lamp.power"):
                lamp.build({**values, "lamp.power": bad}, {})
        with self.assertRaisesRegex(ValueError, "lens"):
            lamp.build({**values, "lamp.lens": "unknown"}, {})

    def test_independent_lamp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mats = {s["id"]: bpy.data.materials.new(s["id"]) for s in lamp.SPEC["slots"]}
        root = lamp.build({"lamp.lens": "amber", "lamp.power": 0}, mats)
        self.assertIsNone(root.parent)
        self.assertEqual(root["componentId"], "nocturne.lamp@1")
        self.assertEqual(tuple(root.location), (0, 0, 0))
        self.assertTrue(all(o.type in {"EMPTY", "MESH"} for o in bpy.context.scene.objects))
        parts = {p["id"]: p for p in lamp.SPEC["parts"]}
        self.assertEqual({o["partId"] for o in root.children}, set(parts))
        for p in root.children:
            self.assertEqual({o["slotId"] for o in p.children}, set(parts[p["partId"]]["slots"]))
        points = np.concatenate(list(snapshot(root)[0].values()))
        self.assertTrue(np.all(points.min(0) >= np.array(lamp.SPEC["boundsMm"]["min"])-TOL))
        self.assertTrue(np.all(points.max(0) <= np.array(lamp.SPEC["boundsMm"]["max"])+TOL))
        check_optic(root)

    def test_shared_and_local_stock(self):
        # Both metal housings follow a shared edit. The local change below only
        # reaches the lamp. The final replay uses the same lamp with no emission.
        cases = [
            ({}, ("brass", "brass", "brass")),
            ({"materials.alloy": "nickel"}, ("nickel", "nickel", "nickel")),
            ({"materials.alloy": "nickel", "lamp.alloy": "copper", "lamp.lens": "green",
              "lamp.wear": .8, "lamp.power": 1}, ("nickel", "nickel", "copper")),
            ({"lamp.lens": "ruby", "lamp.power": 0, "gauge.construction": 1,
              "gauge.reading": 0}, ("brass", "brass", "brass")),
        ]
        for i, (changes, metals) in enumerate(cases):
            resolved = resolve(changes)
            values, graph = resolved["values"], resolved["instances"]
            host, instrument, signal = worker.assemble(values, graph)
            self.assertEqual(host["componentId"], panel.HOST["component"])
            for obj, record in zip((instrument, signal), graph[1:]):
                self.assertEqual(obj.parent, host)
                self.assertEqual(obj["componentId"], record["component"])
                np.testing.assert_allclose(obj.matrix_world.translation,
                                           panel.SOCKETS[record["socket"]]["originMm"], atol=TOL)
                for piece in obj.children_recursive:
                    if piece.type == "EMPTY":
                        continue
                    actual = piece.active_material
                    binding = record["bindings"][piece["slotId"]]
                    self.assertEqual((actual["nocturne_material"], actual["nocturne_version"]),
                                     (binding["id"], binding["version"]))
                    if piece["slotId"] in ("lampLens", "lampCore"):
                        self.assertEqual(actual["nocturne_power"], values["lamp.power"])
            self.assertEqual(tuple(obj["bindings"][key]["id"] for obj, key in
                                   zip(graph, ("hardware", "housing", "lampHousing"))), metals)
            self.assertEqual(signal["lens"], values["lamp.lens"])
            self.assertEqual(bool([o for o in bpy.context.scene.objects if o.type == "LIGHT"]),
                             bool(values["lamp.power"]))
            self.assertEqual(instrument["reading"], values["gauge.reading"])
            lamp_geometry = snapshot(signal)[1]
            gauge_geometry = snapshot(instrument)[1]
            if i == 0:
                reference = lamp_geometry, gauge_geometry
                check_seats(host, instrument, signal)
                # Compare the real mounted gauge to the unchanged standalone builder.
                mats = {s["id"]: bpy.data.materials.new(s["id"]) for s in gauge.SPEC["slots"]}
                original = gauge.build(values, mats)
                original.matrix_basis = instrument.matrix_basis
                bpy.context.view_layer.update()
                self.assertEqual(snapshot(original)[1], gauge_geometry)
            else:
                self.assertEqual(lamp_geometry, reference[0])
                if i < 3:
                    self.assertEqual(gauge_geometry, reference[1])
                else:
                    check_seats(host, instrument, signal)


if __name__ == "__main__":
    unittest.main()
