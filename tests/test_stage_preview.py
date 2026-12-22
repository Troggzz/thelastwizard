"""Every chapter checkpoint must be playable without changing the campaign."""
import os
from pathlib import Path
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import main as m
import stage_preview


class StagePreview(unittest.TestCase):
    def test_preview_can_continue_through_all_four_gates_without_saving(self):
        folder = self.enterContext(tempfile.TemporaryDirectory(dir=ROOT))
        path = Path(folder) / 'save.json'
        self.enterContext(patch.object(m, 'SAVE_PATH', path))
        g = m.Game()
        g.start_new_game()
        g.save_progress()
        saved = path.read_bytes()
        original_player = g.player
        g.state = 'stage_preview'
        g.handle_key(m.pygame.K_n)
        for index in range(4):
            self.assertEqual(g.area_index, index)
            if index:
                g.character_intro = 0
                g.choose_element('confirm')
                g.spawn_boss()
                for _ in range(30):
                    g.time += 1.
                    g.damage_boss(g.boss.max_hp)
                    if g.boss.dead:
                        break
                self.assertTrue(g.boss.dead)
                g.update(g.boss.finish_duration + .1)
            if index == 1:
                g.player.x = g.portal_x - 25
                g.handle_key(m.pygame.K_f)
            elif index == 2:
                g.player.x = g.portal_x - 25
                g.camera_x = g.world_w - m.BASE_W
                g.handle_mouse_click((round(g.portal_x - g.camera_x), 175))
            else:
                g.player.x = g.portal_x
                g.update(.1)
            self.assertEqual(g.state, 'ending' if index == 3 else 'play')
            self.assertTrue(stage_preview.active(g))
            self.assertEqual(path.read_bytes(), saved)
        g.update(m.ending.DURATION + .1)
        self.assertEqual(g.state, 'stage_preview')
        self.assertIs(g.player, original_player)
        self.assertEqual(path.read_bytes(), saved)

    def test_final_boss_preview_shows_ending_and_restores_the_campaign(self):
        folder = self.enterContext(tempfile.TemporaryDirectory(dir=ROOT))
        path = Path(folder) / 'save.json'
        self.enterContext(patch.object(m, 'SAVE_PATH', path))
        g = m.Game()
        g.start_new_game()
        g.save_progress()
        saved = path.read_bytes()
        original_player = g.player
        g.state = 'stage_preview'
        g.handle_key(m.pygame.K_4)
        g.handle_key(m.pygame.K_b)
        for _ in range(30):
            g.time += 1
            g.damage_boss(g.boss.max_hp)
            if g.boss.dead:
                break
        self.assertTrue(g.boss.dead)
        g.update(g.boss.finish_duration + .1)
        g.player.x = g.portal_x
        g.update(.1)
        self.assertEqual(g.state, 'ending')
        self.assertTrue(stage_preview.active(g))
        g.render()
        g.update(m.ending.DURATION + .1)
        self.assertEqual(g.state, 'stage_preview')
        self.assertFalse(stage_preview.active(g))
        self.assertIs(g.player, original_player)
        self.assertFalse(g.finished)
        self.assertEqual(path.read_bytes(), saved)

    def test_replay_only_pays_when_crossing_a_cleared_gate_once(self):
        folder = self.enterContext(tempfile.TemporaryDirectory(dir=ROOT))
        path = Path(folder) / 'save.json'
        self.enterContext(patch.object(m, 'SAVE_PATH', path))
        g = m.Game()
        g.start_new_game()
        g.character_intro = 0
        g.choose_element('confirm')
        g.state = 'stage_preview'
        g.handle_key(m.pygame.K_r)
        self.assertFalse(stage_preview.active(g))
        g.market.reward(0, 'clear')
        g.coins = 87
        g.state = 'menu'
        g.save_progress()
        saved = m.load_json()
        g.state = 'stage_preview'
        g.handle_key(m.pygame.K_r)
        self.assertEqual(g.state, 'elements')
        g.handle_key(m.pygame.K_ESCAPE)
        self.assertFalse(stage_preview.active(g))
        self.assertEqual(saved, m.load_json())
        g.handle_mouse_click(stage_preview.BUTTONS[3].center)
        g.handle_key(m.pygame.K_RETURN)
        self.assertTrue(stage_preview.active(g))
        self.assertEqual(g.coins, 0)
        g.spawn_boss()
        for _ in range(15):
            g.time += 1
            g.damage_boss(g.boss.max_hp)
            if g.boss.dead:
                break
        g.update(g.boss.finish_duration+.1)
        self.assertEqual(saved, m.load_json())
        g.player.x = g.portal_x
        g.update(.1)
        self.assertEqual(g.state, 'stage_preview')
        self.assertEqual(g.coins, 87 + m.cfg.REPLAY_GOLD[0])
        fresh = m.load_json()
        self.assertEqual(fresh['coins'], g.coins)
        for key in saved.keys() - {'market', 'coins'}:
            self.assertEqual(saved[key], fresh[key], key)
        g.market.load(fresh['market'], g.player)
        g.handle_key(m.pygame.K_r)
        self.assertFalse(stage_preview.active(g))
        self.assertEqual(g.market.reward(0,'clear'), 0)

    def test_round_trip_all_checkpoints(self):
        folder = self.enterContext(tempfile.TemporaryDirectory(dir=ROOT))
        path = Path(folder) / 'save.json'
        self.enterContext(patch.object(m, 'SAVE_PATH', path))
        g = m.Game()
        g.start_new_game()
        g.player.x = 545
        g.coins = 123
        g.day_time = 87.
        g.enemies[0].hp = 1
        g.save_progress()
        original = path.read_bytes()
        g.state = 'menu'
        g.handle_key(m.pygame.K_t)
        self.assertEqual(g.state, 'stage_preview')
        player, campaign, enemies, presentation = g.player, g.campaign, g.enemies, g.presentation
        g.handle_key(m.pygame.K_1)
        g.handle_key(m.pygame.K_RIGHT)
        g.handle_key(m.pygame.K_DOWN)
        self.assertEqual(g.preview_index, 3)
        g.render()
        rng = random.getstate()
        for index, area in enumerate(m.AREAS):
            for slot, mode in enumerate(('start', 'boss', 'npc')):
                with self.subTest(area=index, mode=mode):
                    if index % 2:
                        g.handle_mouse_click(stage_preview.CARDS[index].center)
                        g.handle_mouse_click(stage_preview.BUTTONS[slot].center)
                    else:
                        g.handle_key(m.pygame.K_1 + index)
                        g.handle_key((m.pygame.K_RETURN, m.pygame.K_b, m.pygame.K_n)[slot])
                    self.assertTrue(stage_preview.active(g))
                    self.assertIs(g.world_audio.presentation, g.presentation)
                    self.assertEqual(g.area, area)
                    self.assertEqual(g.player.hp, g.player.max_hp)
                    self.assertEqual(g.boss_relics_collected, set(range(index + (mode == 'npc'))))
                    g.update(1/60)
                    g.render()
                    if mode == 'start':
                        self.assertTrue(g.enemies)
                        self.assertIsNone(g.boss)
                        self.assertTrue(g.campaign.current)
                        if index:
                            g.handle_key(m.pygame.K_ESCAPE)
                            g.update(.9)
                            self.assertGreater(g.character_intro, 0.)
                            g.update(.11)
                            g.handle_key_up(m.pygame.K_ESCAPE)
                            self.assertEqual((g.state, g.character_intro), ('play', 0.))
                            self.assertTrue(stage_preview.active(g))
                    if mode == 'boss':
                        self.assertFalse(g.enemies)
                        self.assertEqual(g.boss.name, area['boss'])
                        self.assertEqual(g.campaign.current['anchor'], 'boss')
                        g.hit_player(10000)
                        self.assertEqual(g.state, 'gameover')
                        g.handle_key(m.pygame.K_RETURN)
                        self.assertEqual(g.boss.name, area['boss'])
                        self.assertEqual(g.player.hp, g.player.max_hp)
                        for _ in range(30):
                            g.time += 1.
                            g.damage_boss(g.boss.hp)
                            if g.boss.dead:
                                break
                        self.assertTrue(g.boss.dead)
                        g.update(g.boss.finish_duration+.01)
                        self.assertTrue(g.campaign.merchant_ready)
                    if mode == 'npc':
                        self.assertTrue(g.campaign.near_npc(g.player.x))
                        self.assertIsNotNone(g.portal_x)
                        self.assertTrue(g.campaign.current)
                        g.handle_key(m.pygame.K_f)
                        if index == 3:
                            self.assertFalse(g.campaign.shop_open)
                            self.assertIn('thắng', g.campaign.current['text'])
                            g.player.x = g.portal_x - 25
                            g.handle_key(m.pygame.K_f)
                            self.assertEqual(g.state, 'ending')
                        else:
                            self.assertTrue(g.campaign.shop_open)
                            gold = g.coins
                            g.handle_key(m.pygame.K_3)
                            self.assertLess(g.coins, gold)
                    g.save_progress()
                    g.handle_key(m.pygame.K_ESCAPE)
                    if mode == 'npc' and index == 3:
                        g.update(1.01)
                        g.handle_key_up(m.pygame.K_ESCAPE)
                    elif mode == 'npc':
                        self.assertFalse(g.campaign.shop_open)
                        self.assertTrue(stage_preview.active(g))
                        g.player.x = g.portal_x
                        g.update(1/60)
                        self.assertEqual(g.area_index, index + 1)
                        g.character_intro = 0
                        g.handle_key(m.pygame.K_ESCAPE)
                    self.assertFalse(stage_preview.active(g))
                    self.assertEqual(g.state, 'stage_preview')
                    self.assertIs(g.player, player)
                    self.assertIs(g.world_audio.presentation, presentation)
                    self.assertEqual((g.preview_index, g.preview_mode), (index, mode))
                    self.assertIs(g.campaign, campaign)
                    self.assertIs(g.enemies, enemies)
                    self.assertEqual((g.player.x, g.coins, g.day_time, g.enemies[0].hp), (545, 123, 87., 1))
                    self.assertEqual(random.getstate(), rng)
                    self.assertEqual(path.read_bytes(), original)
        g.handle_mouse_click(stage_preview.BACK.center)
        self.assertEqual(g.state, 'menu')
        g.handle_mouse_click(m.STAGE_RECT.center)
        self.assertEqual(g.state, 'stage_preview')
        g.handle_key(m.pygame.K_ESCAPE)
        self.assertEqual(g.state, 'menu')
