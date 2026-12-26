"""Run from studio with python -B -m unittest library.components.test_mechanism."""
from copy import deepcopy
from math import hypot, pi
import unittest

from .mechanism import FRAMES, JOINTS, SPEC, active_parts, pose, tooth_path, validate


class Contract(unittest.TestCase):
    def test_identity(self):
        self.assertIs(validate(SPEC), SPEC)
        self.assertEqual(FRAMES["mount.back"], [0, 0, 0])
        self.assertEqual(SPEC["boundsMm"], {"min": [-36, -23, 0], "max": [36, 23, 15]})

    def test_duplicate_ids(self):
        for table in ("slots", "attachments", "parts", "joints"):
            with self.subTest(table=table), self.assertRaises(ValueError):
                bad = deepcopy(SPEC)
                bad[table].append(bad[table][0])
                validate(bad)

    def test_references(self):
        for table, field, value in [
            ("parts", "slots", ["missing"]), ("parts", "attachment", "missing"),
            ("joints", "part", "missing"), ("joints", "attachment", "missing"),
            ("attachments", "originMm", [0, 0, -1]), ("slots", "type", "missing")
        ]:
            with self.subTest(table=table, field=field), self.assertRaises(ValueError):
                bad = deepcopy(SPEC)
                bad[table][0][field] = value
                validate(bad)
        for key in ("driver", "driven"):
            bad = deepcopy(SPEC)
            bad["gearPair"][key] = "missing"
            with self.assertRaises(ValueError):
                validate(bad)
        for field in ("teeth", "phaseDeg"):
            bad = deepcopy(SPEC)
            bad["joints"][-1][field] += 1
            with self.assertRaises(ValueError):
                validate(bad)

    def test_independent_ornament(self):
        for level in range(1, 6):
            sparse, dense = (active_parts(level, o) for o in ("sparse", "dense"))
            self.assertLess(sparse.keys(), dense.keys())
            self.assertTrue(all(dense[k] == v for k, v in sparse.items()))
            self.assertTrue(all(dense[k]["ornament"] == "dense" for k in dense.keys() - sparse.keys()))
            self.assertEqual("movement.driver" in dense, level == 5)
            self.assertEqual("plates.caps" in dense, level == 4)

    def test_full_sweep(self):
        for invalid in (-1, 101, 65.5, True, None, "65"):
            with self.assertRaises(ValueError):
                pose(invalid)
        self.assertEqual([pose(r)["reading"] for r in (0, 50, 65, 100)], [135, 0, -40.5, -135])
        for reading in range(100):
            a, b = pose(reading), pose(reading + 1)
            change = b["driver"] - a["driver"]
            self.assertAlmostEqual(change, -2.7)
            self.assertAlmostEqual((b["pinion"] - a["pinion"]) / change, -30 / 20)

    def test_external_gear_stock(self):
        x1, y1, _ = FRAMES["driver.arbor"]
        x2, y2, _ = FRAMES["pinion.arbor"]
        distance = hypot(x2-x1, y2-y1)
        self.assertAlmostEqual(distance, 9.0)
        module = SPEC["gearPair"]["moduleMm"]
        radii = []
        for joint in ("driver", "pinion"):
            n = JOINTS[joint]["teeth"]
            path = tooth_path(n)
            self.assertTrue(all(b[0] > a[0] for a, b in zip(path, path[1:])))
            r = [point[1] for point in path]
            radii.append(r)
            self.assertEqual(r.count(max(r)), n*3)
            self.assertAlmostEqual(max(r), module*(n/2+1))
            self.assertAlmostEqual(min(r), module*(n/2-1.25))
            self.assertAlmostEqual(path[-1][0], 2*pi - pi/n)
        a, b = radii
        self.assertGreater(max(a) + max(b), distance)
        self.assertLess(min(a) + max(b), distance)
        self.assertLess(max(a) + min(b), distance)


if __name__ == "__main__":
    unittest.main()
