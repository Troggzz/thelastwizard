import unittest
import kit_path
from gesture_kit import Engine, Rule
from test_phase1_hand import hand


class KitTests(unittest.TestCase):
    def replay(self, engine, frames):
        return [e for i, hands in enumerate(frames) for e in engine.update(hands, i*.05)]

    def test_motion_no_interpolated_thumb(self):
        kit = Engine({'close': Rule('open','fist')})
        frames = [[hand('open')]]*7 + [[hand('fist')]]*12
        events = self.replay(kit,frames)
        self.assertEqual([e.name for e in events], ['open','close','fist'])
        self.assertEqual(events[1].hand, 'right')
        self.assertAlmostEqual(events[1].timestamp,.35)
        self.assertTrue(0 < events[1].confidence <= 1)

    def test_pair_combo_and_filter(self):
        kit = Engine(pairs={'both_open':('open','open')},
                     combos={'change':['both_open','fist']}, enabled={'both_open','change'})
        left = hand('open',x=.23)
        events = self.replay(kit, [[left,hand('open')]]*7 + [[left,hand('fist')]]*7)
        self.assertEqual([(e.name,e.hand) for e in events],[('both_open','both'),('change','both')])

    def test_tracking_gap(self):
        kit = Engine({'close': Rule('open','fist')}, combos={'seq':['open','fist']})
        self.replay(kit,[[hand('open')]]*7)
        events = [e for i in range(8) for e in kit.update([hand('fist')],2+i*.05)]
        self.assertEqual([e.name for e in events],['fist'])

    def test_custom_stroke(self):
        kit = Engine(strokes={'line':[(0,0),(1,0)]})
        frames = []
        for i in range(25):
            right = hand('one')
            right[8] = (.6+max(0,i-6)*.016,.35)
            frames.append([hand('open',x=.2),right])
        frames.extend([[hand('thumb',x=.2),right]]*6)
        events = self.replay(kit,frames)
        self.assertEqual([(e.name,e.kind) for e in events],[('line','drawing')])
