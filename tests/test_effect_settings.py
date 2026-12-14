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

    def test_invalid_preferences_are_preserved(self):
        self.path.write_text('[')
        game = m.Game()
        game.handle_key(m.pygame.K_F8)
        self.assertTrue(game.fire.reduced)
        self.assertEqual(self.path.read_text(), '[')
