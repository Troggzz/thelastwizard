"""Nét tổng hợp để thử hợp đồng, chưa đo webcam."""
import random
import string
import unittest

import kit_path
from gesture_kit.paths_lab import CARDS, match


class LetterDigitTests(unittest.TestCase):
    def test_all_glyphs_with_jitter(self):
        rng = random.Random(423)
        for mode, expected in [('letter', string.ascii_uppercase), ('digit', string.digits)]:
            cards = [c for c in CARDS if c['mode'] == mode]
            self.assertCountEqual([c['id'] for c in cards], expected)
            for c in cards:
                with self.subTest(symbol=c['id']):
                    self.assertEqual(c['group'], 5)
                    self.assertTrue(c['steps'] and c['error'])
                    self.assertTrue(all(0 <= v <= 1 for p in c['path'] for v in p))
                    points = [(.56 + .26*x + rng.uniform(-.002, .002),
                               .29 + .29*y + rng.uniform(-.002, .002)) for x,y in c['path']]
                    self.assertEqual(match(points, mode), c['id'])
                    self.assertEqual(match(points[::-1], mode), c['id'])

    def test_mode_and_filter(self):
        paths = {c['id']: c['path'] for c in CARDS}
        for a,b in [('O','0'), ('S','5'), ('Z','2')]:
            self.assertNotEqual(match(paths[a], 'digit'), a)
            self.assertNotEqual(match(paths[b], 'letter'), b)
            self.assertIsNone(match(paths[a], 'letter', enabled=[b]))
        self.assertEqual(match(paths['O'], 'digit'), '0')
        self.assertIsNone(match(paths['O'], 'other'))

    def test_reject_invalid_or_accidental_paths(self):
        for points in ([], [(0,0)]*50, [(0,0),(1,0)], [(i*.001,0) for i in range(15)],
                       [(float('nan'),0)]*22, [(0,1),(1,0)]*40):
            for mode in ('digit', 'letter', 'shape'):
                self.assertIsNone(match(points, mode))

    def test_personal_path_is_scoped(self):
        # Mẫu số 1 của người dùng chỉ có nét dọc.
        vertical = [(.7, i/30) for i in range(15)]
        self.assertIsNone(match(vertical, 'digit'))
        self.assertEqual(match(vertical, 'digit', {'1':[vertical]}), '1')
        self.assertNotEqual(match(vertical, 'letter', {'1':[vertical]}), '1')
        self.assertIsNone(match(vertical, 'digit'))
