from types import SimpleNamespace
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

import pygame
import camera_preview as hud


class TwoHandHUD(unittest.TestCase):
    def setUp(self):
        self.info = dict(state='running', preview=(b'', 320, 240),
                         digits={'left': [True]*5, 'right': [True]*5},
                         visible_sides=('left', 'right'), progress=.5)
        self.game = SimpleNamespace(gesture=SimpleNamespace(snapshot=lambda: self.info),
                                    state='play', menu_scene=lambda: None,
                                    preview_visible=True, training=True)
        self.surface = pygame.Surface((480, 270))

    def draw(self, font=None):
        text = Mock()
        hud.draw(self.game, self.surface, text, font, Mock())
        return [call.args[1] for call in text.call_args_list]

    def test_mirrored_fingers_and_lost_tracking(self):
        self.assertIn('10', self.draw())
        y = self.game._preview_rect.bottom + 2
        for i in range(5):
            for sign, color in ((-1, hud._LEFT), (1, hud._RIGHT)):
                self.assertEqual(self.surface.get_at((423+sign*(11+i*6), y+10))[:3], color)
        self.info['tracking_live'] = False
        labels = self.draw()
        self.assertIn('–', labels)
        self.assertIn('Dùng phím', labels[-1])
        self.assertEqual(self.surface.get_at((380, y+23)), self.surface.get_at((412, y+10)))

    def test_hidden_hand_is_excluded_and_fist_is_zero(self):
        self.info['visible_sides'] = ('left',)
        self.assertIn('5', self.draw())
        self.info['digits']['left'] = [False]*5
        self.assertIn('0', self.draw())
        self.info['visible_sides'] = ()
        self.assertIn('bàn phím', self.draw()[-1])

    def test_right_hand_mode_draws_only_the_live_camera_frame(self):
        self.game.gesture.right_draw_only = True
        self.info.update(mode='Vẽ', hint='Đang vẽ · F / nắm')
        for visible in (('right',), ()):
            with self.subTest(visible=visible):
                self.info['visible_sides'] = visible
                self.surface.fill((11, 22, 33))
                self.assertEqual(self.draw(), [])
                rect = self.game._preview_rect
                self.assertTrue(rect)
                self.assertEqual(self.surface.get_at((423, rect.bottom + 5))[:3], (11, 22, 33))

    def test_pen_feedback_and_camera_failure(self):
        self.info.update(mode='Vẽ', hint='Vẽ · 1 ngón trái')
        self.assertIn('Esc', self.draw()[-1])
        self.info.update(hint='Nét chưa rõ · Nhả chốt & hạ trỏ phải')
        self.assertIn('Nét chưa rõ', self.draw()[-1])
        self.info.update(state='error')
        self.assertIn('Dùng phím', self.draw()[-1])
        self.assertFalse(self.game._preview_rect)

    def test_small_window_keeps_both_hands_in_pen_instructions(self):
        pygame.font.init()
        font = pygame.font.Font(None, 10)
        with patch.object(pygame.display, 'get_surface', return_value=self.surface):
            self.info.update(mode='Vẽ', hint='Tạm dừng nét')
            self.assertIn('Xòe trái + trỏ phải', self.draw(font)[-1])
            self.info.update(hint='Nét chưa rõ · Nhả chốt & hạ trỏ phải')
            self.assertIn('Hạ trỏ phải', self.draw(font)[-1])

    def test_h_keeps_the_right_hand_camera_frame_without_a_guide(self):
        os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
        os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
        import main

        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(main, 'SAVE_PATH', root / 'save.json'))
        game = main.Game(two_hands=True)
        game.state, game.character_intro = 'play', 0.
        with patch.object(game.gesture, 'snapshot', return_value=self.info), patch.object(hud, '_draw_digits') as guide:
            game.draw_gesture_hud(self.surface)
            original = game._preview_rect.copy()
            self.assertTrue(original)
            guide.assert_not_called()
            game.handle_key(pygame.K_h)
            game.draw_gesture_hud(self.surface)
            self.assertEqual(game._preview_rect, original)
            guide.assert_not_called()
            game.handle_key(pygame.K_h)
            game.draw_gesture_hud(self.surface)
            self.assertEqual(game._preview_rect, original)
            guide.assert_not_called()
