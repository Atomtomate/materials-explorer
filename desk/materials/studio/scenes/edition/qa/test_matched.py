"""Verify the archive input guard without importing Blender or tracing the room."""
import subprocess
import sys
import unittest
from unittest.mock import patch

from . import matched, patches


class Matched(unittest.TestCase):
    def test_explicit_import_inventory_refuses_missing_and_stale_entries(self):
        root = matched.quality.ROOT / 'scenes/studies'
        folder = root / 'star_glass'
        entries = ['study.py', 'examples/vitreous/study.py', 'examples/vitreous/silver.py']
        declared = {'star-glass': {'files': dict.fromkeys(entries)}}
        actual = {folder / name for name in entries}
        check = matched.quality.verify_imports
        check(root, declared, actual)
        with self.assertRaisesRegex(RuntimeError, r'Unlisted .*reading\.py'):
            check(root, declared, actual | {folder / 'examples/vitreous/reading.py'})
        with self.assertRaisesRegex(RuntimeError, r'unused .*silver\.py'):
            check(root, declared, actual - {folder / 'examples/vitreous/silver.py'})

    def test_only_the_known_source_changes_are_accepted(self):
        old, current = patches.RUNNERS[0], patches.EDITION_RUNNER
        patches.verify_runner(old, current)
        patches.verify_worker(patches.BASE_WORKER, patches.EDITION_WORKER)
        for pair in ((old, '0'*64), (current, old), ('0'*64, current)):
            with self.subTest(pair=pair), self.assertRaises(AssertionError):
                patches.verify_runner(*pair)
        with self.assertRaises(AssertionError):
            patches.verify_worker(patches.BASE_WORKER, '0'*64)
        with patch.object(patches.Path, 'read_bytes', return_value=b'unrelated edit'):
            with self.assertRaises(AssertionError):
                patches.verify_runner(old, current)
            with self.assertRaises(AssertionError):
                patches.verify_worker(patches.BASE_WORKER, patches.EDITION_WORKER)

    def test_earlier_replay_uses_the_original_modules_and_restores_the_live_loader(self):
        from scenes.edition.test_render import baseline, mock_module
        original = matched.render.replacements
        room, paths = baseline(), []

        def verify(args):
            with matched.render.replacements(list(matched.render.TARGETS), room, mock_module):
                room.instrument.mount(paths)
                room.reading.lamp(paths)
                room.reading.atlas(paths)
            raise StopIteration

        with patch.object(matched.render, 'run', verify), patch.object(sys, 'argv', ['matched', 'atlas']), \
                patch.dict(matched.os.environ, NOCTURNE_DEVICE='CPU'), \
                patch.object(matched.render, 'inputs'), patch.object(matched.render, 'VIEWS'), \
                patch.object(matched.render, 'OUTPUT'), self.assertRaises(StopIteration):
            matched.main()
        self.assertIs(matched.render.replacements, original)
        self.assertEqual(paths, ['scenes.studies.'+k+'.study' for k in ('star_glass','reading_lamp','atlas')])

    @unittest.skipUnless((matched.SNAPSHOT / 'plan.json').is_file(), 'Private study archive required')
    def test_patch_diagnostic_can_resolve_the_original_snapshot(self):
        # The archived loader changes the study import path. Keep that change private.
        subprocess.run([sys.executable, '-B', '-c', (
            'from scenes.edition.qa import patches; '
            'saved=patches.plan(True); '
            'assert saved["frame"]=="0615-off" and saved["samples"]==28'
        )], cwd=matched.render.ROOT, check=True, timeout=120)


if __name__ == '__main__':
    unittest.main()
