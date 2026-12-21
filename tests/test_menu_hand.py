"""Replay the same classified wrist samples consumed by the live menu."""
import json
from pathlib import Path
import unittest

from gesture_control import GestureController


SAMPLES = json.loads((Path(__file__).parent / 'fixtures/menu_hand.json').read_text(encoding='utf8'))


class MenuHandTests(unittest.TestCase):
    def setUp(self):
        self.controller = GestureController()
        self.controller.set_context(False, menu='menu')
        self.tick = 0

    def frames(self, count, hands, **kwargs):
        for _ in range(count):
            self.controller.feed_menu_frame(hands, self.tick*SAMPLES['dt'], **kwargs)
            self.tick += 1
        return self.controller.snapshot()['menu']

    def play(self, *names):
        for name in names:
            for count, x, y, pose in SAMPLES['clips'][name]:
                self.frames(count, [(x, y, pose)])
        return self.events()

    def events(self):
        return [e.action for e in self.controller.poll()]

    def test_swipe_once_per_outward_motion(self):
        self.assertEqual(self.play('left','left','right'), ['menu_left','menu_left','menu_right'])
        self.assertEqual(self.play('point','right','point'), ['menu_select','menu_right','menu_select'])

    def test_selection_expires_and_hold_cannot_confirm(self):
        self.assertEqual(self.play('point'), ['menu_select'])
        self.assertTrue(self.controller.snapshot()['menu']['pending'])
        info = self.frames(65, [(.45,.55,'one')])
        self.assertFalse(info['pending'])
        self.assertEqual(self.events(), [])
        self.assertEqual(self.play('confirm'), ['menu_select','menu_confirm'])
        self.frames(60, [(.45,.55,'one')])
        self.assertEqual(self.events(), [])

    def test_fist_preserves_ownership_against_second_hand(self):
        first = (.45,.55,'fist')
        second = (.84,.55,'one')
        self.frames(12, [first, second])
        self.frames(12, [second, first])
        self.assertEqual(self.events(), [])
        self.frames(8, [(.85,.55,'fist'),(.46,.56,'one')])
        self.assertEqual(self.events(), ['menu_select'])

    def test_lost_hand_is_not_release_and_breaks_hold(self):
        self.frames(4, [(.45,.55,'one')])
        self.frames(2, [])
        self.frames(4, [(.45,.55,'one')])
        self.assertEqual(self.events(), [])
        self.frames(8, [(.45,.55,'one')])
        self.frames(1, [(.45,.55,'fist')])
        self.frames(12, [])
        self.frames(12, [(.45,.55,'one')])
        self.assertEqual(self.events(), ['menu_select'])
        self.assertFalse(self.controller.snapshot()['menu']['pending'])

    def test_little_finger_progress_and_back_once(self):
        self.assertEqual(self.play('point'), ['menu_select'])
        info = self.frames(13, [(.45,.55,'pinky')])
        self.assertGreater(info['progress'], .5)
        self.assertIn('út', info['prompt'])
        self.assertEqual(self.events(), [])
        self.frames(30, [(.45,.55,'pinky')])
        self.assertEqual(self.events(), ['menu_back'])
        self.assertFalse(self.controller.snapshot()['menu']['pending'])

    def test_story_suppresses_other_actions_and_requires_release_between_pages(self):
        self.controller.set_context(False, menu='story')
        self.assertEqual(self.play('right','back','point'), ['story_next'])
        self.frames(30, [(.45,.55,'one')])
        self.assertEqual(self.events(), [])
        self.assertEqual(self.play('point'), ['story_next'])
        self.controller.set_context(False, menu='element')
        self.frames(15, [(.45,.55,'one')])
        self.assertEqual(self.events(), [])
        self.assertEqual(self.play('confirm'), ['menu_select','menu_confirm'])

    def test_context_change_discards_old_frames_and_pending_events(self):
        old_version = self.controller._context_version
        self.frames(8, [(.45,.55,'one')])
        self.controller.set_context(True)
        self.assertEqual(self.play('confirm','left','back'), [])
        self.controller.set_context(True, True)
        self.frames(8, [(.45,.55,'one')])
        self.frames(8, [(.45,.55,'fist')])
        self.frames(8, [(.45,.55,'one')], version=old_version)
        self.assertEqual(self.events(), [])
        self.assertEqual(self.play('point'), ['menu_select'])
        self.controller.reset_menu()
        self.assertEqual(self.play('point'), ['menu_select'])

    def test_swipe_immediately_after_selection_cancels_and_ignores_return(self):
        self.frames(6, [(.45,.55,'one')])
        self.assertEqual(self.events(), ['menu_select'])
        for x in (.49, .55, .61, .66):
            self.frames(1, [(x,.55,'fist')])
        info = self.frames(7, [(.66,.55,'fist')])
        self.assertFalse(info['pending'])
        for x in (.61, .54, .49, .45):
            self.frames(1, [(x,.55,'fist')])
        self.frames(9, [(.45,.55,'fist')])
        self.assertEqual(self.events(), ['menu_right'])
        self.assertEqual(self.play('point'), ['menu_select'])

    def test_open_swipe_and_return_are_not_a_stationary_back_hold(self):
        self.frames(14, [(.45,.55,'open')])
        for x in (.49, .55, .61, .66, .61, .54, .49, .45):
            self.frames(1, [(x,.55,'open')])
        self.frames(5, [(.45,.55,'open')])
        self.assertEqual(self.events(), ['menu_right'])

    def test_lowered_finger_during_swipe_counts_as_release(self):
        self.assertEqual(self.play('point'), ['menu_select'])
        for x in (.49, .55, .61, .66, .66, .61, .54, .49):
            self.frames(1, [(x,.55,'fist')])
        self.frames(9, [(.45,.55,'one')])
        self.assertEqual(self.events(), ['menu_right', 'menu_select'])
