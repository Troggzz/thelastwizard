"""Handedness from a mirrored camera must win over screen position."""
import unittest

from gesture_control import GestureController
from test_slot_gestures import hand


class TwoHandRolesTests(unittest.TestCase):
    def test_crossed_hands_keep_physical_roles(self):
        ctl = GestureController()
        ctl.set_context(True)
        for frame in range(12):
            ctl.feed_frame([hand('two', .25), hand('fist', .73)],
                           frame / 20, 640, 480, handedness=['Right', 'Left'])
        digits = ctl.snapshot()['digits']
        self.assertEqual(sum(digits['left']), 0)
        self.assertEqual(sum(digits['right']), 2)

    def test_only_labelled_left_cannot_become_casting_hand(self):
        ctl = GestureController()
        ctl.set_context(True)
        for frame in range(16):
            ctl.feed_frame([hand('thumb', .72)], frame / 20, 640, 480, handedness=['Left'])
            self.assertNotIn('potion_hp', [event.action for event in ctl.poll()])
        self.assertFalse(any(ctl.snapshot()['digits']['right']))
