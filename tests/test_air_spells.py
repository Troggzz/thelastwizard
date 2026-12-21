"""Guide-derived synthetic strokes only; no camera captures or raw samples."""

import math
import unittest
from unittest.mock import patch

from v41_air_spells import SPELL_GUIDES, _preprocess, recognize_spell


class AirSpellTests(unittest.TestCase):
    def test_six_guide_shapes_in_both_directions(self):
        # Coordinates from the SVG paths in the-last-wizard/web/src/symbol_guides.js.
        guides = (
            ("O", "fire", [(60 + 36 * math.sin(math.tau * i / 36),
                            52 - 36 * math.cos(math.tau * i / 36)) for i in range(37)]),
            ("Z", "lightning", [(22, 20), (98, 20), (22, 84), (98, 84)]),
            ("V", "ice", [(22, 20), (60, 84), (98, 20)]),
            ("—", "blink", [(20, 52), (100, 52)]),
            ("∧", "heal", [(22, 84), (60, 20), (98, 84)]),
            ("W", "wind", [(12, 20), (36, 84), (60, 32), (84, 84), (108, 20)]),
        )
        self.assertEqual(SPELL_GUIDES, tuple((shape, label) for shape, label, _ in guides))
        for shape, label, path in guides:
            normalized = [(0.2 + x / 200, 0.1 + y / 200) for x, y in path]
            for reverse in (False, True):
                with self.subTest(shape=shape, reverse=reverse):
                    points = normalized[::-1] if reverse else normalized
                    self.assertEqual(recognize_spell(points), label)

    def test_fixture_resampling_keeps_aspect_ratio_and_order(self):
        # Bent/reversed synthetic cases in tests/fixtures/preprocess_cases.json.
        points = [(100, 150, 0), (105, 150, 100), (105, 150, 180),
                  (120, 150, 300), (120, 161, 310)]
        expected = [(k / 20, 0) for k in range(21)] + [(1, k / 20) for k in range(1, 12)]
        for stroke, target in ((points, expected), (points[::-1], expected[::-1])):
            actual = _preprocess(stroke)
            self.assertEqual(len(actual), 32)
            for (x, y), (u, v) in zip(actual, target):
                self.assertAlmostEqual(x, u)
                self.assertAlmostEqual(y, v)

    def test_synthetic_out_of_set_strokes_are_rejected(self):
        for points in (
            [(0.5, 0.2), (0.5, 0.8)],  # vertical
            [(0.2, 0.2), (0.8, 0.8)],  # diagonal
            [(0.2, 0.2), (0.8, 0.8), (0.2, 0.8), (0.8, 0.2), (0.2, 0.2)],  # bow tie
            [(0.5, 0.2), (0.8, 0.2), (0.8, 0.8), (0.2, 0.8), (0.2, 0.2), (0.5, 0.2)],  # square
        ):
            with self.subTest(points=points):
                self.assertIsNone(recognize_spell(points))

    def test_close_competing_labels_are_rejected_even_below_threshold(self):
        # Synthetic blend of the source V/W guides, not a captured stroke.
        ice = _preprocess([(22, 20), (60, 84), (98, 20)])
        wind = _preprocess([(12, 20), (36, 84), (60, 32), (84, 84), (108, 20)])
        points = [(0.53 * x + 0.47 * u, 0.53 * y + 0.47 * v)
                  for (x, y), (u, v) in zip(ice, wind)]
        self.assertIsNone(recognize_spell(points))
        with patch("v41_air_spells._MIN_MARGIN", 0.0):
            self.assertEqual(recognize_spell(points), "ice")

    def test_invalid_coordinates_are_rejected(self):
        for points in (None, [], [(0, 0)], [(0, 0), (0, 0)], [(0, 0), (1,)],
                       [(0, 0), ("1", 1)], [(0, 0), (1, math.inf)],
                       [(0, 0), (1, math.nan)], [(0, 0), (1, 10**500)]):
            self.assertIsNone(recognize_spell(points))


if __name__ == "__main__":
    unittest.main()
