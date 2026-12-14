import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import balance_config as cfg
from market import Market, ITEMS, BY_ID, grant_potions


def index(key):
    return ITEMS.index(BY_ID[key])


class MarketTests(unittest.TestCase):
    def setUp(self):
        self.player = SimpleNamespace(level=7, power=1, defense=0, max_hp=180, hp=180,
                                      max_mp=240, mp=240, speed=120, potions_hp=1, potions_mp=2)
        self.market = Market()

    def buy(self, key, now, gold=1000, area=0):
        return self.market.buy(index(key), self.player, gold, area, now)

    def reload(self):
        data = json.loads(json.dumps(self.market.save()))
        self.market = Market()
        self.market.load(data, self.player)

    def test_potions_have_one_cap_across_all_sources_and_no_double_purchase(self):
        gold, ok, _ = self.buy('hp', 0)
        self.assertTrue(ok)
        for now in (.001, .1, .2):
            self.assertEqual(self.buy('hp', now, gold)[:2], (gold, False))
        self.assertEqual(self.player.potions_hp, 2)
        grant_potions(self.player, 100, 100)
        self.assertEqual(self.player.potions_hp, cfg.POTION_CAP)
        self.assertEqual(self.player.potions_mp, cfg.POTION_CAP)
        self.assertEqual(self.buy('hp', 1, gold)[:2], (gold, False))
        self.assertEqual(self.buy('mp', 2, gold)[:2], (gold, False))

    def test_all_items_reject_underpayment_and_level_locks_without_mutation(self):
        before = vars(self.player).copy()
        for item in ITEMS:
            gold = item['price'] - 1
            self.assertEqual(self.buy(item['id'], 0, gold)[:2], (gold, False))
            self.assertEqual(vars(self.player), before)
        self.player.level = 1
        for item in ITEMS:
            if item['level'] > 1:
                self.assertEqual(self.buy(item['id'], 0)[:2], (1000, False))

    def test_swap_is_free_after_purchase_and_persistent_without_stat_stacking(self):
        self.assertTrue(self.buy('focus', 0)[1])
        self.assertTrue(self.buy('sun', 1)[1])
        after = vars(self.player).copy()
        self.reload()
        self.assertEqual(vars(self.player), after)
        self.assertEqual(self.buy('focus', 2, 0)[:2], (0, True))
        self.assertEqual(self.player.power, 2)
        self.assertEqual(self.player.max_hp, 180)
        self.assertEqual(self.player.max_mp, 220)
        self.assertEqual(self.player.hp, 160)  # swapping cannot heal
        self.player.level = 1
        self.assertEqual(self.buy('sun', 3, 0)[:2], (0, False))
        self.assertEqual(self.market.equipped, {'staff': 'focus'})

    def test_charm_only_affects_next_stage_even_after_checkpoint(self):
        self.assertTrue(self.buy('ward', 0)[1])
        self.assertFalse(self.buy('ember', 1)[1])
        self.reload()
        self.market.begin(0, self.player)
        self.assertEqual(self.player.defense, 0)
        self.market.begin(1, self.player)
        self.assertEqual(self.player.defense, 1)
        self.reload()
        self.market.begin(1, self.player)
        self.assertEqual(self.player.defense, 1)
        self.assertTrue(self.buy('ember', 2, area=1)[1])
        self.market.begin(2, self.player)
        self.assertEqual((self.player.defense, self.player.power), (0, 2))
        self.market.begin(3, self.player)
        self.assertEqual(self.player.power, 1)
        self.assertFalse(self.buy('ward', 3, area=3)[1])

    def test_renewing_expiring_charm_shows_price_and_full_next_area_effect(self):
        import market_view as view
        self.assertTrue(self.buy('ward', 0)[1])
        self.market.begin(1, self.player)
        item = BY_ID['ward']
        label, delta = view._details(self.market, item, self.player)
        self.assertIn('Giáp +1', delta)
        self.assertIn('Tốc độ -3', delta)
        self.assertIn(str(item['price']), view._action(self.market, item, self.player, 1))
        self.assertTrue(self.buy('ward', 1, area=1)[1])
        self.assertIn('Đã chọn', view._action(self.market, item, self.player, 1))
        self.market.begin(2, self.player)
        self.assertEqual(self.player.defense, 1)

    def test_book_preview_shows_bonus_lost_and_gained(self):
        import market_view as view
        self.assertTrue(self.buy('primer', 0)[1])
        label, delta = view._details(self.market, BY_ID['codex'], self.player)
        self.assertIn('1/2 -8%', label)
        self.assertIn('3/4/5 +12%', label)
        self.assertIn('Mana +8', delta)

    def test_book_replaces_previous_spell_bonus(self):
        self.assertTrue(self.buy('primer', 0)[1])
        self.assertGreater(self.market.spell_bonus(0), 1)
        self.assertTrue(self.buy('codex', 1)[1])
        self.assertEqual(self.market.spell_bonus(0), 1)
        self.assertGreater(self.market.spell_bonus(3), 1)
        self.assertEqual(self.player.max_mp, 240)

    def test_repeated_kills_and_reloads_cannot_mint_more_coins(self):
        for area in range(4):
            def clear():
                enemies = sum(self.market.reward(area, 'enemy', i) for i in range(cfg.ENEMY_COUNT))
                return enemies + self.market.reward(area, 'boss') + self.market.reward(area, 'clear')

            full = clear()
            self.assertEqual(full, cfg.ENEMY_COUNT * cfg.ENEMY_GOLD[area] + cfg.BOSS_GOLD[area] + cfg.CLEAR_GOLD[area])
            self.assertEqual(clear(), 0)
            self.market.retry(area)
            reduced = clear()
            self.assertTrue(0 < reduced <= full // cfg.REPLAY_DIVISOR)
            self.reload()
            self.market.retry(area)
            self.assertEqual(clear(), 0)
            self.assertEqual(self.market.reward(area, 'enemy', cfg.ENEMY_COUNT), 0)

    def test_mouse_hit_targets_cover_all_categories_and_wrap(self):
        import market_view as view
        self.assertEqual(view.hit_test(view.LEFT.center, 0), ('select', len(ITEMS) - 1))
        self.assertEqual(view.hit_test(view.RIGHT.center, len(ITEMS) - 1), ('select', 0))
        self.assertEqual(view.hit_test(view.BUY.center, 13), ('buy', 13))
        self.assertEqual(view.hit_test(view.CLOSE.center, 13), ('close', None))
        for group, tab in zip(cfg.GROUPS, view.TABS):
            action, i = view.hit_test(tab.center, 8)
            self.assertEqual((action, ITEMS[i]['group']), ('select', group))
