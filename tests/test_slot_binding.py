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
        left, right = hand('two', .25), hand('one')
        self.assertEqual(self.feed(left, right, n=5), [])
        self.assertEqual(self.feed(right, n=20), [])
        self.c.set_context(False, menu='elements')
        self.assertEqual(self.feed(left, right, n=30), [])
        self.c.set_context(True)
        self.assertEqual(self.feed(left, right, n=5), [])
        self.assertEqual(self.feed(hand('fist', .25), right, n=25), [])

    def test_navigation_and_interaction_block_spells(self):
        right = hand('one')
        self.assertEqual(self.feed(hand('fist', .22), right), [])
        self.assertEqual(self.feed(hand('fist', .32), right, n=2), [])
        self.assertEqual(self.c.snapshot()['navigation']['move'], 0.)
        self.assertEqual(self.feed(hand('fist', .32), right, n=4), [])
        self.assertGreater(self.c.snapshot()['navigation']['move'], 0.)
        self.assertEqual(self.feed(hand('fist', .42), right, n=12), ['dash_right'])
        self.assertEqual(self.feed(hand('fist', .22), right, n=6), [])
        self.assertEqual(self.feed(hand('fist', .02), right, n=12), ['dash_left'])
        self.assertEqual(self.feed(hand('fist', .22, .46), right, n=8), ['jump'])
        self.assertEqual(self.feed(hand('one', .25), right, n=25), ['interact'])

    def test_burst_only_after_short_stationary_fist(self):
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
        b, z = config['slots'][7], config['slots'][9]
        b['inputs'], z['inputs'] = z['inputs'], b['inputs']
        _, _, pairs, hints = compile_bindings(config)
        self.assertEqual(pairs['one'].action, 'SLOT9')
        self.assertEqual(hints['Z'], '2T + 1P')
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

    def test_legend_displays_ten_slots_and_required_levels(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        import gesture_legend
        import hand_actions
        g = SimpleNamespace(training=False, player=SimpleNamespace(level=1))
        def draw():
            labels = []
            def text(surface, value, x, y, color, font):
                self.assertTrue(309 <= x < 476 and 62 <= y < 143)
                labels.append(value)
            gesture_legend.draw(g, None, text, None, lambda *args: None)
            return labels
        labels = draw()
        self.assertIn('V ngược', labels)
        for key, hint in hand_actions.SLOT_HINTS.items():
            self.assertIn(key, labels)
            self.assertIn(hint, labels)
        for level in (2,3,4,5,7):
            self.assertIn(f'C{level}', labels)
        g.training = True
        with patch.object(gesture_legend.training, 'is_journey', return_value=True):
            self.assertIn('2T + 3P', draw())
            self.assertNotIn('C7', draw())
        with patch.object(gesture_legend.training, 'is_journey', return_value=False):
            self.assertIn('Nắm rồi xòe', draw())
