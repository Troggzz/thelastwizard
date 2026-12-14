import unittest
from random import Random

import kit_path
from gesture_kit.hands_lab import CARDS, Detector, hand


class HandsLabTests(unittest.TestCase):
    def replay(self, group, frames, enabled=None):
        detector = Detector(group,enabled)
        return [hit for i,row in enumerate(frames) if (hit := detector.update(row,i/20))]

    def test_all_guides(self):
        self.assertEqual(len(CARDS),len({c['id'] for c in CARDS}))
        for c in CARDS:
            with self.subTest(card=c['id']):
                self.assertTrue(c['steps'] and c['error'])
                self.assertEqual(self.replay(c['group'],c['frames']),[c['id']])
                self.assertFalse(self.replay(c['group'],c['frames'],[]))

    def test_jitter_and_swapped_input_order(self):
        rng=Random(19)
        for c in CARDS:
            with self.subTest(card=c['id']):
                frames = [[[(x+.01+rng.uniform(-.001,.001),y-.02+rng.uniform(-.001,.001))
                            for x,y in h] for h in reversed(row)] for row in c['frames']]
                self.assertEqual(self.replay(c['group'],frames),[c['id']])

    def test_missing_and_zero_size(self):
        for group in {c['group'] for c in CARDS}:
            for row in ([], [[(.4,.5)]*21], [hand()[:19]], [[(float('nan'),.5)]*21]):
                self.assertFalse(self.replay(group,[row]*40))
            if group != 1:
                self.assertFalse(self.replay(group,[[hand('fist')]]*45))

    def test_reset_on_gap(self):
        d=Detector(1)
        self.assertFalse(d.update([hand()],0))
        self.assertFalse(d.update([hand()],1))
        self.assertEqual(d.update([hand()],1.26),'open')
        self.assertFalse(d.update([hand()],1.28))
        d.set_enabled([])
        self.assertFalse(d.update([hand()],1.30))
        self.assertFalse(d.update([hand()],1.56))
