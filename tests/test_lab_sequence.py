import unittest
import kit_path
from gesture_kit.sequence_lab import LEGACY_STROKES, LEGACY_COMBOS, COMBOS, SequenceSession

class SequenceTests(unittest.TestCase):
    def test_verified_legacy_totals_and_unique_pairs(self):
        self.assertEqual(len(LEGACY_STROKES),30)
        self.assertEqual(len(LEGACY_COMBOS),38)
        pairs=[tuple(step['id'] for step in item['steps']) for item in COMBOS]
        self.assertEqual(len(pairs),len(set((item['id'],tuple(step['mode'] for step in item['steps'])) for item in COMBOS)))

    def test_required_chains_are_declared(self):
        pairs={tuple((step['id'],step['mode']) for step in item['steps']) for item in COMBOS}
        for sequence in [('L','letter','C','letter'),('S','letter','Z','letter'),
                         ('triangle','shape','circle','shape'),('square','shape','line','shape'),
                         ('L','letter','triangle','shape')]:
            self.assertIn(((sequence[0],sequence[1]),(sequence[2],sequence[3])),pairs)

    def test_countdown_reports_wrong_step_without_advancing(self):
        item=next(c for c in COMBOS if c['id']=='letter_L_shape_triangle')
        session=SequenceSession(timeout=2)
        session.start(item,0)
        wrong=session.feed('S','letter',.5)
        self.assertEqual((wrong['step'],wrong['message']),(1,'Sai bước 1/2'))
        first=session.feed('L','letter',1)
        self.assertEqual((first['step'],first['message']),(2,'Đúng bước 1/2 · còn 2,0 giây'))
        timed=session.update(3.1)
        self.assertEqual((timed['step'],timed['message']),(2,'Hết giờ bước 2/2'))

    def test_wrong_mode_does_not_alias_digit_and_letter(self):
        item=next(c for c in COMBOS if c['id']=='letters_SZ')
        session=SequenceSession(); session.start(item,0)
        result=session.feed('5','digit',.3)
        self.assertEqual(result['message'],'Sai bước 1/2')
        self.assertEqual(result['step'],1)

    def test_mixed_combos_and_group_eight_cards(self):
        self.assertTrue(any(c['id']=='pose_then_action' for c in COMBOS))
        self.assertTrue(any(c['id']=='drawing_then_action' for c in COMBOS))
        self.assertTrue(any(c['id']=='left_hold_right_draw' for c in COMBOS))
        self.assertEqual(sum(c['group']==7 for c in COMBOS if c['id'] in {'pose_then_action','drawing_then_action','left_hold_right_draw'}),0)
