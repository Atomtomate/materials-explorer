r"""Integration checks with the actual design engine, Blender and local material maps.

Run from desk/materials/studio with .\run.ps1 composer/qa/model_test.py.
"""
import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from composer import model


def resolve(changes):
    script = """
        const c = require('./composer/design.js');
        const {values, camera} = c.resolve(c.create(JSON.parse(process.argv[1])));
        process.stdout.write(JSON.stringify({values, camera}));
    """
    return json.loads(subprocess.check_output(['node', '-e', script, json.dumps(changes)]))


def image_pixels(path):
    image = bpy.data.images.load(str(path))
    data = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(data)
    return data.reshape(image.size[1], image.size[0], 4)


class ModelTests(unittest.TestCase):
    def test_joints(self):
        stats = model.hardware.check_joints(range(81))
        self.assertEqual(stats['collisions'], dict.fromkeys(range(81), 0))
        for item in ('mount', 'grip', 'plaque'):
            self.assertEqual(stats[item][1], 1, item)

    def test_legacy_builder(self):
        m = model.studio.start('touch')
        model.cabinet.cabinet(m, 'blend')
        hardware = model.hardware.build(m, 34)
        model.chasing.build(m)
        model.dial.build(m)
        for obj in (hardware[1], hardware[3]):
            self.assertAlmostEqual(math.degrees(obj.rotation_euler.x), -34, places=4)

    def test_resolved_model(self):
        scene = model.build(resolve({})['values'])
        ids = {o['nocturne_id'] for o in scene.objects}
        self.assertEqual(len(ids), len(scene.objects))
        changes = {
            'materials.hardware.alloy': 'copper', 'handles.right.alloy': 'nickel',
            'handles.left.angleDeg': 80, 'handles.right.angleDeg': 35,
            'handles.left.wear': 0, 'handles.right.wear': 1,
            'plaque.alloy': 'nickel', 'plaque.wear': 0, 'plaque.roughness': .635,
            'frame.wood': 'plain', 'backing.hide': 'oxblood', 'backing.roughness': .8,
            'ornaments.enamel': 'wine', 'ornaments.jewel': 'sapphire',
            'ornaments.relief': 'pressed', 'dial.alloy': 'nickel',
        }
        scene = model.build(resolve(changes)['values'])
        parts = {obj['nocturne_id']: obj for obj in scene.objects}
        self.assertEqual(ids, set(parts))
        for side, metal, angle in [('left', 'copper', 80), ('right', 'nickel', 35)]:
            grip = parts[f'handles.{side}.grip']
            self.assertAlmostEqual(math.degrees(grip.rotation_euler.x), -angle, places=4)
            for role in ('mount', 'grip'):
                obj = parts[f'handles.{side}.{role}']
                cast = next(m for m in obj.data.materials if metal in m.name and 'brass' in m.name)
                nodes = cast.node_tree.nodes
                rgb = nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]
                np.testing.assert_allclose(rgb, model.METALS[metal], atol=1e-6)
                self.assertEqual('Deposit' in nodes, side == 'right')
            jewel = parts[f'ornaments.{side}.jewel']
            self.assertEqual(jewel.active_material.name, 'sapphire')
            self.assertAlmostEqual(jewel.scale.z, 1.5 / 43.76)
        plaque = parts['plaque.cartouche']
        face = next(m for m in plaque.data.materials if 'plaque · plaque' in m.name)
        bsdf = face.node_tree.nodes['Principled BSDF']
        self.assertAlmostEqual(bsdf.inputs['Roughness'].default_value, .635)
        self.assertIn('nickel', parts['dial.bezel.casting.smooth'].active_material.name)
        self.assertEqual(parts['dial.face.casting.smooth'].active_material.name, 'brass')

    def test_repeated_render(self):
        # Check the result after another job has intervened in the same process.
        with tempfile.TemporaryDirectory(dir='.work') as folder:
            def preview(index, changes):
                path = Path(folder).resolve() / f'{index}.png'
                model.render(dict(resolve(changes), id=str(index), width=300,
                                  samples=2, seed=23, output=str(path)))
                scene = bpy.context.scene
                self.assertEqual(scene.render.engine, 'CYCLES')
                self.assertEqual(scene.cycles.seed, 23)
                self.assertFalse(scene.cycles.use_animated_seed)
                self.assertTrue(all('nocturne_id' in obj for obj in scene.objects))
                pixels = image_pixels(path)
                self.assertEqual(pixels.shape, (180, 300, 4))
                return pixels

            first = preview(1, {})
            lifted = preview(2, {'handles.left.angleDeg': 80})
            again = preview(3, {})
            # Blender image buffers start at the lower left. Motion must stay local.
            diff = np.abs(lifted - first)
            self.assertGreater(diff[:50, :105].mean(), .005)
            self.assertLess(diff[:50, 195:].mean(), .001)
            self.assertLess(np.abs(again - first).mean(), 1e-5)


if __name__ == '__main__':
    unittest.main(verbosity=2)
