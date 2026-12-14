import os
import unittest

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame
from presentation import ImpactChip, Presentation


class ImpactFeedbackTests(unittest.TestCase):
    def make_presentation(self):
        p = Presentation.__new__(Presentation)
        p.effects = []
        p.numbers = []
        p.impact_chips = []
        p._free_impact_chips = [ImpactChip() for _ in range(96)]
        p.impact_kick = None
        p.beast_kick = None
        p.elapsed = 0.0
        p.freeze = 0.0
        p.sequences = []
        p._sequence_layer = None
        p._sequence_size = None
        p._event_layer = None
        p._event_size = None
        p.magic_active = []
        p.legacy_active = []
        p.sound = lambda _name: None
        return p

    def test_impact_visuals_are_directional_bounded_and_reused(self):
        p = self.make_presentation()
        for _ in range(30):
            p.impact(80, 90, 12, generic_sound=False, color=(80, 190, 255), direction=1)
        self.assertEqual(len(p.impact_chips), 96)
        self.assertEqual(len(p._free_impact_chips), 0)
        self.assertTrue(all(chip.color == (80, 190, 255) for chip in p.impact_chips))
        self.assertTrue(all(chip.vx > 0 for chip in p.impact_chips))

        p.tick(.5)
        self.assertFalse(p.impact_chips)
        self.assertEqual(len(p._free_impact_chips), 96)

        p.impact(80, 90, 30, True, generic_sound=False, color=(255, 100, 40), direction=-1)
        self.assertEqual(len(p.impact_chips), 7)
        self.assertTrue(all(chip.vx < 0 for chip in p.impact_chips))
        self.assertTrue(all(chip.color == (255, 100, 40) for chip in p.impact_chips))

    def test_hit_stop_keeps_authored_timing_including_reduced_effects(self):
        p = self.make_presentation()
        p.impact(10, 20, 8, generic_sound=False, reduced=True)
        self.assertAlmostEqual(p.freeze, .025)
        p.tick(.03)
        self.assertEqual(p.freeze, 0)

        p.impact(10, 20, 40, True, generic_sound=False, reduced=True)
        self.assertAlmostEqual(p.freeze, .045)

    def test_impact_layer_draws_and_expires_without_fullscreen_reallocation(self):
        p = self.make_presentation()
        p.impact(80, 90, 18, generic_sound=False, color=(100, 200, 255))
        surface = pygame.Surface((480, 270))
        font = pygame.font.Font(None, 12)
        draw_text = lambda _surface, *_args, **_kwargs: None
        p.draw(surface, 0, draw_text, font)
        layer = p._event_layer
        self.assertIsNotNone(layer)
        p.draw(surface, 0, draw_text, font, reduced=True)
        self.assertIs(p._event_layer, layer)
        p.tick(.5)
        self.assertFalse(p.impact_chips)


if __name__ == '__main__':
    unittest.main()
