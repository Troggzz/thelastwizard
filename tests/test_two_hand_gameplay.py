from collections import defaultdict
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import PropertyMock, patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import pygame as pg
import main
from gesture_control import GestureEvent, GestureController
from test_slot_gestures import hand, path


def casting_hand(count):
    """Raise fingers other than the index, keeping the index bent."""
    points = hand('fist')
    for tip in (12, 16, 20)[:count]:
        x, _ = points[tip]
        points[tip] = (x, .47)
    if count == 4:
        points[4] = hand('thumb')[4]
    return points


class TwoHandPlay(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(main, 'SAVE_PATH', root / 'save.json'))
        self.g = main.Game(two_hands=True)
        self.g.start_new_game()
        self.g.state, self.g.character_intro = 'play', 0.

    def test_default_camera_is_right_draw_only_and_keyboard_still_works(self):
        self.synthetic_camera()
        player = self.g.player
        start = player.x
        with patch.object(self.g, 'cast_spell') as cast:
            self.frames(hand('fist', .24), n=10, handedness=('Left',))
            self.frames(hand('fist', .37), n=15, handedness=('Left',))
            self.assertEqual(player.x, start)
            self.frames(hand('one', .24), n=16, handedness=('Left',))
            self.assertFalse(self.cam.pen.drawing)
            self.frames(casting_hand(3), n=20, handedness=('Right',))
            cast.assert_not_called()
            for i, (x, y) in enumerate(path('Z')):
                pen = hand('one', .32 + .18 * x, .51 + .18 * y)
                self.frames(pen, n=12 if i == 0 else 1, handedness=('Right',))
            self.assertTrue(self.cam.pen.drawing)
            with patch.object(pg.key, 'get_pressed', return_value=defaultdict(bool, {pg.K_d: True})):
                self.game_tick()
            self.assertGreater(player.x, start)
            self.frames(hand('fist', .4), n=8, handedness=('Right',))
            cast.assert_called_once_with('SLOT9')

    def synthetic_camera(self):
        # Only fake camera liveness; landmarks, gesture dispatch and physics are real.
        self.cam = self.g.gesture
        self.now = 1.
        self.enterContext(patch.object(type(self.cam), 'enabled', new_callable=PropertyMock,
                                       return_value=True))
        self.g.enemies.clear()
        self.game_tick()

    def game_tick(self):
        with patch('gesture_control.time.monotonic', return_value=self.now):
            self.g.update(1 / 60)

    def frames(self, *hands, n=1, update=True, handedness=None):
        for _ in range(n):
            self.now += .05
            self.cam.feed_frame(hands, self.now, 640, 480, handedness=handedness)
            if update:
                self.game_tick()

    def draw_z(self):
        for i, (x, y) in enumerate(path('Z')):
            pen = hand('one', .62 + .18 * x, .51 + .18 * y)
            ready_frames = 12 if self.cam.right_draw_only else 7
            self.frames(hand('fist', .24), pen, n=ready_frames if i == 0 else 1)
        return pen

    def test_right_index_is_reserved_for_drawing_not_quick_cast(self):
        self.g.gesture.right_draw_only = False
        self.synthetic_camera()
        with patch.object(self.g, 'cast_spell') as cast:
            for pose in ('one', 'two', 'four'):
                self.frames(hand('fist', .24), hand(pose), n=20)
                cast.assert_not_called()
            for count, key in enumerate(('Q', 'SOUL', 'E', 'R'), start=1):
                self.frames(hand('fist', .24), casting_hand(count), n=20)
                cast.assert_called_with(key)
                self.assertEqual(cast.call_count, count)

    def test_left_moves_and_jumps_while_right_holds_spell(self):
        self.g.gesture.right_draw_only = False
        self.synthetic_camera()
        player = self.g.player
        right = casting_hand(3)
        with patch.object(self.g, 'cast_spell') as cast:
            self.frames(hand('fist', .24), n=6, handedness=('left',))
            start = player.x
            self.frames(right, hand('fist', .31), n=20, handedness=('right', 'left'))
            self.assertGreater(player.x, start)
            cast.assert_called_once_with('E')

            self.assertTrue(player.on_ground)
            self.frames(hand('fist', .31, .48), right, n=8, handedness=('left', 'right'))
            self.assertLess(player.vy, 0)
            self.assertFalse(player.on_ground)
            cast.assert_called_once_with('E')

            self.frames(hand('fist', .31, .48), handedness=('left',))
            self.assertGreater(player.vx, 0)
            last = player.x
            self.frames(right, handedness=('right',))
            self.assertEqual(player.vx, 0.)
            self.assertEqual(player.x, last)
            cast.assert_called_once_with('E')

    def test_right_draws_and_closes_z_without_left_confirmation(self):
        self.g.gesture.right_draw_only = False
        self.synthetic_camera()
        start = self.g.player.x
        with patch.object(self.g, 'cast_spell') as cast:
            self.frames(hand('fist', .24), n=6)
            self.frames(hand('fist', .31), n=6)
            self.assertGreater(self.g.player.x, start)

            pen = self.draw_z()
            self.assertTrue(self.cam.pen.drawing)
            self.assertEqual(self.g.player.vx, 0.)
            cast.assert_not_called()
            self.frames(hand('fist', .33), pen, n=6)
            self.assertGreater(self.g.player.vx, 0.)
            self.frames(hand('fist'), n=8)  # Chốt ngay cả khi không thấy tay trái.
            self.assertFalse(self.cam.pen.drawing)
            cast.assert_called_once_with('SLOT9')

    def test_camera_does_not_use_potions_or_pause(self):
        self.synthetic_camera()
        with patch.object(self.g, 'use_potion') as use:
            self.frames(hand('thumb', .24), hand('thumb'), n=24)
            self.frames(hand('pinky', .24), hand('ok'), n=24)
            self.assertEqual(self.g.state, 'play')
            use.assert_not_called()

    def test_losing_right_hand_cancels_instead_of_casting(self):
        self.synthetic_camera()
        with patch.object(self.g, 'cast_spell') as cast:
            self.draw_z()
            self.assertTrue(self.cam.pen.drawing)
            self.frames(hand('fist', .24), n=13)
            self.assertFalse(self.cam.pen.drawing)
            self.frames(hand('fist', .24), hand('fist'), n=8)
            cast.assert_not_called()

    def test_escape_cancels_draw_and_pause_blocks_right_hand_spells(self):
        self.g.gesture.right_draw_only = False
        self.synthetic_camera()
        with patch.object(self.g, 'cast_spell') as cast:
            self.draw_z()
            self.assertTrue(self.cam.pen.drawing)
            self.g.handle_key(pg.K_ESCAPE)  # First Escape just cancels pen mode.
            self.assertEqual(self.g.state, 'play')
            self.assertFalse(self.cam.pen.drawing)
            self.game_tick()
            cast.assert_not_called()

            # Pause is still available while the pen waits for the hand to lower.
            self.g.handle_key(pg.K_ESCAPE)
            self.game_tick()
            self.assertEqual(self.g.state, 'pause')
            paused_x = self.g.player.x
            self.frames(casting_hand(3), n=25)
            cast.assert_not_called()
            self.assertEqual(self.g.player.x, paused_x)

            self.g.handle_key(pg.K_ESCAPE)
            self.game_tick()
            self.assertEqual(self.g.state, 'play')
            cast.assert_not_called()
            self.frames(n=7)
            self.frames(casting_hand(3), n=20)
            cast.assert_called_once_with('E')

    def test_held_right_pose_does_not_cast_again_after_pause(self):
        self.g.gesture.right_draw_only = False
        self.synthetic_camera()
        with patch.object(self.g, 'cast_spell') as cast:
            self.frames(casting_hand(3), n=20)
            cast.assert_called_once_with('E')
            self.g.handle_key(pg.K_ESCAPE)
            self.game_tick()
            self.frames(casting_hand(3), n=16)
            self.g.handle_key(pg.K_ESCAPE)
            self.game_tick()
            self.frames(casting_hand(3), n=20)
            cast.assert_called_once_with('E')
            self.frames(n=7)
            self.frames(casting_hand(3), n=20)
            self.assertEqual(cast.call_count, 2)

    def test_key_wins_over_duplicate_camera_event(self):
        g = self.g
        self.assertIsInstance(g.gesture, GestureController)
        with patch.object(g, 'use_potion') as use:
            g.handle_key(pg.K_1)
            g.apply_gesture(GestureEvent('potion_hp', 'thumb'))
            use.assert_called_once_with('hp')
        with patch.object(g, 'cast_spell') as cast:
            g.handle_key(pg.K_q)
            g.apply_gesture(GestureEvent('Q', 'one'))
            cast.assert_called_once_with('Q')
            g.camera_focus = False
            g.apply_gesture(GestureEvent('E', 'three'))
            cast.assert_called_once_with('Q')

    def test_merchant_range_and_confirm_once(self):
        g = self.g
        g.campaign.merchant_ready = True
        g.campaign.npc_x = g.player.x + 95
        g.apply_gesture(GestureEvent('interact', 'one'))
        self.assertFalse(g.campaign.shop_open)
        g.campaign.npc_x = g.player.x
        g.apply_gesture(GestureEvent('interact', 'one'))
        self.assertTrue(g.campaign.shop_open)
        with patch.object(g, 'buy_npc_item') as buy:
            g.handle_key(pg.K_RETURN)
            g.handle_key(pg.K_RIGHT)
            g.handle_key(pg.K_RETURN)
            buy.assert_not_called()
            g.render()
            g.handle_key(pg.K_RETURN)
            buy.assert_called_once_with(g.market_index)

    def test_element_confirmation_expires(self):
        g = self.g
        g.state = 'elements'
        with patch.object(g, 'choose_element') as select, patch.object(pg.time, 'get_ticks') as now:
            now.return_value = 1000
            g.handle_key(pg.K_RETURN)
            now.return_value = 4001
            g.handle_key(pg.K_RETURN)
            select.assert_not_called()
            g.handle_key(pg.K_RETURN)
            select.assert_called_once_with('confirm')
