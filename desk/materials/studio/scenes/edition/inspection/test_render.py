"""Run with python -B -m unittest scenes.edition.inspection.test_render in Studio."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from . import render as R


class Inspection(unittest.TestCase):
    def test_registration(self):
        import bpy
        from scenes.trial import build

        targets = json.loads(R.VIEWS.read_bytes())
        scene = bpy.context.scene
        camera = build.camera(scene)
        bpy.context.view_layer.update()
        sensor, sx, sy = camera.data.sensor_width, camera.data.shift_x, camera.data.shift_y
        original = camera.matrix_world.copy()
        for subject in R.TARGETS:
            for factor in R.FACTORS:
                with self.subTest(subject=subject, factor=factor):
                    camera.data.sensor_width, camera.data.shift_x, camera.data.shift_y = sensor, sx, sy
                    scene.render.resolution_x, scene.render.resolution_y = R.WIDTH, R.HEIGHT
                    scene.render.resolution_percentage = 100
                    view = R.target(targets, subject, factor)
                    result = R.register(scene, view)
                    self.assertLess(result['maxErrorPx'], .1)
                    self.assertEqual(len(result['probes']), 11)
                    self.assertEqual(original, camera.matrix_world)
                    x, y, w, h = view['rect']
                    l, t, r, b = result['paddingLTRB']
                    self.assertEqual(result['cropCamera']['resolution'],
                                     [w*factor+l+r, h*factor+t+b])
                    self.assertLessEqual(l, x*factor)
                    self.assertLessEqual(t, y*factor)
                    self.assertLessEqual(r, (R.WIDTH-x-w)*factor)
                    self.assertLessEqual(b, (R.HEIGHT-y-h)*factor)

    def test_invalid_target(self):
        for rect in ([1, 1, 100, 100], [1400, 710, 0, 40], [1451.5, 720, 48, 48]):
            targets = json.loads(R.VIEWS.read_bytes())
            targets['views']['atlas'][2]['rect'] = rect
            with self.assertRaises(ValueError):
                R.target(targets, 'atlas', 18)

    def test_only_margin_removed(self):
        from PIL import Image

        rgb = bytes(range(8*7*3))
        report = {'width': 3, 'height': 5, 'registration': {'paddingLTRB': [2, 0, 3, 2]}}
        R.OUTPUT.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=R.OUTPUT) as tmp:
            padded, final = Path(tmp)/'padded.png', Path(tmp)/'result.png'
            Image.frombytes('RGB', (8, 7), rgb).save(padded)
            R.save_pixels(padded, final, report)
            expected = b''.join(rgb[i*24+6:i*24+15] for i in range(5))
            with Image.open(final) as decoded:
                self.assertEqual(decoded.size, (3, 5))
                self.assertEqual(decoded.tobytes(), expected)
            self.assertEqual(report['pngSHA256'], sha256(final.read_bytes()).hexdigest())
            self.assertEqual(report['rgbSHA256'], sha256(expected).hexdigest())


if __name__ == '__main__':
    unittest.main()
