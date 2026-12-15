import unittest

import pygame

import stick_view


def render(*, training=False, cooldown=0., **navigation):
    surface = pygame.Surface((480, 270), pygame.SRCALPHA)
    stick_view.draw(surface, dict(center=(.24, .55), **navigation), cooldown, training=training)
    return surface


class WristStick(unittest.TestCase):
    def test_hidden_until_calibrated(self):
        surface = pygame.Surface((480, 270), pygame.SRCALPHA)
        for navigation in (None, {}, {'center': None, 'move': -1}):
            stick_view.draw(surface, navigation, .5)
            self.assertFalse(surface.get_bounding_rect())

    def test_bounds_and_direction(self):
        bounds = pygame.Rect(8, 145, 61, 57)
        for training in (False, True):
            center = render(training=training).get_bounding_rect().center
            for dx,dy in ((0,0), (-1,0), (1,0), (0,1), (0,-1), (-1,-1), (1,1)):
                surface = render(training=training, move=dx, stick_y=dy)
                self.assertTrue(bounds.contains(surface.get_bounding_rect()))
                knob = pygame.mask.from_threshold(surface, (217,252,255,255), (1,1,1,1))
                self.assertGreater(knob.count(), 0)
                x,y = knob.centroid()
                for dist,direction in zip((x-center[0], y-center[1]), (dx,dy)):
                    if direction:
                        self.assertGreater(dist*direction, 4)
                    else:
                        self.assertLessEqual(abs(dist), 1)

    def test_edge_charge_lock_and_cooldown(self):
        def pixels(color, **kwargs):
            return pygame.mask.from_threshold(render(move=1, **kwargs), color, (1,1,1,1)).count()

        gold, violet = (*stick_view._GOLD, 255), (*stick_view._COOL, 255)
        self.assertGreater(pixels(gold, dash_progress=.8), pixels(gold, dash_progress=.2))
        self.assertGreater(pixels(gold, dash_locked=True), pixels(gold))
        self.assertGreater(pixels(violet, cooldown=.7), pixels(violet, cooldown=.2))
        self.assertEqual(pixels(violet, cooldown=0), 0)
