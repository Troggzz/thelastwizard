import unittest
from types import SimpleNamespace
import pygame as pg
import fire_vfx
import room_vfx


class FireTest(unittest.TestCase):
    def test_dragon_mirrors_once(self):
        for t in (.27, .44, .61, .72, .95):
            images = []
            for direction in (1, -1):
                s = pg.Surface((401, 244), pg.SRCALPHA)
                room_vfx.draw(s, 'FIRE_09', 200, 204, t, direction)
                self.assertGreater(s.get_bounding_rect().height, 40)
                images.append(s)
            self.assertEqual(pg.image.tobytes(pg.transform.flip(images[0], True, False), 'RGBA'),
                             pg.image.tobytes(images[1], 'RGBA'))

    def test_ring_and_expiry(self):
        fx = fire_vfx.FireFX()
        game = SimpleNamespace(presentation=SimpleNamespace(elapsed=0, numbers=[]))
        for i in range(80):
            fx.hit(game, 'FIRE_27', i, 1, 0)
        self.assertEqual(len(fx.pool), 24)
        self.assertAlmostEqual(fx.hold, .083)
        fx.tick(.8)
        self.assertFalse(any(fx.pool))
        self.assertEqual(fx.hold, 0)

    def test_scope(self):
        self.assertEqual(len(fire_vfx.PROFILES), 34)
        for key in room_vfx.book.SPELLS:
            if room_vfx.book.SPELLS[key].variant < 27:
                self.assertEqual(key in fire_vfx.PROFILES, key.startswith('FIRE_'))
            else:
                self.assertTrue(fire_vfx.active(key), key)
