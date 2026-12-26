"""Blender geometry regression checks. From Studio run .\\run.ps1 -m library.components.test_gauge"""
from hashlib import sha256
from math import degrees
import unittest

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from . import gauge
from .mechanism import FRAMES, SPEC, active_parts, pose


def fixture():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return {s["id"]: bpy.data.materials.new(s["id"]) for s in SPEC["slots"]}


def coordinates(mesh):
    xyz = np.empty(len(mesh.vertices)*3, dtype=np.float32)
    mesh.vertices.foreach_get("co", xyz)
    return xyz.reshape(-1, 3)


def transformed(xyz, matrix):
    return xyz @ np.array(matrix.to_3x3()).T + np.array(matrix.translation)


def snapshot(root):
    """Use evaluated meshes, including bevels, outlines, type and joint constraints."""
    graph = bpy.context.evaluated_depsgraph_get()
    parts, signatures = {}, {}
    for part in root.children:
        key = part["partId"]
        signature = sha256()
        points = []
        for obj in sorted(part.children, key=lambda x: x["pieceId"]):
            evaluated = obj.evaluated_get(graph)
            mesh = evaluated.to_mesh()
            xyz = transformed(coordinates(mesh), evaluated.matrix_world)
            points.append(xyz)
            signature.update(obj["pieceId"].encode())
            signature.update(xyz.tobytes())
            evaluated.to_mesh_clear()
        if points:
            parts[key] = np.concatenate(points)
        signatures[key] = signature.hexdigest()
    return parts, signatures


def collision_shape(part):
    """Cache the exact, unbevelled solid stock for collision tests at many poses."""
    xyz, faces = [], []
    for obj in part.children:
        offset = len(xyz)
        for f in obj.data.polygons:
            faces.append(tuple(offset + i for i in f.vertices))
        xyz.extend(transformed(coordinates(obj.data), obj.matrix_local))
    vertices = np.array(xyz)
    return lambda: BVHTree.FromPolygons(transformed(vertices, part.matrix_basis).tolist(), faces)


class GaugeGeometry(unittest.TestCase):
    def test_paired_construction(self):
        for level in range(1, 6):
            baseline = {}
            for density in ("sparse", "dense"):
                with self.subTest(level=level, density=density):
                    mats = fixture()
                    values = {"gauge.construction": level, "gauge.ornament": density}
                    root = gauge.build(values, mats)
                    self.assertEqual(root.type, "EMPTY")
                    self.assertEqual(tuple(root.location), (0, 0, 0))
                    self.assertEqual(root["componentId"], SPEC["id"])
                    active = active_parts(level, density)
                    self.assertEqual(len(root.children), len(active))
                    self.assertEqual(len(root.children_recursive)+1, len(bpy.context.scene.objects))
                    self.assertEqual({p["partId"] for p in root.children}, active.keys())
                    ids = set()
                    for part in root.children:
                        definition = active[part["partId"]]
                        frame = definition.get("attachment", "mount.back")
                        np.testing.assert_allclose(part.location[:], FRAMES[frame], atol=.00001)
                        self.assertGreater(len(part.children), 0)
                        for obj in part.children:
                            self.assertIn(obj.type, ("MESH", "FONT"))
                            self.assertNotIn(obj["pieceId"], ids)
                            ids.add(obj["pieceId"])
                            self.assertIn(obj["slotId"], definition["slots"])
                            self.assertEqual(obj.active_material, mats[obj["slotId"]])
                    parts, signatures = snapshot(root)
                    for key in baseline:
                        self.assertEqual(signatures[key], baseline[key], key)
                    baseline = signatures
                    xyz = np.concatenate(list(parts.values()))
                    self.assertTrue(np.all(xyz.min(axis=0) >= np.array(SPEC["boundsMm"]["min"]) - .0001))
                    self.assertTrue(np.all(xyz.max(axis=0) <= np.array(SPEC["boundsMm"]["max"]) + .0001))
                    self.assertAlmostEqual(xyz[:, 2].min(), 0, places=4)
                    self.assertAlmostEqual(np.linalg.norm(parts["case"][:, :2], axis=1).max(), 20, places=3)
                    self.assertEqual({key for key, pts in parts.items() if pts[:, 2].min() < .001},
                                     {"case", "plates"} if level >= 4 else {"case"})
                    # Exclude only the spindle that passes through the hand pivot.
                    dial = parts["dial"]
                    face = np.concatenate([dial[np.linalg.norm(dial[:, :2], axis=1) > 1.16],
                                           *(v for k, v in parts.items() if k.startswith("scale."))])
                    if "engraving" in parts:
                        engraving = parts["engraving"]
                        face = np.concatenate((face, engraving[np.linalg.norm(engraving[:, :2], axis=1) < 16]))
                    hand = parts["hand"]
                    # Cylindrical bounds are invariant throughout the revolute sweep.
                    a = hand[:, 2].min() - face[:, 2].max()
                    b = parts["crystal"][:, 2].min() - hand[:, 2].max()
                    r = np.linalg.norm(hand[:, :2], axis=1).max()
                    self.assertGreater(a, .65)
                    self.assertGreater(b, .46)
                    self.assertLess(r, 15)
                    print(f"L{level} {density}: {len(parts)} parts, bounds "
                          f"{xyz.min(axis=0).round(2)} to {xyz.max(axis=0).round(2)} mm, "
                          f"hand clears face by {a:.3f} mm, glass by {b:.3f} mm")

    def test_physical_train(self):
        root = gauge.build({}, fixture())
        bpy.context.view_layer.update()
        parts = {p["partId"]: p for p in root.children}
        joints = {p["jointId"]: p for p in root.children if "jointId" in p}
        static = parts["movement.balance"].matrix_basis.copy()
        driver, pinion = (collision_shape(joints[k]) for k in ("driver", "pinion"))
        bridge = collision_shape(parts["movement.bridge"])()
        for reading in range(101):
            gauge.set_reading(root, reading)
            for key, angle in pose(reading).items():
                self.assertAlmostEqual(degrees(joints[key].rotation_euler.z), angle, places=4)
            self.assertEqual(parts["movement.balance"].matrix_basis, static)
            self.assertEqual(root["reading"], reading)
            self.assertEqual(root["pointerClockwiseDeg"], -pose(reading)["reading"])
            # 2.7 degrees per step gives all 40 unique phases of a 12 degree tooth.
            if reading < 40:
                a, b = driver(), pinion()
                self.assertFalse(a.overlap(b), f"tooth collision at {reading}")
                self.assertFalse(a.overlap(bridge), f"driver collision at {reading}")
                self.assertFalse(b.overlap(bridge), f"pinion collision at {reading}")
        self.assertEqual(joints["reading"].constraints[0].owner_space, "LOCAL")

    def test_repeatable(self):
        mats = fixture()
        physical = gauge.build({}, mats)
        _, left = snapshot(physical)
        illustration = gauge.build({"presentation.style": "print"}, mats)
        _, right = snapshot(illustration)
        self.assertEqual(left, right)
        gauge.set_reading(illustration, 0)
        self.assertEqual(physical["reading"], 65)

    def test_input(self):
        mats = fixture()
        for key, invalid in [("reading", 101), ("construction", 3.5), ("ornament", "auto"),
                             ("label", "1234567890123"), ("label", "split\nline")]:
            with self.assertRaises(ValueError):
                gauge.build({"gauge." + key: invalid}, mats)
        with self.assertRaises(ValueError):
            gauge.build({}, {**mats, "cover": None})
        self.assertEqual(len(bpy.context.scene.objects), 0)
        root = gauge.build({"gauge.label": ""}, mats)
        self.assertFalse(any(c.get("pieceId", "").startswith("scale.label.") for c in root.children_recursive))


if __name__ == "__main__":
    unittest.main(verbosity=2)
