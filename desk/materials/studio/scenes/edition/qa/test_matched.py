"""Verify the archive input guard without importing Blender or tracing the room."""
import subprocess
import sys
import unittest

from . import matched, patches


class Matched(unittest.TestCase):
    def test_only_the_known_generated_report_filter_is_accepted(self):
        old, current = patches.RUNNERS[0], patches.DEVICE_RUNNER
        patches.verify_runner(old, current)
        for pair in ((old, '0'*64), (current, old), ('0'*64, current)):
            with self.subTest(pair=pair), self.assertRaises(AssertionError):
                patches.verify_runner(*pair)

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
