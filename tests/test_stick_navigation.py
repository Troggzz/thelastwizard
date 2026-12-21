"""Replay normalized wrist positions including floating-point boundaries."""
import unittest

from hand_navigation import HandNavigation


class StickNavigation(unittest.TestCase):
    def setUp(self):
        self.nav = HandNavigation()
        self.nav.update((.25, .5), 'open', 0.)

    def frame(self, x, t, y=.5, aspect=1.):
        return self.nav.update((x, y), 'open', t, aspect=aspect)

    def test_exact_edge_and_hold_lock_until_below_three_quarters(self):
        self.frame(.41, .1)
        self.assertIsNone(self.frame(.41, .279)['action'])
        hit = self.frame(.41, .28)
        self.assertEqual((hit['move'], hit['dash_progress'], hit['action']), (1., 1., 'dash_right'))
        for x, t in ((.41, .48), (.37, .61), (.09, .76), (.09, .98)):
            held = self.frame(x, t)
            self.assertTrue(held['dash_locked'])
            self.assertIsNone(held['action'])
        self.assertFalse(self.frame(.3699, 1.)['dash_locked'])
        self.frame(.09, 1.1)
        self.assertIsNone(self.frame(.09, 1.28)['action'])
        self.assertEqual(self.frame(.09, 1.5)['action'], 'dash_left')

    def test_just_short_of_edge_and_steep_diagonals_cancel_pending_dash(self):
        for x, t, y in ((.40999, .15, .5), (.40999, .34, .5), (.41, .39, .5),
                        (.41, .55, .59), (.41, .74, .59), (.41, .79, .5)):
            self.assertIsNone(self.frame(x, t, y)['action'])
        self.assertEqual(self.frame(.41, .97)['action'], 'dash_right')

    def test_real_pixel_angle_in_landscape_and_portrait(self):
        # Displacements of .16w and .12h are shallow enough at 16:9.
        self.frame(.41, .1, .62, 16/9)
        result = self.frame(.41, .28, .62, 16/9)
        self.assertEqual(result['action'], 'dash_right')
        self.assertAlmostEqual(result['stick_y'], (.12*9/16-.045)/(.16-.045))
        self.frame(.25, .4)
        self.frame(.41, .5, .56, 9/16)
        self.assertIsNone(self.frame(.41, .68, .56, 9/16)['action'])

    def test_stick_y_obeys_steering_delay_deadzone_and_limits(self):
        self.assertEqual(self.frame(.25, .11, .3)['stick_y'], 0.)
        self.assertEqual(self.frame(.25, .12, .3)['stick_y'], -1.)
        self.assertEqual(self.frame(.25, .19, .54)['stick_y'], 0.)
        self.assertEqual(self.frame(.25, .3, .84)['stick_y'], 1.)

    def test_interaction_removes_center_without_losing_its_own_timer(self):
        self.frame(.41, .12)
        result = self.nav.update((.41, .52), 'one', .2)
        self.assertIsNone(result['center'])
        self.assertEqual(result['stick_y'], 0.)
        self.assertEqual(self.nav.update((.41, .52), 'one', .95)['action'], 'interact')
        result = self.frame(.41, 1., .52)
        self.assertEqual(result['center'], (.41, .52))
        self.assertEqual(result['move'], 0.)
        self.assertIsNone(self.frame(.41, 1.2, .52)['action'])

    def test_invalid_samples_and_stale_frames_do_not_trigger(self):
        self.frame(.41, .12)
        self.assertIsNone(self.frame(.41, .38)['action'])
        self.assertIsNone(self.frame(.41, .24)['action'])
        self.assertIsNone(self.frame(float('nan'), .5)['center'])
        self.assertIsNone(self.frame(.25, .7, aspect=0.)['center'])
        self.assertEqual(self.frame(.33, .8)['center'], (.33, .5))
