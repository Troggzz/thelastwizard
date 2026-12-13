import unittest

from campaign import Campaign, CHAPTERS, MIDPOINTS, GATE_LINES


class DialogueSkipTests(unittest.TestCase):
    def test_skip_preserves_the_next_line_and_does_not_repeat_encounters(self):
        for area in range(4):
            with self.subTest(area=area):
                c = Campaign()
                c.begin(area)
                c.tick(c.remaining - .01)
                self.assertTrue(c.skip_line())
                c.tick(.02)
                self.assertEqual(c.current['text'], CHAPTERS[area][2])
                self.assertGreater(c.remaining, 2)
                self.assertTrue(c.skip_line())
                self.assertFalse(c.intro_safe)
                self.assertFalse(c.skip_line())
                c.on_progress(area, 1500, 2800)
                self.assertEqual(c.current['text'], MIDPOINTS[area])
                c.skip_line()
                c.on_progress(area, 100, 2800)
                c.on_progress(area, 1500, 2800)
                self.assertIsNone(c.current)
                c.on_progress(area, 2300, 2800, True)
                self.assertTrue(c.skip_line())
                c.on_progress(area, 2300, 2800, True)
                self.assertFalse(c.skip_line())

    def test_final_answer_survives_skip_and_gate_stays_interactive(self):
        c = Campaign()
        c.after_boss(3, 2800)
        self.assertTrue(c.skip_line())
        self.assertEqual(c.current['anchor'], 'player')
        self.assertTrue(c.skip_line())
        self.assertEqual(c.current['text'], GATE_LINES[3])
        self.assertTrue(c.skip_line())
        self.assertEqual(c.remaining, 0)
        self.assertTrue(c.toggle_shop(c.npc_x))
        self.assertTrue(c.skip_line())
        self.assertTrue(c.shop_open)
        self.assertTrue(c.merchant_ready)
