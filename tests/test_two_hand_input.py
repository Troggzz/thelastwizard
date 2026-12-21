"""Synthetic regressions for the mirrored two-hand controller, no webcam needed."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gesture_control import GestureController
from test_slot_gestures import hand


class TwoHandInputTests(unittest.TestCase):
    def setUp(self):
        self.controller = GestureController()
        self.controller.set_context(True)
        self.tick = 0

    def frames(self, *hands, n=1):
        for _ in range(n):
            self.tick += 1
            self.controller.feed_frame(hands, self.tick / 20, 640, 480)
        return [ev.action for ev in self.controller.poll()]

    def test_counts_and_order(self):
        poses = ['fist', 'one', 'two', 'three', 'four', 'open']
        for count in range(11):
            left, right = hand(poses[min(count, 5)], .25), hand(poses[max(0, count-5)])
            for pair in [(left, right), (right, left)]:
                self.frames(*pair, n=4)
                info = self.controller.snapshot()
                self.assertEqual(info['digit_total'], count)
                self.assertEqual(sum(info['digits']['left']), min(count, 5))
        self.frames()
        self.assertIsNone(self.controller.snapshot()['digit_total'])

    def test_pinch_cannot_spend_potion_or_steer(self):
        pinch = hand('fist', .25)
        pinch[4] = pinch[8] = (.22, .55)
        self.assertEqual(self.frames(pinch, n=18), [])
        self.assertIsNone(self.controller.nav.center)
        self.assertEqual(self.controller.snapshot()['gesture'], 'pinch')

    def test_held_potion_with_one_frame_dropout(self):
        self.assertEqual(self.frames(hand('thumb'), n=12), ['potion_hp'])
        self.frames()
        self.assertEqual(self.frames(hand('thumb'), n=20), [])
        self.frames(n=5)
        self.assertEqual(self.frames(hand('thumb'), n=12), ['potion_hp'])

    def test_lost_either_hand_or_duplicate_wrist_cancels_drawing(self):
        for case, remaining in (
            ('left missing', (hand('one'),)),
            ('right missing', (hand('open', .24),)),
            ('duplicate wrist', (hand('one'), hand('one', .65))),
        ):
            with self.subTest(case=case):
                self.controller.cancel_input()
                self.frames(hand('open', .24), hand('one'), n=8)
                self.assertTrue(self.controller.pen.drawing)
                self.assertEqual(self.frames(*remaining, n=16), [])
                self.assertFalse(self.controller.pen.drawing)
                self.assertEqual(self.controller.pen.points, [])

    def test_offline_model_and_camera_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            camera = GestureController(model_dir=Path(directory))
            self.assertFalse(camera._ensure_model())
            self.assertEqual(camera.state, 'error')
        self.frames(hand('open', .24), hand('one'), n=8)
        with patch.object(self.controller, '_ensure_model', return_value=True), patch(
                'gesture_control.Camera.frames', side_effect=PermissionError()):
            self.controller._run()
        self.assertEqual(self.controller.state, 'error')
        self.assertFalse(self.controller.pen.busy)
        self.assertIsNone(self.controller.snapshot()['digit_total'])
