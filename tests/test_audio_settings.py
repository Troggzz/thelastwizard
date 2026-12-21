"""Isolated sound settings, menu music, and practice-room muting."""
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import pygame
import main
import audio_config
import room_audio
import room_book
import training


class AudioSettingsTests(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(main, 'SAVE_PATH', Path(tmp) / 'save.json'))
        self.game = main.Game()
        self.addCleanup(self.game.world_audio.stop)
        if self.game.gesture:
            self.addCleanup(self.game.gesture.stop)

    def test_volume_slider_controls_sound_bank_and_shared_practice_settings(self):
        p = self.game.presentation
        self.assertAlmostEqual(p.volume, .8)
        self.assertIn('score-home', p.sounds)
        self.assertIn('ui-confirm', p.sounds)
        p.set_volume(3)
        self.assertEqual(p.volume, 1.)
        p.set_volume(-1)
        self.assertEqual(p.volume, 0.)
        p.set_volume(.37)
        # SDL quantizes mixer volume to its internal channel precision.
        self.assertEqual(p.sounds['storm'].get_volume(), int(p.gains['storm']*.37 * 128)/128)
        p.muted = True
        self.assertTrue(p.muted)
        p.set_volume(.42)
        self.assertFalse(p.muted)
        self.assertAlmostEqual(p.volume, .42)
        self.game.handle_key(pygame.K_p)
        self.game.presentation.set_volume(.25)
        self.game.handle_key(pygame.K_ESCAPE)
        self.assertIs(self.game.presentation, p)
        self.assertEqual(p.volume, .25)

    def test_every_spell_has_decodable_audio_at_each_phase(self):
        sounds = self.game.presentation.sounds
        keys = {key for page in training.PAGES for key in page}
        self.assertEqual(len(keys), 281)
        for key in keys:
            if key in room_book.SPELLS:
                spell = room_book.SPELLS[key]
                cues = [room_audio.cue(spell), room_audio.cue(spell, True, True)]
                if len(spell.beats) > 1:
                    cues.append(room_audio.cue(spell, True))
            elif key in training.STANDARD:
                cues = [audio_config.CASTS[key]]
            else:
                stem = key.lower()
                cues = ['frost-lab' if key == 'FROST' else stem, stem+'-hit']
                if len(training.SPELLS[key][3]) > 1:
                    cues.append(stem+'-finish')
            for cue in cues:
                self.assertIn(cue, sounds, key)
                self.assertGreater(sounds[cue].get_length(), 0, key)

    def test_music_tracks_change_by_scene_and_stop_in_the_practice_room(self):
        g = self.game
        g.state = 'menu'
        g.world_audio.update(g)
        self.assertEqual(g.world_audio.track, 'home')
        self.assertGreater(g.presentation.sounds['score-home'].get_length(), 10)
        self.assertTrue(pygame.mixer.Channel(4).get_busy())
        g.state, g.character_intro = 'play', 0
        g.enemies.clear()  # A loaded room can already contain enemies in range.
        g.world_audio.update(g)
        self.assertEqual(g.world_audio.track, 'journey')
        self.assertFalse(g.training)
        g.training = True
        g.world_audio.update(g)
        self.assertIsNone(g.world_audio.track)
        self.assertFalse(pygame.mixer.Channel(4).get_busy())

    def test_boss_uses_separate_track_and_muting_stops_all_channels(self):
        g = self.game
        g.state, g.character_intro = 'play', 0
        g.boss = SimpleNamespace(dead=False)
        g.world_audio.update(g)
        self.assertEqual(g.world_audio.track, 'boss')
        g.presentation.ui_sound('confirm')
        self.assertTrue(pygame.mixer.Channel(5).get_busy())
        g.presentation.muted = True
        g.world_audio.update(g)
        self.assertFalse(pygame.mixer.Channel(4).get_busy())


if __name__ == '__main__':
    unittest.main()
