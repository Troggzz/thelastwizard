import unittest
import kit_path
from gesture_kit.lab import CARDS, Reader, rehearsal, Trial

class FlowTests(unittest.TestCase):
    def test_every_lesson_via_landmarks(self):
        self.assertEqual(len(CARDS),158)
        for key,card in CARDS.items():
            with self.subTest(key=key):
                reader=Reader(card,0)
                for i,(hands,eyes) in enumerate(rehearsal(card)):
                    hit=reader.update(hands,i*.05,eyes)
                    if hit: break
                self.assertEqual(hit,key,reader.hint)

    def test_wrong_second_and_disabled(self):
        r=Reader(CARDS['letters_LC'],0)
        frames=list(rehearsal(CARDS['L']))+list(rehearsal(CARDS['Z']))
        hits=[r.update(h,i*.05,e) for i,(h,e) in enumerate(frames)]
        self.assertIn('Sai bước 2/2',next(x for x in hits if x))
        r=Reader(CARDS['open'],0,disabled={'open'})
        self.assertFalse(any(r.update(h,i*.05,e) for i,(h,e) in enumerate(rehearsal(CARDS['open']))))

    def test_ten_trials(self):
        a=Trial(CARDS['fist'],0)
        self.assertFalse(a.update([],1,None))
        now=0
        for key in ['fist']*8+['open',None]:
            now=a.start+.01
            if key:
                for h,e in rehearsal(CARDS[key]):
                    now+=.05
                    a.update(h,now,e)
            else: a.update([],now+9,None)
        self.assertTrue(a.done)
        self.assertEqual(a.answers,['fist']*8+['open',None])
