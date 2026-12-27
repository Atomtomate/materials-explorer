"""Selection tests with no GPU driver or Blender dependency."""
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from cycles_device import BACKENDS, apply, choose, requested


class Preferences:
    def __init__(self, names=(), *, off=False, broken=()):
        self.entries = [SimpleNamespace(type=t, name=n, use=True) for t, n in names]
        self.features, self.off, self.broken = [], off, broken

    def get_devices_for_type(self, backend):
        self.features.append(backend)
        if backend in self.broken:
            raise RuntimeError('No driver')
        return [d for d in self.entries if d.type in (backend, 'CPU')]

    def has_active_device(self):
        return not self.off and any(d.use and d.type == self.compute_device_type for d in self.entries)


class Policy(unittest.TestCase):
    def test_device_order(self):
        p = Preferences([('CPU', 'Host'), ('OPTIX', 'Ray card'), ('CUDA', 'A (Display)'), ('CUDA', 'B')])
        self.assertEqual(choose(p, 'auto'), {'backend': 'CUDA', 'device': 'B'})
        self.assertEqual([d.name for d in p.entries if d.use and d.type in ('CUDA', 'CPU')], ['B'])
        self.assertEqual(p.features, ['CUDA'])
        self.assertEqual(choose(p, 'OPTIX')['device'], 'Ray card')

    def test_missing_and_inactive(self):
        cpu = Preferences([('CPU', 'Host')])
        self.assertEqual(choose(cpu, 'AUTO')['backend'], 'CPU')
        self.assertEqual(tuple(cpu.features), BACKENDS)
        p = Preferences([('CUDA', 'A')], off=True)
        self.assertEqual(choose(p, 'AUTO')['backend'], 'CPU')
        with self.assertRaises(RuntimeError):
            choose(p, 'GPU')
        with self.assertRaises(RuntimeError):
            choose(cpu, 'CUDA')

    def test_supported_families(self):
        for backend in BACKENDS:
            with self.subTest(backend=backend):
                p = Preferences([(backend, 'B')], broken=BACKENDS[:BACKENDS.index(backend)])
                self.assertEqual(choose(p, 'AUTO')['backend'], backend)
        with self.assertRaises(ValueError):
            choose(Preferences(), 'not a device')

    def test_cpu_avoids_driver(self):
        p = Preferences([('CUDA', 'A')])
        selected = choose(p, 'CPU')
        self.assertEqual(p.features, [])
        scene = SimpleNamespace(cycles=SimpleNamespace(), render=SimpleNamespace())
        apply(scene, selected)
        self.assertEqual(scene.cycles.device, 'CPU')
        apply(scene, choose(p, 'CUDA'))
        self.assertEqual(scene.cycles.device, 'GPU')
        self.assertEqual(scene.render.compositor_device, 'CPU')
        self.assertFalse(scene.cycles.denoising_use_gpu)

    def test_driver_slot_survives_cancellation(self):
        # A non-Blender controller launches separate processes, just as
        # independent projects do. Never touch another test's queue.
        import subprocess
        import sys
        import tempfile
        from concurrent.futures import ThreadPoolExecutor
        from contextlib import ExitStack
        script = """import sys
from cycles_device import render_slot
with render_slot(sys.argv[1]):
    print('held',flush=True)
    sys.stdin.readline()
print('released',flush=True)"""
        with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(1) as pool, ExitStack() as stack:
            def worker():
                child = stack.enter_context(subprocess.Popen(
                    [sys.executable,'-B','-u','-c',script,folder],
                    stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True))
                stack.callback(child.kill)
                return child

            def read(process):
                line = pool.submit(process.stdout.readline).result(timeout=25)
                self.assertTrue(line, 'Unexpected worker exit')
                return line.strip()

            old = worker()
            self.assertEqual(read(old),'held')
            new = worker()
            self.assertIn('Waiting',read(new))
            # Another client dies in the queue. A fourth, faster client
            # must neither jump the queue nor wait behind a dead owner.
            cancelled = worker()
            self.assertIn('Waiting',read(cancelled))
            last = worker()
            self.assertIn('Waiting',read(last))
            cancelled.kill()
            cancelled.wait(timeout=10)
            old.kill()
            old.wait(timeout=10)
            self.assertIn('Acquired',read(new))
            self.assertEqual(read(new),'held')
            new.stdin.write('ok\n')
            new.stdin.flush()
            self.assertEqual(read(new),'released')
            self.assertEqual(new.wait(timeout=10),0)
            self.assertIn('Acquired',read(last))
            self.assertEqual(read(last),'held')
            last.stdin.close()
            self.assertEqual(read(last),'released')
            self.assertEqual(last.wait(timeout=10),0)
            self.assertFalse(any(f.endswith('.wait') for f in os.listdir(folder)))

    def test_precedence(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(requested(), 'AUTO')
            os.environ['CABINET_CUDA'] = '1'
            self.assertEqual(requested(), 'CUDA')
            os.environ['NOCTURNE_DEVICE'] = 'cpu'
            self.assertEqual(requested(), 'CPU')
            self.assertEqual(requested('GPU'), 'GPU')


if __name__ == '__main__':
    unittest.main()
