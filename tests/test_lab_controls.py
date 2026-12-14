"""Exercise the real practice input and simulation without touching a player save."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import main
import pygame as pg
import room_book


class LabControls(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory(dir=ROOT))
        self.enterContext(patch.object(main, 'SAVE_PATH', Path(folder) / 'save.json'))
        self.game = main.Game()
        self.player = self.game.player
        self.press(pg.K_p)
        self.assertTrue(self.game.training)

    def press(self, key):
        self.game.handle_key(key)
        self.game.handle_key_up(key)

    def test_free_casts_and_both_contact_clocks(self):
        g = self.game
        self.press(pg.K_x)
        self.assertIsNotNone(g.souls.ally)
        self.press(pg.K_BACKSPACE)
        self.assertIsNone(g.souls.ally)
        self.assertFalse(g.souls.seal)
        g.player.mp = 0
        target = g.enemies[0]
        hp = target.hp
        self.press(pg.K_q)
        self.assertLess(target.hp, hp)
        self.assertEqual(g.lab.hits, (0.,))
        self.press(pg.K_BACKSPACE)
        g.player.mp = 0
        self.press(pg.K_e)
        self.press(pg.K_e)
        self.assertEqual(len(g.projectiles), 2)
        self.assertEqual(g.player.mp, 0)
        self.assertFalse(g.player.spell_cd.get('E'))
        self.assertFalse(g.lab.hits)
        target = g.enemies[0]
        hp = target.hp
        for _ in range(180):
            g.update(1/120)
            if target.hp < hp:
                break
            self.assertFalse(g.lab.hits)
        self.assertLess(target.hp, hp)
        self.assertEqual(g.lab.hits, (g.lab.age,))
        self.assertGreater(g.lab.age, 0)
        self.press(pg.K_RIGHTBRACKET)
        g.player.mp = 0
        self.press(pg.K_3)
        self.press(pg.K_3)
        self.assertEqual([s['key'] for s in g.spell_sequences], ['FIRE_08', 'FIRE_08'])
        self.assertEqual(g.player.mp, 0)

    def test_pause_step_speed_targets_and_return_to_menu(self):
        g = self.game
        self.assertEqual(len(g.enemies), 4)
        self.press(pg.K_o)
        self.assertEqual(len(g.enemies), 1)
        x = g.enemies[0].x
        for _ in range(30):
            g.update(1/120)
        self.assertEqual(g.enemies[0].x, x)
        self.press(pg.K_f)
        x = g.enemies[0].x
        for _ in range(30):
            g.update(1/120)
        self.assertNotEqual(g.enemies[0].x, x)
        self.press(pg.K_o)
        self.assertEqual(len(g.enemies), 4)
        self.press(pg.K_i)
        self.assertTrue(g.lab.boxes)
        self.press(pg.K_c)
        seq = g.spell_sequences[-1]
        self.press(pg.K_p)
        g.update(.05)
        self.assertEqual(seq['age'], 0)
        self.press(pg.K_PERIOD)
        g.update(1/120)
        g.update(1/120)
        self.assertAlmostEqual(seq['age'], 1/60)
        self.assertTrue(g.lab.paused)
        self.press(pg.K_p)
        for rate in (.5, .25, 1.):
            self.press(pg.K_k)
            before = seq['age']
            g.update(.04)
            self.assertAlmostEqual(seq['age'] - before, .04 * rate)
            self.assertAlmostEqual(g.lab.age, seq['age'])
        self.press(pg.K_ESCAPE)
        self.assertEqual(g.state, 'menu')
        self.assertFalse(g.training)
        self.assertIs(g.player, self.player)
        self.assertFalse(main.SAVE_PATH.exists())

    def test_compare_loop_waits_for_slowest_element(self):
        g = self.game
        self.press(pg.K_v)
        self.assertTrue(g.lab.compare)
        self.assertEqual(g.lab.key, 'FIRE_01')
        self.press(pg.K_l)
        keys = main.training.comparison_keys(g, g.lab.key)
        self.assertEqual(keys[-1], 'DARK_02')
        end = max(room_book.SPELLS[key].duration for key in keys)
        for _ in range(360):
            before = g.lab.age
            g.update(1/120)
            if g.lab.age < before:
                self.assertGreaterEqual(before + 1/120, end + .26)
                self.assertEqual(g.spell_sequences[-1]['key'], 'FIRE_01')
                self.assertAlmostEqual(g.lab.age, g.spell_sequences[-1]['age'])
                break
        else:
            self.fail('Comparison did not repeat the selected cast')
        self.press(pg.K_LEFTBRACKET)
        self.assertFalse(g.lab.compare)
        self.assertIsNone(g.lab.key)
        self.assertFalse(g.spell_sequences)
