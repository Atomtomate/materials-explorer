"""Run from Studio with python -B -m unittest scenes.edition.test_render."""
from itertools import combinations
from types import SimpleNamespace
import unittest

from .render import TARGETS, replacements


def baseline():
    return SimpleNamespace(
        instrument=SimpleNamespace(mount=lambda m: m.append("old glass")),
        reading=SimpleNamespace(lamp=lambda m: m.append("old lamp"),
                                atlas=lambda m: m.append("old atlas")))


def mock_module(name):
    defaults = {"level": 4, "label": name}
    return SimpleNamespace(DEFAULTS=defaults, build=lambda m: m.append(name))


class ReplacementTest(unittest.TestCase):
    def test_isolated_default_studies_and_restoration(self):
        for size in range(4):
            for subset in combinations(TARGETS, size):
                with self.subTest(subset=subset):
                    room = baseline()
                    original = (room.instrument.mount, room.reading.lamp, room.reading.atlas)
                    built = []
                    with replacements(list(subset), room, mock_module) as defaults:
                        room.instrument.mount(built)
                        room.reading.lamp(built)
                        room.reading.atlas(built)
                    self.assertEqual(list(defaults), list(subset))
                    for index, key in enumerate(TARGETS):
                        if key in subset:
                            self.assertEqual(built[index], "scenes.studies."+key.replace("-", "_")+".study")
                            self.assertEqual(defaults[key], {"label": built[index], "level": 4})
                        else:
                            self.assertTrue(built[index].startswith("old "))
                    self.assertEqual((room.instrument.mount, room.reading.lamp, room.reading.atlas), original)

    def test_restores_even_when_a_later_import_or_builder_fails(self):
        room = baseline()
        original = room.instrument.mount
        def fail_on_second_import(name):
            if "lamp" in name:
                raise ImportError("missing")
            return mock_module(name)
        with self.assertRaises(ImportError):
            with replacements(list(TARGETS), room, fail_on_second_import):
                self.fail("Incomplete study set")
        self.assertIs(room.instrument.mount, original)
        with self.assertRaisesRegex(RuntimeError, "Second call"):
            with replacements(["star-glass"], room, mock_module):
                room.instrument.mount([])
                room.instrument.mount([])
        self.assertIs(room.instrument.mount, original)
        with self.assertRaisesRegex(RuntimeError, "Expected"):
            with replacements(["star-glass"], room, mock_module):
                pass
        self.assertIs(room.instrument.mount, original)

    def test_refuses_arbitrary_modules_or_unusable_defaults(self):
        room = baseline()
        for bad in [["atlas", "atlas"], ["some.module"], ["atlas", "star-glass"]]:
            with self.assertRaises(ValueError):
                with replacements(bad, room, mock_module):
                    self.fail("Unvalidated study list")
        for bad in [{}, {"nested": {}}, {"nan": float("nan")}]:
            with self.assertRaises(ValueError):
                with replacements(["atlas"], room, lambda k: SimpleNamespace(DEFAULTS=bad)):
                    self.fail("Invalid settings")
