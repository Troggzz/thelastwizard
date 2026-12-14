import random
import unittest

import kit_path
from gesture_kit.shapes_lab import CARDS
from gesture_kit.paths_lab import CARDS as ALL, match


class ShapeTests(unittest.TestCase):
    def test_all_shape_cards_replay_with_noise(self):
        rng = random.Random(611)
        self.assertEqual(len(CARDS), 23)
        self.assertEqual(len({c['id'] for c in CARDS}), len(CARDS))
        for card in CARDS:
            with self.subTest(shape=card['id']):
                self.assertEqual(card['group'], 6)
                self.assertEqual(card['mode'], 'shape')
                self.assertTrue(card['steps'] and card['error'])
                self.assertEqual(len(card['path']),65)
                noisy = [(x+rng.uniform(-.001,.001),y+rng.uniform(-.001,.001))
                         for x,y in card['path']]
                self.assertEqual(match(noisy,'shape'),card['id'])
                self.assertEqual(match(noisy[::-1],'shape'),card['id'])
                self.assertIsNone(match(noisy, 'letter', enabled=[card['id']]))
                self.assertIsNone(match(noisy, 'digit', enabled=[card['id']]))

    def test_confusable_modes_are_exclusive(self):
        circle=next(c['path'] for c in CARDS if c['id']=='circle')
        self.assertEqual(match(circle,'shape'),'circle')
        self.assertEqual(match(circle,'letter'),'O')
        self.assertEqual(match(circle,'digit'),'0')
        glyphs={c['id']:c['path'] for c in ALL}
        for a,b in [('O','0'),('S','5'),('Z','2')]:
            self.assertEqual(match(glyphs[a],'letter'),a)
            self.assertEqual(match(glyphs[b],'digit'),b)
            self.assertIsNone(match(glyphs[a],'digit',enabled=[a]))

    def test_accidental_and_short_shapes_reject(self):
        for path in [[],[(.4,.4)]*45,[(i/500,0) for i in range(20)],
                     [(float('nan'),0)]*30,[(0,0),(1,1)]*30]:
            self.assertIsNone(match(path,'shape'))

    def test_documented_extra_shape_ids(self):
        ids={c['id'] for c in CARDS}
        self.assertTrue({'diagonal','backslash','check','left','right','CARET'} <= ids)


if __name__ == '__main__':
    unittest.main()
