"""Replay merchant gestures without a camera, game window or save file."""
import unittest

from hand_navigation import HandNavigation
from gesture_control import GestureController, GestureEvent


class MerchantHandTests(unittest.TestCase):
    wrist = (.24, .60)

    def setUp(self):
        self.nav = HandNavigation()
        self.nav.set_shop(True)

    def frame(self, gesture, when):
        return self.nav.update(self.wrist, gesture, when)

    def test_losing_tracking_or_brief_miscounts_cannot_spend_twice(self):
        self.frame('open', 0.)
        self.frame('two', .2)
        self.assertEqual(self.frame('two', 1.)['action'], 'buy_2')
        for i, noise in enumerate(['three', 'open', None, 'fist']):
            t = 2. + i
            self.frame(noise, t)
            self.frame('two', t + .04)
            self.assertIsNone(self.frame('two', t + .8)['action'])
        self.nav.update(None, None, 6.)
        self.frame('two', 6.1)
        self.assertIsNone(self.frame('two', 7.)['action'])
        self.frame('open', 7.1)
        self.frame('two', 7.3)
        self.assertEqual(self.frame('two', 8.1)['action'], 'buy_2')

    def test_each_slot_reports_hold_and_can_close_without_another_purchase(self):
        for i, pose in enumerate(('one', 'two', 'three', 'four'), 1):
            t = i * 2.
            self.frame('open', t)
            self.frame(pose, t + .2)
            state = self.frame(pose, t + .55)
            self.assertAlmostEqual(state['progress'], .5)
            self.assertEqual(state['pending'], f'buy_{i}')
            self.assertIsNone(state['action'])
            self.assertEqual(self.frame(pose, t + 1.)['action'], f'buy_{i}')
        self.frame('thumb', 10.)
        self.assertEqual(self.frame('thumb', 10.8)['action'], 'close_shop')
        self.nav.set_shop(False)
        self.assertEqual(self.nav.update((.36, .55), 'open', 11.)['move'], 0.)

    def test_context_change_discards_pending_commands_and_preview_state(self):
        controller = GestureController()
        controller.set_context(True, True)
        controller._events.append(GestureEvent('buy_1', 'navigation'))
        controller._nav_info = {'pending': 'buy_1', 'progress': .8}
        controller.set_context(True, False)
        self.assertEqual(controller.poll(), [])
        self.assertFalse(controller.snapshot()['navigation'])
