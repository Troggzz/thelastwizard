"""Confirm the eight summons only respond to a genuine training-room hit."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main as m
import room_book
import training


class SummonHits(unittest.TestCase):
    def test_eagle_lifts_and_slams_once(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(m, 'SAVE_PATH', Path(folder) / 'save.json'))
        g = m.Game()
        training.enter(g, m.Player, m.Enemy, m.Campaign)
        spell = room_book.SPELLS['WIND_08']
        for facing in (-1, 1):
            for hit in (False, True):
                training.reset(g, m.Enemy)
                g.player.x, g.player.facing = 410, facing
                g.cast_spell('WIND_08')
                seq = g.spell_sequences[0]
                g.enemies = g.enemies[:2]
                for i, e in enumerate(g.enemies):
                    e.x = seq['x'] - 6 + (-1 if i else 1) * (25 if hit else spell.radius+5)
                    e.hp = e.max_hp = 500
                ground = [e.y for e in g.enemies]
                hp = 500 - (seq['damage'] * spell.damage_scale(0) if hit else 0)
                with patch.object(g.presentation, 'sound') as sound:
                    g.update_spell_sequences(spell.beats[0] + .22)
                    for e, y in zip(g.enemies, ground):
                        self.assertEqual(e.hp, hp)
                        if hit:
                            self.assertGreater(y-e.y, 65)
                        else:
                            self.assertEqual(e.y, y)
                    self.assertNotIn('beast-wind-slam', [c.args[0] for c in sound.call_args_list])
                    g.update_spell_sequences(.24)
                    self.assertEqual([e.y for e in g.enemies], ground)
                    self.assertTrue(all(e.airborne_ground is None for e in g.enemies))
                    g.update_spell_sequences(.30)
                    self.assertEqual([e.hp for e in g.enemies], [hp, hp])
                    self.assertEqual([c.args[0] for c in sound.call_args_list].count('beast-wind-slam'), int(hit))
                    if not hit:
                        sound.assert_not_called()

    def test_summons_move_survivors_during_stun(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(m, 'SAVE_PATH', Path(folder) / 'save.json'))
        g = m.Game()
        training.enter(g, m.Player, m.Enemy, m.Campaign)
        for school in ('EARTH', 'DARK', 'ICE', 'WATER', 'FIRE'):
            for facing in (-1, 1):
                training.reset(g, m.Enemy)
                g.player.x, g.player.facing = 410, facing
                g.cast_spell(school + '_08')
                seq = g.spell_sequences[0]
                centre = seq['x'] - 6
                g.enemies = g.enemies[:2]
                for enemy, side in zip(g.enemies, (-1, 1)):
                    enemy.x = centre + side*35
                    enemy.hp = enemy.max_hp = 500
                g.update_spell_sequences(room_book.SPELLS[seq['key']].beats[0]+.001)
                for _ in range(16):
                    g.update(1/60)
                for enemy, side in zip(g.enemies, (-1, 1)):
                    shift = enemy.x - centre - side*35
                    if school in ('EARTH', 'DARK'):
                        self.assertGreater(enemy.stagger, 0)
                    if school in ('EARTH', 'WATER'):
                        self.assertGreater(shift*facing, 25)
                    elif school == 'DARK':
                        self.assertLess(abs(enemy.x-centre), 12)
                    elif school == 'ICE':
                        self.assertGreater(enemy.frozen, 1)
                        self.assertEqual(shift, 0)
                    else:
                        self.assertGreater(shift*side, 12)

    def test_hit_and_whiff(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(m, 'SAVE_PATH', Path(folder) / 'save.json'))
        g = m.Game()
        training.enter(g, m.Player, m.Enemy, m.Campaign)
        audio = set()
        for school in room_book.BEASTS:
            key = school + '_08'
            spell = room_book.SPELLS[key]
            for facing in (-1, 1):
                for hit in (False, True):
                    training.reset(g, m.Enemy)
                    g.player.x = 350
                    g.player.facing = facing
                    g.cast_spell(key)
                    seq = g.spell_sequences[0]
                    g.enemies = g.enemies[:2]
                    for i, e in enumerate(g.enemies):
                        e.x = seq['x'] - 6 + i*30 + (0 if hit else spell.radius + 1)
                        e.hp = e.max_hp = 500 if i else 1
                    g.update_spell_sequences(spell.beats[0] - .001)
                    self.assertEqual(g.presentation.camera_kick(), 0)
                    with patch.object(g.presentation,'sound',wraps=g.presentation.sound) as play:
                        g.update_spell_sequences(.002)
                    if not hit:
                        play.assert_not_called()
                        self.assertFalse(g.presentation.freeze or g.shake or seq.get('beast_hit'))
                        self.assertFalse(g.presentation.numbers)
                        self.assertTrue(all(e.recoil is None for e in g.enemies))
                        continue
                    stem = 'beast-' + school.lower() + '-impact'
                    play.assert_called_once_with(stem)
                    audio.add(g.presentation.sounds[stem].get_raw())
                    self.assertTrue(seq['beast_hit'])
                    self.assertTrue(g.enemies[0].dead)
                    self.assertEqual(g.enemies[1].hp, 500 - seq['damage']*spell.damage_scale(0))
                    self.assertGreater(g.presentation.camera_kick() * facing, 0)
                    self.assertGreater(g.presentation.freeze, .045)
                    self.assertTrue(all(n[1] < 145 for n in g.presentation.numbers))
                    camera = g.camera_x
                    g.draw_world(m.CANVAS)
                    self.assertEqual(camera, g.camera_x)
                    for e in g.enemies:
                        self.assertTrue(g.presentation.recoiling(e))
                    g.presentation.tick(.33)
                    self.assertFalse(g.presentation.camera_kick())
                    self.assertFalse(any(g.presentation.recoiling(e) for e in g.enemies))
        self.assertEqual(len(audio), 8)
