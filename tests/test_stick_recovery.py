"""Replay synthetic 21-point landmarks through the live control path."""
import unittest

from gesture_control import GestureController, GestureEvent
from test_slot_gestures import hand, path


class StickRecovery(unittest.TestCase):
    def setUp(self):
        self.c = GestureController()
        self.c.set_context(True)
        self.tick = 0

    def feed(self, *hands, n=1, size=(640, 480)):
        for _ in range(n):
            self.tick += 1
            self.c.feed_frame(hands, self.tick*.05, *size)
        return self.c.snapshot()['navigation']

    def test_noisy_grip_and_true_point(self):
        noisy = hand('fist', .25)
        noisy[12] = (.25, .52)  # Middle finger barely past its second joint.
        center = self.feed(noisy, n=5)['center']
        self.assertIsNotNone(center)
        noisy = hand('fist', .36)
        noisy[8] = (.33, .525)
        steer = self.feed(noisy, n=4)
        self.assertEqual(steer['center'], center)
        self.assertGreater(steer['move'], .4)
        self.feed(hand('one', .36), n=17)
        self.assertEqual(self.c.poll(), [GestureEvent('interact', 'navigation')])

    def test_crossing_midline_keeps_drag_and_does_not_steal_spell_hand(self):
        other = hand('one', .73)
        center = self.feed(hand('fist', .39), other, n=5)['center']
        for x in (.45, .49, .51, .54, .58, .6, .61, .62, .63):
            hands = [hand('fist', x), other]
            if self.tick % 2:
                hands.reverse()
            info = self.feed(*hands)
            self.assertEqual(info['center'], center)
            self.assertGreater(info['move'], 0.)
        self.assertIn(GestureEvent('dash_right', 'navigation'), self.c.poll())
        self.assertEqual(self.feed(other, n=2)['move'], 0.)
        self.assertEqual(self.feed(hand('fist', .61), other, n=7)['center'], center)
        self.assertFalse(self.c.poll())

    def test_dropouts_stop_now_break_dash_charge_and_expire_calibration(self):
        center = self.feed(hand('fist', .22), n=4)['center']
        edge = hand('fist', .41)
        self.assertGreater(self.feed(edge, n=4)['dash_progress'], .6)
        pause = self.feed(n=2)
        self.assertEqual((pause['move'], pause['dash_progress']), (0., 0.))
        self.assertEqual(self.feed(edge, n=3)['center'], center)
        self.assertFalse(self.c.poll())
        self.feed(edge, n=3)
        self.assertEqual(self.c.poll(), [GestureEvent('dash_right', 'navigation')])
        self.feed(n=2)
        self.assertTrue(self.feed(edge, n=6)['dash_locked'])
        self.assertFalse(self.c.poll())
        self.assertIsNone(self.feed(n=5)['center'])
        fresh = self.feed(edge, n=5)
        self.assertNotEqual(fresh['center'], center)
        self.assertEqual(fresh['move'], 0.)

    def test_radial_response_uses_pixels_and_ramps_up(self):
        for size in ((1280, 720), (480, 640)):
            self.c.reset_input()
            self.feed(hand('fist', .23), n=5, size=size)
            diagonal = hand('fist', .31, .68+.08*size[0]/size[1])
            first = self.feed(diagonal, size=size)
            last = self.feed(diagonal, n=4, size=size)
            self.assertAlmostEqual(first['move'], first['stick_y'])
            self.assertGreater(last['move'], first['move'])
            self.assertEqual(self.feed(hand('fist', .23), size=size)['move'], 0.)

    def test_steering_filters_while_settling_and_waits_to_move(self):
        self.feed(hand('fist', .24))
        self.assertEqual(self.feed(hand('fist', .39), n=2)['move'], 0.)
        self.assertGreater(self.feed(hand('fist', .39))['move'], .8)

    def test_selection_can_be_released_by_a_definite_rest_before_upgrading(self):
        self.c.set_context(False, menu='elements')
        left = hand('one', .24)
        self.feed(left, n=9)
        self.c.set_context(True)
        self.feed(left, n=6)
        self.assertFalse(self.c.poll())
        self.feed(hand('fist', .24))
        self.feed(left, n=18)
        self.assertEqual(self.c.poll(), [GestureEvent('interact', 'navigation')])

    def test_camera_height_sets_full_travel_and_dash_threshold(self):
        for size in ((1280, 720), (640, 480), (480, 640)):
            self.c.reset_input()
            self.feed(hand('fist', .18), n=5, size=size)
            ratio = size[1]/size[0]
            near = self.feed(hand('fist', .18+.2*ratio), n=15, size=size)
            self.assertGreater(near['move'], .9)
            self.assertLess(near['move'], 1.)
            self.assertFalse(self.c.poll())
            self.feed(hand('fist', .18+.22*ratio), n=6, size=size)
            self.assertEqual(self.c.poll(), [GestureEvent('dash_right', 'navigation')])

    def test_custom_market_pose_cannot_trigger_settings_or_back_on_entry(self):
        self.c.set_menu_poses({'fist':'fist', 'one':'one', 'open':'open', 'three':'cmd_settings'})
        for raw in ('open', 'three'):
            self.c.set_poses(dict(self.c.DEFAULT_POSES, one=raw, **{raw:'one'}))
            self.feed(hand('fist', .25), n=7)
            self.feed(hand(raw, .25), n=18)
            self.assertEqual(self.c.poll(), [GestureEvent('interact', 'navigation')])
            self.c.set_context(False, menu='market')
            self.feed(hand(raw, .25), n=26)
            self.assertFalse(self.c.poll())
            self.c.set_context(True)

    def test_swaps_steer_interact_pair_and_hold_with_independent_right_tokens(self):
        self.c.set_context(True, training=True)
        poses = dict(self.c.DEFAULT_POSES, fist='one', one='fist', three='two', two='cmd_pause')
        self.c.set_poses(poses)
        self.feed(hand('one', .2), n=5)
        self.c.set_poses(poses)
        self.assertGreater(self.feed(hand('one', .31), n=3)['move'], 0.)
        self.feed(hand('fist', .27), n=18)
        self.assertEqual(self.c.poll(), [GestureEvent('interact', 'navigation')])
        self.feed(hand('three', .25), hand('two'), n=15)
        self.assertEqual([e.token for e in self.c.poll()], ['pair.two'])
        self.feed(n=7)
        self.feed(hand('one'), n=10)
        self.assertEqual([e.token for e in self.c.poll()], ['hold.one'])
        self.feed(n=7)
        self.feed(hand('thumb'), n=13)
        self.assertEqual([e.token for e in self.c.poll()], ['motion.heal'])

    def test_drawing_swaps_open_and_thumb_and_reports_the_exact_stroke(self):
        self.c.set_poses(dict(self.c.DEFAULT_POSES, open='thumb', thumb='open'))
        for i, (x, y) in enumerate(path('Z')):
            pen = hand('one', .62+.18*x, .51+.18*y)
            self.feed(hand('thumb', .25), pen, n=7 if i == 0 else 1)
        self.assertTrue(self.c.pen.drawing)
        self.feed(hand('one', .25), pen, n=8)
        self.assertEqual([e.token for e in self.c.poll()], ['draw.Z'])

    def test_auxiliary_commands_block_spells_and_do_not_repeat_across_menus(self):
        for raw, scene in [('three', 'pause'), ('rock', 'quick')]:
            self.c.set_poses(dict(self.c.DEFAULT_POSES, three='cmd_pause', rock='cmd_quick'))
            self.c.set_menu_poses({'fist': 'fist', raw: 'cmd_save', 'one': 'one', 'open': 'open'})
            left = hand(raw, .25)
            self.feed(left, hand('one'), n=9)
            self.assertFalse(self.c.poll())
            self.feed(left, hand('one'), n=20)
            self.assertEqual(self.c.poll(), [GestureEvent('cmd_'+scene, 'navigation')])
            self.feed(n=2)
            self.feed(left, n=16)
            self.assertFalse(self.c.poll())
            self.c.set_context(False, menu=scene)
            self.feed(left, n=20)
            self.assertFalse(self.c.poll())
            self.c.set_context(True)
            self.feed(n=1)
            self.feed(left, n=20)
            self.assertFalse(self.c.poll())
            self.feed(hand('fist', .25), n=6)
            self.feed(left, n=12)
            self.assertEqual(self.c.poll(), [GestureEvent('cmd_'+scene, 'navigation')])
