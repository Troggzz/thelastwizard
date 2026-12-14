import unittest
import pygame as pg
import earth_fx


class ContinentalFault(unittest.TestCase):
    def test_earth_29(self):
        for direction in (1, -1):
            for reduced in (False, True):
                masks = []
                for t in (.12, .4, .62, .91, 1.21):
                    with self.subTest(t=t,direction=direction,reduced=reduced):
                        s = pg.Surface((401,244),pg.SRCALPHA)
                        p = max(0,1-abs(t-.62)/.23)**2
                        earth_fx.seal(s,200,172,33,t,1,p)
                        if direction < 0:
                            s = pg.transform.flip(s, True, False)
                        if t < .62:
                            earth_fx.travel(s,200-direction*120,200,direction,t/.62,33,0,2)
                        else:
                            earth_fx.impact(s,200,direction,t-.62,2,33,reduced)
                        bounds = s.get_bounding_rect()
                        self.assertGreater(bounds.width,50)
                        if t==.62:
                            self.assertGreater(bounds.height,85)
                            self.assertGreater(s.get_at((200,192)).a,0)
                        masks.append(pg.image.tobytes(s,'RGBA'))
                self.assertEqual(len(set(masks)),5)
