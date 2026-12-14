"""Exercise all eight school bindings from campaign input through rendered hits."""
from copy import deepcopy
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')


class NewCampaignCastTests(unittest.TestCase):
    def test_new_spells_on_campaign_keys(self):
        import pygame as pg
        import balance_config as cfg
        import main
        import room_book
        import room_vfx
        import journey_spells as journey

        root = Path(__file__).resolve().parents[1]
        folder = self.enterContext(tempfile.TemporaryDirectory(dir=root))
        self.enterContext(patch.object(main, 'SAVE_PATH', Path(folder) / 'save.json'))
        game = main.Game()
        if game.gesture:
            self.addCleanup(game.gesture.stop)
        game.start_new_game()
        game.character_intro = 0.
        game.finish_pages()
        game.choose_element('confirm')
        self.assertEqual(game.state, 'play')
        self.assertFalse(game.training)
        player = game.player
        player.x, game.camera_x = 200, 0
        prototype = game.enemies[0]
        draw = self.enterContext(patch.object(room_vfx, 'draw', wraps=room_vfx.draw))

        def tap(key):
            game.handle_key(key)
            game.handle_key_up(key)

        def render(spell):
            draw.reset_mock()
            game.render()
            self.assertEqual([c.args[1] for c in draw.call_args_list], [spell])

        self.assertEqual(len(room_book.SCHOOLS), 8)
        for school in room_book.SCHOOLS:
            game.school = school
            for slot, action in enumerate(journey.SLOTS):
                keycode = ord(journey.SLOT_KEYS[slot].lower())
                spell = f'{school}_{cfg.SLOT_IDS[school][slot]:02}'
                with self.subTest(spell=spell, action=action):
                    game.spell_sequences.clear()
                    game.fire.clear()
                    player.spell_cd.clear()
                    facing = -1 if slot % 2 else 1
                    player.facing = facing
                    target = deepcopy(prototype)
                    target.x = player.x + 6 + facing * 95 - target.w / 2
                    target.y = 181
                    target.hp = target.max_hp = 5000
                    game.enemies = [target]
                    level, cost = cfg.SLOT_LEVELS[slot], cfg.SLOT_MP[slot]
                    for player.level, player.mp in ((level - 1, player.max_mp), (level, cost - 1)):
                        mana = player.mp
                        tap(keycode)
                        self.assertFalse(game.spell_sequences)
                        self.assertEqual(player.mp, mana)
                        self.assertFalse(player.spell_cd.get(action))

                    player.level, player.mp = level, player.max_mp
                    tap(keycode)
                    tap(keycode)  # Cooldown blocks repeated input.
                    self.assertEqual([s['key'] for s in game.spell_sequences], [spell])
                    self.assertEqual(player.mp, player.max_mp - cost)
                    self.assertAlmostEqual(player.spell_cd[action], cfg.SLOT_CD[slot])
                    render(spell)

                    spec = room_book.SPELLS[spell]
                    sequence = game.spell_sequences[-1]
                    self.assertEqual(len(spec.beats), len(spec.offsets))
                    elapsed = 0.
                    for beat, offset in zip(spec.beats, spec.offsets, strict=True):
                        target.x = sequence['x'] + offset * facing - target.w / 2
                        hp = target.hp
                        game.update_spell_sequences(beat - elapsed + .001)
                        elapsed = beat + .001
                        self.assertLess(target.hp, hp, f'{spell} missed its authored beat')
                        render(spell)
                    game.update_spell_sequences(spec.duration - elapsed + .01)
                    self.assertFalse(game.spell_sequences)
