import unittest
from types import SimpleNamespace

from market import BY_ID, ITEMS, Market
from campaign import Campaign, GATE_TALKS, NPCS


class GateConversation(unittest.TestCase):
    def test_approach_and_replay_even_if_greeting_has_finished(self):
        c = Campaign()
        for area in range(4):
            with self.subTest(area=area):
                c.after_boss(area, 2800, resumed=True)
                c.tick(3.)
                self.assertFalse(c.talk(c.npc_x - 100))
                for _ in range(10):
                    c.on_progress(area, c.npc_x - 20, 2800)
                for speaker, line in zip(('Elandor', NPCS[area], 'Elandor'), GATE_TALKS[area]):
                    self.assertEqual(c.current['speaker'], speaker)
                    self.assertEqual(c.current['text'], line)
                    self.assertLess(c.remaining, 3)
                    c.tick(3.)
                c.on_progress(area, c.npc_x, 2800)
                self.assertIsNone(c.current)
                self.assertTrue(c.talk(c.npc_x))
                self.assertEqual(c.current['anchor'], 'player')
                self.assertFalse(c.shop_open)
                c.begin((area+1)%4)
                self.assertFalse(c.talk(c.npc_x))

    def test_purchases_do_not_erase_the_conversation(self):
        c = Campaign()
        c.after_boss(1, 2800)
        self.assertTrue(c.toggle_shop(c.npc_x))
        player = SimpleNamespace(potions_hp=0)
        shop = Market()
        hp = BY_ID['hp']
        index = ITEMS.index(hp)
        self.assertEqual(c.buy(shop, index, player, hp['price'], 0)[:2], (0, True))
        self.assertEqual(player.potions_hp, 1)
        c.skip_line()
        self.assertEqual(c.current['anchor'], 'player')
        self.assertEqual(c.buy(shop, index, player, 0, 1)[:2], (0, False))
        self.assertEqual(c.current['anchor'], 'npc')
        for expected in GATE_TALKS[1]:
            c.skip_line()
            self.assertEqual(c.current['text'], expected)
        c.skip_line()
        self.assertIsNone(c.current)
        self.assertTrue(c.shop_open)
