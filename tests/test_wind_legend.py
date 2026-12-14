import unittest
import pygame as pg
import wind_fx


class WindLegend(unittest.TestCase):
    def test_flight_and_contact(self):
        for facing in (1, -1):
            for reduced in (True, False):
                frames = set()
                for t in (-.1, .08, .18, .34, .48, .71, .76, .87, 1.02, 1.24):
                    s = pg.Surface((401, 244), pg.SRCALPHA)
                    wind_fx.draw_new_spell(s, (200-facing*115, 140), (200, 192), t, facing, reduced)
                    if not 0 <= t < 1.24:
                        self.assertFalse(s.get_bounding_rect())
                        continue
                    self.assertGreater(pg.mask.from_surface(s).count(), 8)
                    if t == .76:
                        self.assertGreater(s.get_at((200, 192)).a, 0)
                    frames.add(pg.image.tobytes(s, 'RGBA'))
                self.assertEqual(len(frames), 8)

    def test_kite_and_wheel(self):
        for slot, x, t in [(28, 232, .36), (28, 178, .67), (31, 200, .76)]:
            s = pg.Surface((401, 244), pg.SRCALPHA)
            wind_fx.seal(s, x, 172, slot, t, 1, 1)
            self.assertGreater(s.get_at((x, 192)).a, 0)
            for reduced in (False, True):
                for facing in (1, -1):
                    wind_fx.impact(s, x, facing, .14, 2, slot, reduced)
