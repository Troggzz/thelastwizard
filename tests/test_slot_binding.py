"""Synthetic landmark replays through the same controller as the webcam."""
import copy
import unittest

from gesture_control import GestureController
from hand_actions import CONFIG, compile_bindings
from test_slot_gestures import hand


class SlotBindingTests(unittest.TestCase):
    def setUp(self):
        self.c = GestureController()
        self.c.set_context(True)
        self.tick = 0

    def feed(self, *hands, n=1):
        for _ in range(n):
            self.tick += 1
            self.c.feed_frame(hands, self.tick * .05, 640, 480)
        return [e.action for e in self.c.poll()]

    def test_pairs_once_no_right_hand_fallback(self):
        # Tổ hợp hai tay cũ chỉ hoạt động trong Phòng tập.
        self.c.set_context(True, training=True)
        left = hand('two', .25)
        for pose, expected in [('one','DRAGON'), ('two','CHAINS'), ('three','SLOT9'),
                               ('four','attack'), ('rock','potion_hp')]:
            right = hand(pose)
            with self.subTest(pose=pose):
                self.assertEqual(self.feed(left, right, n=6), [])
                self.assertGreater(self.c.snapshot()['progress'], 0.)
                self.assertEqual(self.feed(right, left, n=30), [expected])
                self.assertEqual(self.feed(right, n=30), [])
                self.assertEqual(self.feed(n=2), [])
                self.assertEqual(self.feed(right, left, n=15), [])
                self.assertEqual(self.feed(left, n=8), [])
        self.assertEqual(self.feed(hand('one'), n=10), ['Q'])

    def test_cancel_pair_and_menu_priority(self):
        self.c.set_context(True, training=True)
        left, right = hand('two', .25), hand('one')
        self.assertEqual(self.feed(left, right, n=5), [])
        self.assertEqual(self.feed(right, n=20), [])
        self.c.set_context(False, menu='elements')
        self.assertEqual(self.feed(left, right, n=30), [])
        self.c.set_context(True, training=True)
        self.assertEqual(self.feed(left, right, n=5), [])
        self.assertEqual(self.feed(hand('fist', .25), right, n=25), ['Q'])

    def test_navigation_and_interaction_block_spells(self):
        # Khi đi bằng cần trái, tay phải vẫn có thể ra chiêu nhanh; tương tác (trỏ trái) khóa chiêu.
        right = hand('one')
        self.assertEqual(self.feed(hand('fist', .22), right), [])
        self.assertEqual(self.feed(hand('fist', .32), right, n=2), [])
        self.assertEqual(self.c.snapshot()['navigation']['move'], 0.)
        self.assertEqual(self.feed(hand('fist', .32), right, n=8), ['Q'])
        self.assertGreater(self.c.snapshot()['navigation']['move'], 0.)
        self.assertEqual(self.feed(hand('fist', .42), right, n=12), ['dash_right'])
        # Trả về tâm và đợi hồi dịch chuyển 0,85s rồi mới kéo sang trái
        self.assertEqual(self.feed(hand('fist', .22), right, n=18), [])
        self.assertEqual(self.feed(hand('fist', .02), right, n=12), ['dash_left'])
        self.assertEqual(self.feed(hand('fist', .22, .46), right, n=8), ['jump'])
        self.assertEqual(self.feed(hand('one', .25), right, n=25), ['interact'])

    def test_burst_only_after_short_stationary_fist(self):
        self.c.set_context(True, training=True)
        for count, dx, expected in [(2,0,[]), (7,0,['burst']), (15,0,[]), (7,.10,[])]:
            with self.subTest(count=count, dx=dx):
                self.c.reset_input()
                self.assertEqual(self.feed(hand('fist')), [])
                self.assertEqual(self.feed(hand('fist', .74+dx), n=count-1), [])
                self.assertEqual(self.feed(hand('open'), n=12), expected)
        self.assertEqual(self.feed(hand('fist', .25), n=8), [])
        self.assertEqual(self.feed(hand('fist', .36), n=10), [])
        self.assertEqual(self.feed(hand('open', .36), n=12), [])

    def test_config_swaps_hints_and_bindings_together(self):
        config = copy.deepcopy(CONFIG)
        config.pop('presets', None)
        b, z = config['slots'][7], config['slots'][9]
        b['inputs'], z['inputs'] = z['inputs'], b['inputs']
        _, strokes, _, hints = compile_bindings(config)
        self.assertEqual(strokes['L'], 'SLOT9')
        self.assertEqual(hints['Z'], 'Vẽ L')
        b['inputs'] = z['inputs']
        with self.assertRaises(ValueError):
            compile_bindings(config)
        for idx in (3,4):
            config = copy.deepcopy(CONFIG)
            config['slots'][idx]['inputs'] = ['draw.O']
            with self.assertRaises(ValueError):
                compile_bindings(config)

    def test_invalid_config_keeps_keyboard_available(self):
        from unittest.mock import Mock
        from hand_actions import load_config
        for data in ['{', '{}', '[]', 'null']:
            path = Mock()
            path.read_text.return_value = data
            config, bindings, error = load_config(path)
            self.assertIn('gesture-bindings.json', error)
            self.assertTrue(config['hold_votes'])
            self.assertFalse(any(bindings))

    def test_camera_visibility_does_not_disable_gestures(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        import camera_preview
        game = SimpleNamespace(gesture=self.c, preview_visible=False)
        text, panel = Mock(), Mock()
        camera_preview.draw(game, None, text, None, panel)
        self.assertFalse(game._preview_rect)
        text.assert_not_called()
        panel.assert_not_called()
        self.assertEqual(self.feed(hand('one'), n=10), ['Q'])
