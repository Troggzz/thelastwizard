"""Một tay -> camera -> phép V3; không cần webcam hoặc ghi save thật."""
import os
import math
from pathlib import Path
import tempfile
from threading import Event, Thread
import time
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import main
from gesture_control import GestureEvent
from test_solo_hand import hand
from v41_air_spells import SPELL_GUIDES, _GUIDE_PATHS


class SoloV3Integration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        save = patch.object(main, 'SAVE_PATH', Path(tmp.name) / 'save.json')
        save.start()
        self.addCleanup(save.stop)
        self.game = self.g = main.Game()
        self.cam = self.g.gesture
        self.g.start_new_game()
        self.g.state, self.g.character_intro = 'play', 0.
        self.g.enemies.clear()
        self.g.player.mp = self.g.player.max_mp = 500
        self.cam.set_context(True)
        self.now = time.monotonic() - 10

    def sample(self, pose, n=1, **kwargs):
        for _ in range(n):
            self.now += .04
            points = [] if pose is None else [hand(pose, aspect=4/3, **kwargs)]
            self.cam.feed_frame(points, self.now, 640, 480)

    def consume(self):
        with patch('solo_gesture.time.monotonic', return_value=self.now):
            events = self.cam.poll()
        for ev in events:
            self.g.apply_gesture(ev)
        return events

    def spell_mode(self):
        self.sample('pinch', 16)
        self.sample(0, 7)
        self.assertEqual(self.cam.solo.mode, 'spell')

    def test_h_hides_only_guide_and_keeps_camera_box(self):
        import pygame
        self.assertTrue(self.g.preview_visible)
        self.assertTrue(self.g.gesture_guide_visible)
        self.g.handle_key(pygame.K_h)
        self.assertTrue(self.g.preview_visible)
        self.assertFalse(self.g.gesture_guide_visible)
        self.g.handle_key(pygame.K_h)
        self.assertTrue(self.g.gesture_guide_visible)

    def test_joystick_moves_and_jumps(self):
        self.sample(0)
        self.sample(0, 10, dx=.14, dy=-.17)
        self.assertEqual(self.cam._move, 1)
        self.g.player.on_ground = True
        self.assertEqual([ev.action for ev in self.consume()], ['jump'])
        self.assertLess(self.g.player.vy, 0.)
        self.sample(None)
        self.assertEqual(self.cam._move, 0)

    def test_five_finger_counts_call_existing_spells_once(self):
        self.spell_mode()
        with patch.object(self.g, 'cast_spell') as cast:
            for count, key in enumerate(main.journey_spells.SLOTS[:5], 1):
                self.sample(count, 20)
                self.assertEqual([ev.action for ev in self.consume()], [f'slot:{count}'])
                cast.assert_called_with(key)
            self.assertEqual(cast.call_count, 5)

    def test_five_fingers_match_visible_training_slot(self):
        self.g.training, self.g.trial_page = True, 0
        with patch.object(self.g, 'cast_spell') as cast:
            self.g.apply_gesture(GestureEvent('slot:5', 'solo'))
            cast.assert_called_once_with('SWORDS')

    def test_index_stroke_blinks_and_loss_never_casts(self):
        self.spell_mode()
        for i in range(13):
            self.sample(1, dx=i*.018)
        self.sample(0, 6)
        x = self.g.player.x
        self.assertEqual([ev.action for ev in self.consume()], ['rune:blink'])
        self.assertGreater(self.g.player.x, x)
        self.sample(0, 6)
        for i in range(9):
            self.sample(1, dx=i*.018)
        self.sample(None)
        self.sample(0, 6)
        self.assertFalse(self.consume())

    def test_webcam_cannot_open_ui_use_potions_or_replay_after_pause(self):
        self.spell_mode()
        self.sample(3, 10)
        self.cam.set_context(False, menu='pause')
        self.assertFalse(self.consume())
        self.g.state = 'pause'
        self.g.apply_gesture(GestureEvent('rune:blink', 'solo'))
        self.assertEqual(self.g.player.dash_cd, 0.)
        self.g.state = 'play'
        with patch.object(self.g, 'use_potion') as pot, patch.object(self.g, 'interact_npc') as npc:
            for action in ('potion_hp', 'potion_mp', 'interact', 'cmd_settings', 'cmd_pause', 'menu_confirm'):
                self.g.apply_gesture(GestureEvent(action, 'solo'))
            pot.assert_not_called()
            npc.assert_not_called()
        self.assertEqual(self.g.state, 'play')

    def test_six_rune_actions_dispatch(self):
        with patch.object(self.g, 'cast_motion', return_value='') as cast:
            for label, key in (('fire','E'), ('lightning','STORM_SPEAR'), ('ice','FROST'),
                               ('heal','RESTORE'), ('wind','WIND_02')):
                self.g.apply_gesture(GestureEvent('rune:' + label, 'solo'))
                self.assertEqual(cast.call_args.args[0].key, key)

    def test_all_six_strokes_with_landmarks_cast_actual_spells(self):
        g, p = self.g, self.g.player
        expected = {'fire': 'E', 'lightning': 'STORM_SPEAR', 'ice': 'FROST',
                    'heal': 'RESTORE', 'wind': 'WIND_02'}
        for (_, label), vertices in zip(SPELL_GUIDES, _GUIDE_PATHS):
            with self.subTest(label=label):
                self.cam.cancel_input()
                self.spell_mode()
                scale = .0028
                x0, y0 = vertices[0]
                self.sample(1)
                for (x1, y1), (x2, y2) in zip(vertices, vertices[1:]):
                    steps = max(1, math.ceil(math.hypot(x2-x1, y2-y1)*scale/.014))
                    for i in range(1, steps+1):
                        self.sample(1, dx=(x1+(x2-x1)*i/steps-x0)*scale,
                                    dy=(y1+(y2-y1)*i/steps-y0)*scale)
                self.sample(0, 6)
                p.hp = p.max_hp / 2
                mp, pos = p.mp, p.x
                self.assertEqual([ev.action for ev in self.consume()], [f'rune:{label}'])
                if label == 'blink':
                    self.assertNotEqual(p.x, pos)
                else:
                    self.assertEqual(g.last_cast_key, expected[label])
                    self.assertLess(p.mp, mp)
                    if label == 'heal':
                        self.assertGreater(p.hp, p.max_hp / 2)

    def test_slow_dtw_does_not_block_poll_and_cannot_cast_after_pause(self):
        self.spell_mode()
        for i in range(13):
            self.sample(1, dx=i*.018)
        entered, release, responsive = Event(), Event(), Event()

        def waiting_match(_):
            entered.set()
            release.wait(4)
            return 'blink'

        def pause():
            self.cam.snapshot()
            self.cam.set_context(False, menu='pause')
            responsive.set()

        sender = Thread(target=self.sample, args=(0, 6), daemon=True)
        reader = Thread(target=pause, daemon=True)
        with patch('solo_gesture.recognize_spell', side_effect=waiting_match):
            sender.start()
            try:
                self.assertTrue(entered.wait(1))
                reader.start()
                self.assertTrue(responsive.wait(1), 'DTW giữ khóa của luồng game')
            finally:
                release.set()
                sender.join(2)
                if reader.ident is not None:
                    reader.join(2)
        self.cam.set_context(True)
        self.assertFalse(self.consume())
