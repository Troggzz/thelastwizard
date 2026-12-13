"""Real campaign transitions with an isolated save file and a dummy display."""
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
from gesture_control import GestureEvent


class Progression(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(m, 'SAVE_PATH', Path(folder) / 'save.json'))
        self.g = m.Game()
        self.g.start_new_game()
        self.g.handle_key(m.pygame.K_RETURN)

    def test_all_gates_and_completion(self):
        g = self.g
        for i in range(4):
            self.assertEqual(g.area_index, i)
            self.assertIsNone(g.portal_x)
            g.campaign.intro_safe = False
            g.player.x = g.world_w*.48
            g.update(.02)
            self.assertEqual(g.campaign.story_step, 1)
            g.player.x = g.world_w-430
            g.update(.02)
            self.assertEqual(g.campaign.current['anchor'], 'boss')
            gold, gems = g.coins, g.gems
            g.damage_boss(9999)
            g.damage_boss(9999)
            self.assertEqual((g.coins,g.gems), (gold+100+50*i, gems+1))
            self.assertEqual(g.state, 'boss_finish')
            g.update(g.boss.finish_duration+.1)
            self.assertTrue(g.campaign.merchant_ready)
            g.render()
            g.player.x = g.portal_x
            g.update(.025)
            self.assertEqual(g.boss_relics_collected, set(range(i+1)))
        self.assertEqual(g.state, 'ending')
        for _ in range(3):
            g.render()
            g.update(m.ending.SCENE+.01)
        self.assertEqual(g.state, 'victory')
        g.handle_key(m.pygame.K_r)
        self.assertEqual(g.state, 'ending')
        g.handle_key(m.pygame.K_ESCAPE)
        self.assertEqual(g.state, 'victory')
        g.handle_key(m.pygame.K_RETURN)
        self.assertEqual(g.state, 'menu')
        resumed = m.Game()
        resumed.lobby_selection = 1
        resumed.start_lobby_choice()
        self.assertEqual(resumed.state, 'victory')
        self.assertEqual(resumed.player.power, g.player.power)
        resumed.start_new_game()
        self.assertFalse(resumed.finished)
        self.assertEqual(resumed.bosses_defeated, 0)

    def test_shop_and_reload_after_boss(self):
        g = self.g
        g.spawn_boss()
        g.damage_boss(9999)
        # Simulate exiting before the death animation or relic pickup completes.
        g = m.Game()
        g.lobby_selection = 1
        g.start_lobby_choice()
        self.assertTrue(g.campaign.near_npc(g.player.x))
        g.update(.05)
        self.assertIsNone(g.boss)
        self.assertEqual(g.campaign.current['anchor'], 'npc')
        self.assertEqual([d.kind for d in g.loot_drops], ['relic'])
        g.handle_key(m.pygame.K_f)
        gold, potions = g.coins, g.player.potions_hp
        g.handle_mouse_click((42,230))
        self.assertEqual((g.coins,g.player.potions_hp), (gold-25,potions+1))
        g.handle_key(m.pygame.K_3)
        g.handle_key(m.pygame.K_3)
        g.apply_gesture(GestureEvent('buy_4','navigation'))
        g.apply_gesture(GestureEvent('buy_4','navigation'))
        self.assertEqual(g.coins, gold-25-110-150)
        self.assertEqual(g.campaign.owned, {'armor','focus'})
        g.render()
        g.apply_gesture(GestureEvent('close_shop','navigation'))
        resumed = m.Game()
        self.assertEqual(resumed.campaign.owned, g.campaign.owned)
        self.assertEqual(resumed.player.defense, 2)
        self.assertEqual(resumed.player.power, g.player.power)
        self.assertEqual(resumed.coins, g.coins)
        resumed.lobby_selection = 1
        resumed.start_lobby_choice()
        resumed.coins = 0
        resumed.handle_key(m.pygame.K_f)
        resumed.handle_key(m.pygame.K_1)
        self.assertIn('thiếu',resumed.campaign.current['text'])
        self.assertEqual(resumed.player.potions_hp,potions+1)
        resumed.handle_key(m.pygame.K_ESCAPE)
        resumed.player.x = resumed.portal_x
        resumed.update(.02)
        self.assertEqual(resumed.area_index,1)

    def test_retry_and_training_isolate_clock(self):
        g = self.g
        g.update(.1)
        g.hit_player(9999,'poison')
        self.assertEqual(g.state,'gameover')
        g.handle_key(m.pygame.K_RETURN)
        self.assertEqual(g.player.hp,g.player.max_hp)
        self.assertEqual(g.player.poison_timer,0.)
        saved = m.SAVE_PATH.read_bytes()
        stamp = g.day_time
        g.handle_key(m.pygame.K_ESCAPE)
        g.update(.5)
        g.handle_key(m.pygame.K_q)
        g.handle_key(m.pygame.K_p)
        g.update(.5)
        g.save_progress()
        g.handle_key(m.pygame.K_ESCAPE)
        self.assertEqual(stamp,g.day_time)
        self.assertEqual(saved,m.SAVE_PATH.read_bytes())
        self.assertEqual(m.Game().day_time, stamp)
