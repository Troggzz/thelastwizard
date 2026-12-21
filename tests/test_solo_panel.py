"""Headless rendering checks independent of webcam and main game."""
from copy import deepcopy
import os
import unittest

import pygame

from v41_solo_panel import _text_image, draw_solo_panel


class SoloPanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        pygame.display.init()
        pygame.font.init()

    def setUp(self):
        self.screen = pygame.Surface((960, 540))
        self.screen.fill((4, 6, 10))

    def test_inactive_panel_leaves_surface_untouched(self):
        original = pygame.image.tobytes(self.screen, "RGB")
        for state in (None, {}, {"solo_mode": "other"}):
            self.assertIsNone(draw_solo_panel(self.screen, state))
        self.assertEqual(pygame.image.tobytes(self.screen, "RGB"), original)

    def test_mode_and_live_status_change_pixels_without_mutating_snapshot(self):
        state = {"solo_mode": "move", "solo_fingers": 0}
        rect = draw_solo_panel(self.screen, state)
        before = self.screen.subsurface(rect).copy()
        state.update(solo_mode="spell", solo_fingers=1, solo_hint="Đã chốt nét",
                     solo_result="O", solo_try_only=True)
        expected = deepcopy(state)
        self.screen.fill((4, 6, 10))
        self.assertEqual(draw_solo_panel(self.screen, state), rect)
        self.assertEqual(state, expected)
        after = self.screen.subsurface(rect)
        self.assertNotEqual(before.get_at((100, 45)), self.screen.get_at((0, 0)))
        for area in ((12, 31, 300, 16), (12, 143, 300, 16), (12, 162, 300, 16)):
            self.assertNotEqual(pygame.image.tobytes(before.subsurface(area), "RGB"),
                                pygame.image.tobytes(after.subsurface(area), "RGB"))
        self.assertGreater(rect.top, 278)
        self.assertLess(rect.bottom, 540)

    def test_normalized_trace_and_small_surface_with_custom_font(self):
        state = {"solo_mode": "spell", "solo_points": [(-1, -1), (float("nan"), 0), None, (1, 1)]}
        rect = draw_solo_panel(self.screen, state)
        # First point clamps to the top-left of the trace field, last marks its end.
        self.assertEqual(self.screen.get_at((rect.x + 250, rect.y + 60))[:3], (134, 216, 230))
        self.assertEqual(self.screen.get_at((rect.x + 309, rect.y + 116))[:3], (247, 243, 230))
        small = pygame.Surface((240, 175))
        state["solo_hint"] = "Dài " * 90
        smaller_rect = draw_solo_panel(small, state, pygame.font.Font(None, 18))
        self.assertTrue(small.get_rect().contains(smaller_rect))
        self.assertLess(smaller_rect.width, rect.width)

    def test_native_window_doubles_geometry_and_stays_below_preview(self):
        state = {"solo_mode": "move"}
        rect = draw_solo_panel(self.screen, state)
        window = pygame.Surface((1920, 1080))
        native = draw_solo_panel(window, state)
        self.assertEqual(native, pygame.Rect(*(value * 2 for value in rect)))
        self.assertTrue(window.get_rect().contains(native))

    def test_compact_panel_is_smaller_and_keeps_status(self):
        state = {"solo_mode": "spell", "solo_fingers": 2,
                 "solo_hint": "Đang vẽ", "solo_result": "O"}
        full = draw_solo_panel(self.screen, state)
        compact = draw_solo_panel(self.screen, state, compact=True)
        self.assertLess(compact.width, full.width)
        self.assertLess(compact.height, full.height)
        self.assertTrue(self.screen.get_rect().contains(compact))

    def test_heal_symbol_has_open_legs_even_with_default_pygame_font(self):
        image = _text_image(pygame.font.Font(None, 28), "∧", (255, 255, 255), 100, 32, True)
        ink = [(x, y) for y in range(image.get_height()) for x in range(image.get_width())
               if image.get_at((x, y)).a > 128]
        top, bottom = min(y for _, y in ink), max(y for _, y in ink)
        self.assertEqual(len({x for x, y in ink if y == top}), 1)
        self.assertEqual(len({x for x, y in ink if y == bottom}), 2)


if __name__ == "__main__":
    unittest.main()
