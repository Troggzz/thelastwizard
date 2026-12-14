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
import balance_config as cfg
import market_view
from market import BY_ID, ITEMS
from gesture_control import GestureEvent


class Progression(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(m, 'SAVE_PATH', Path(folder) / 'save.json'))
        self.g = m.Game()
        self.g.start_new_game()
        self.assertEqual(self.g.coins, 0)
        self.choose_school(0)

    def choose_school(self, index):
        g = self.g
        progress = g.player.level, g.player.xp, g.coins
        g.handle_key(m.pygame.K_ESCAPE)
        g.update(1.01)
        g.handle_key_up(m.pygame.K_ESCAPE)
        self.assertEqual(g.state, 'elements')
        if index:
            g.handle_key(m.pygame.K_RIGHT)
            g.handle_key_up(m.pygame.K_RIGHT)
        g.handle_key(m.pygame.K_RETURN)
        g.handle_key_up(m.pygame.K_RETURN)
        self.assertEqual(g.state, 'play')
        self.assertEqual(g.school, tuple(m.training.room_book.SCHOOLS)[index])
        self.assertEqual((g.player.level, g.player.xp, g.coins), progress)

    def test_preview(self):
        import journey_spells as spells
        g = self.g
        g.state, g.needs_element = 'elements', True
        g.coins = 128
        before = g.player, g.school, g.coins, m.SAVE_PATH.read_bytes()
        for index, school in enumerate(spells.SCHOOLS):
            g.element_index = index
            g.handle_mouse_click(m.element_view.TRY.center)
            self.assertTrue(g.training)
            g.render()
            with patch.object(g, 'cast_spell') as cast:
                for pos, action in enumerate(spells.ACTIONS):
                    expected = (spells.spell_id(school, spells.SLOTS.index(action))
                                if action in spells.SLOTS else action)
                    g.handle_key(ord(spells.HOTKEYS[pos].lower()))
                    cast.assert_called_with(expected)
                    g.handle_mouse_click(m.training.slot_rect(pos).center)
                    cast.assert_called_with(expected)
                    g.apply_gesture(GestureEvent(action, 'test'))
                    cast.assert_called_with(expected)
                self.assertEqual(cast.call_count, 30)
                g.handle_key(m.pygame.K_TAB)
                reserve = m.training.current_page(g)
                self.assertTrue(reserve)
                g.handle_key(ord(m.training.hotkeys(g)[0].lower()))
                cast.assert_called_with(reserve[0])
            g.handle_mouse_click(m.hud_art.LAB_BACK.center)
            self.assertEqual((g.state, g.element_index), ('elements', index))
            self.assertEqual((g.player, g.school, g.coins, m.SAVE_PATH.read_bytes()), before)

    def defeat_boss(self):
        g = self.g
        g.damage_boss(9999)
        self.assertFalse(g.boss.dead)
        for _ in range(30):
            g.time += 1.
            g.damage_boss(9999)
            if g.boss.dead:
                break
        self.assertTrue(g.boss.dead)

    def test_all_gates_and_completion(self):
        g = self.g
        for i in range(4):
            self.assertEqual(g.area_index, i)
            if i:
                self.choose_school(i)
            self.assertIsNone(g.portal_x)
            g.campaign.intro_safe = False
            g.player.x = g.world_w*.48
            g.update(.02)
            self.assertEqual(g.campaign.story_step, 1)
            g.player.x = g.world_w-430
            g.update(.02)
            self.assertEqual(g.campaign.current['anchor'], 'boss')
            gold, gems = g.coins, g.gems
            self.defeat_boss()
            g.damage_boss(9999)
            self.assertEqual((g.coins,g.gems), (gold+cfg.BOSS_GOLD[i]+cfg.CLEAR_GOLD[i], gems+1))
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
        g.update(.9)
        self.assertEqual(g.state, 'ending')
        g.update(.11)
        g.handle_key_up(m.pygame.K_ESCAPE)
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
        self.defeat_boss()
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
        total = sum(BY_ID[key]['price'] for key in ('hp', 'armor', 'focus'))
        g.coins = total + 10
        gold, potions = g.coins, g.player.potions_hp
        g.handle_mouse_click(market_view.BUY.center)
        g.handle_mouse_click(market_view.BUY.center)
        self.assertEqual((g.coins,g.player.potions_hp), (gold-BY_ID['hp']['price'],potions+1))
        g.time += cfg.BUY_DELAY + .01
        g.handle_key(m.pygame.K_3)
        g.handle_key(m.pygame.K_3)
        g.time += cfg.BUY_DELAY + .01
        g.market_index = ITEMS.index(BY_ID['focus'])
        g.apply_gesture(GestureEvent('menu_confirm','menu'))
        g.apply_gesture(GestureEvent('menu_confirm','menu'))
        self.assertEqual(g.coins, gold-total)
        self.assertEqual(g.campaign.owned, {'armor','focus'})
        self.assertEqual(g.market.equipped, {'coat':'armor', 'staff':'focus'})
        g.render()
        g.apply_gesture(GestureEvent('menu_back','menu'))
        self.assertFalse(g.campaign.shop_open)
        resumed = m.Game()
        self.assertEqual(resumed.campaign.owned, g.campaign.owned)
        self.assertEqual(resumed.player.defense, BY_ID['armor']['stats']['defense'])
        self.assertEqual(resumed.market.equipped, g.market.equipped)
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
