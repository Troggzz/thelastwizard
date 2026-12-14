import unittest
import pygame as pg
import light_fx as light


class CodexTest(unittest.TestCase):
    def frame(self, t):
        s = pg.Surface((401, 244), pg.SRCALPHA)
        light.seal(s, 200, 172, 34, t, 1, max(0, 1-abs(.42-t)/.23)**2)
        return s

    def test_book_opens_and_releases_the_letters(self):
        stages = [self.frame(t) for t in (.11, .28, .42, .68, .94)]
        self.assertEqual(len({pg.image.tobytes(f, 'RGBA') for f in stages}), 5)
        self.assertLess(stages[0].get_bounding_rect().width, stages[2].get_bounding_rect().width)
        self.assertGreater(stages[2].get_bounding_rect().height, 78)
        self.assertFalse(stages[0].get_at((200, 192)).a)
        self.assertTrue(stages[2].get_at((200, 192)).a)
        self.assertFalse(self.frame(1.07).get_bounding_rect())

    def test_both_directions_and_reduced_impact(self):
        for d in (-1, 1):
            s = pg.Surface((401, 244), pg.SRCALPHA)
            for u in (0, .25, .6, .9, 1):
                light.travel(s, 200-d*105, 200, d, u, 34, 0, 2)
            self.assertTrue(s.get_bounding_rect())
            self.assertLess((s.get_bounding_rect().centerx-200)*d, 0)
            counts = []
            for reduced in (False, True):
                s.fill((0,0,0,0))
                for t in (0, .09, .22, .4, .56, .74):
                    light.impact(s, 200, d, t, 2, 34, reduced)
                counts.append(pg.mask.from_surface(s).count())
            self.assertGreater(counts[0], counts[1])
            self.assertGreater(counts[1], 0)

