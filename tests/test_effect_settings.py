import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import main as m


class EffectSettings(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(m, 'SAVE_PATH', root/'save.json'))
        self.path = root/'settings.json'

    def test_f8_persists_across_launches_and_preserves_other_preferences(self):
        self.path.write_text('{"volume": 0.5}')
        game = m.Game()
        self.assertFalse(game.fire.reduced)
        game.handle_key(m.pygame.K_F8)
        self.assertTrue(m.Game().fire.reduced)
        game.handle_key(m.pygame.K_F8)
        self.assertFalse(m.Game().fire.reduced)
        self.assertEqual(json.loads(self.path.read_text())['volume'], .5)
        self.assertFalse(m.SAVE_PATH.exists())

    def test_hand_settings_keyboard_and_mouse_share_persistent_level(self):
        game = m.Game()
        self.assertEqual(game.hand_fx_level, 1)
        game.handle_mouse_click(m.HAND_FX_BUTTON.center)
        self.assertEqual(game.hand_fx_level, 2)
        game.state = 'pause'
        for level, box in enumerate(m.HAND_FX_OPTIONS):
            game.handle_mouse_click(box.center)
            self.assertEqual(game.state, 'pause')
            self.assertEqual(game.gesture.hand_fx_level, level)
        game.handle_key(m.pygame.K_F7)
        game.handle_key(m.pygame.K_F8)
        restarted = m.Game()
        self.assertEqual(restarted.gesture.hand_fx_level, 0)
        self.assertTrue(restarted.gesture.reduced_motion)
        self.assertFalse(m.SAVE_PATH.exists())

    def test_invalid_hand_setting_defaults_to_light(self):
        self.path.write_text('{"hand_fx_level": -1}')
        self.assertEqual(m.Game().gesture.hand_fx_level, 1)

    def test_invalid_preferences_are_preserved(self):
        self.path.write_text('[')
        game = m.Game()
        game.handle_key(m.pygame.K_F8)
        self.assertTrue(game.fire.reduced)
        self.assertEqual(self.path.read_text(), '[')
