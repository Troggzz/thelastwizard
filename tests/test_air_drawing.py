import math
import unittest
from air_drawing import AirDrawing,recognize

def stroke(vertices):
    return [(a[0]+(b[0]-a[0])*i/12,a[1]+(b[1]-a[1])*i/12) for a,b in zip(vertices,vertices[1:]) for i in range(13)]

class DrawingTests(unittest.TestCase):
    def test_symbols_and_negative_polygons(self):
        cases=[('SLOT9',[(0,0),(1,0),(0,1),(1,1)]),('GRAVITY',[(0,0),(.5,1),(1,0)]),
               ('METEOR',[(0,1),(.5,0),(1,1)]),('SWORDS',[(0,0),(.25,1),(.5,0),(.75,1),(1,0)])]
        for action,vertices in cases:
            self.assertEqual(recognize(stroke(vertices)),action)
            self.assertEqual(recognize(stroke(vertices)[::-1]),action)
        circle=[(math.cos(i*math.tau/50),math.sin(i*math.tau/50)) for i in range(51)]
        self.assertIsNone(recognize(circle))
        self.assertIsNone(recognize(stroke([(0,0),(1,0),(1,1),(0,1),(0,0)])))
        self.assertIsNone(recognize(stroke([(.5,0),(1,1),(0,1),(.5,0)])))
        self.assertIsNone(recognize([(0,0)]*20))

    def test_horizontal_swipe_no_longer_casts_a_spell(self):
        line=stroke([(0,0),(1,0)])
        self.assertIsNone(recognize(line))
        self.assertIsNone(recognize(line[::-1]))

    def test_explicit_confirm_tracking_loss_and_no_corner_timeout(self):
        d=AirDrawing()
        d.update((.6,.4),True,'open',1.)
        d.update((.6,.4),True,'open',1.3)
        points=stroke([(.6,.4),(.9,.4),(.6,.7),(.9,.7)])
        for i,p in enumerate(points):d.update(p,True,'open',1.4+i*.02)
        d.update(points[-1],True,'open',3.)
        self.assertTrue(d.drawing)
        self.assertEqual(d.update(points[-1],True,'fist',3.1),'SLOT9')
        self.assertFalse(d.drawing)
        d.update((.6,.4),True,'open',4.)
        d.update((.6,.4),True,'open',4.3)
        d.update(None,True,None,4.6)
        self.assertFalse(d.drawing)
        self.assertIsNone(d.update((.7,.4),True,'fist',4.7))
