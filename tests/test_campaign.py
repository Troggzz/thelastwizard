import os
import sys
import unittest
from pathlib import Path

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from campaign import Campaign
from market import BY_ID, ITEMS, Market
from hand_navigation import HandNavigation

class CampaignTests(unittest.TestCase):
    def test_gate_merchant_for_every_chapter(self):
        for area in range(4):
            c = Campaign()
            c.begin(area)
            self.assertFalse(c.merchant_ready)
            c.after_boss(area, 2800)
            self.assertTrue(c.merchant_ready)
            self.assertLess(c.npc_x, 2695)
            self.assertFalse(c.toggle_shop(100))
            self.assertTrue(c.toggle_shop(c.npc_x))

    def test_purchase_and_unique_gear(self):
        from types import SimpleNamespace
        p = SimpleNamespace(potions_hp=0, potions_mp=0, defense=0, power=1, speed=120)
        c = Campaign()
        c.after_boss(0, 2800)
        shop = Market()
        armor = BY_ID['armor']
        index = ITEMS.index(armor)
        self.assertEqual(c.buy(shop, index, p, 200, 0), (200, False, ''))
        c.toggle_shop(c.npc_x)
        gold, ok, _ = c.buy(shop, index, p, 200, 1)
        self.assertTrue(ok)
        self.assertEqual(p.defense, armor['stats']['defense'])
        self.assertEqual(gold, 200-armor['price'])
        self.assertEqual(c.buy(shop, index, p, gold, 2)[:2], (gold, False))
        self.assertEqual(c.buy(shop, ITEMS.index(BY_ID['focus']), p, 0, 3)[:2], (0, False))

    def test_story_is_in_scene_and_freezes_during_pause(self):
        c = Campaign()
        c.begin(0)
        self.assertEqual(c.current['speaker'], 'Elandor')
        self.assertIn('Cổ Thụ', c.current['text'])
        before = c.remaining
        c.tick(3, paused=True)
        self.assertEqual(c.remaining, before)
        c.tick(before + .1)
        self.assertIsNotNone(c.current)

class NavigationTests(unittest.TestCase):
    def test_dash_holds_once_until_recentering(self):
        n = HandNavigation()
        n.update((.24,.6), 'open', 0)
        self.assertIsNone(n.update((.41,.6), 'open', .1)['action'])
        self.assertIsNone(n.update((.41,.6), 'open', .26)['action'])
        self.assertEqual(n.update((.41,.6), 'open', .29)['action'], 'dash_right')
        for i in range(20):
            self.assertIsNone(n.update((.41,.6), 'open', .4 + i * .2)['action'])
        n.update((.24,.6), 'open', 5.)
        n.update((.07,.6), 'open', 5.1)
        self.assertEqual(n.update((.07,.6), 'open', 5.3)['action'], 'dash_left')

    def test_dash_requires_uninterrupted_horizontal_motion(self):
        n = HandNavigation()
        n.update((.24,.6), 'open', 0)
        for i, x in enumerate([.39, .39, .41, .07, .41]):
            self.assertIsNone(n.update((x,.6), 'open', i * .2)['action'])
        self.assertIsNone(n.update((.41,.6), 'open', 1.1)['action'])  # stale sample
        self.assertEqual(n.update((.41,.43), 'open', 1.3)['action'], 'jump')
        self.assertIsNone(n.update((.41,.43), 'open', 1.5)['action'])
        self.assertIsNone(n.update((.41,.6), 'open', 1.7)['action'])
        n.update(None, None, 1.8)
        self.assertEqual(n.update((.41,.6), 'open', 1.9)['move'], 0)
        n.update((.24,.6), 'open', 2.)
        n.set_shop(True)
        self.assertIsNone(n.update((.24,.6), 'open', 2.2)['action'])
        n.set_shop(False)
        self.assertEqual(n.update((.24,.6), 'open', 2.4)['move'], 0)

    def test_deadzone_direction_jump_and_missing_hand(self):
        n = HandNavigation()
        self.assertEqual(n.update((.3,.6), 'open', 0)['move'], 0)
        self.assertGreater(n.update((.5,.6), 'open', .2)['move'], 0)
        self.assertLess(n.update((.1,.6), 'open', .3)['move'], 0)
        self.assertEqual(n.update((.3,.35), 'open', .4)['action'], 'jump')
        self.assertIsNone(n.update((.3,.35), 'open', .8)['action'])
        self.assertEqual(n.update(None, None, 1)['move'], 0)
        self.assertEqual(n.update((.7,.6), 'open', 2)['move'], 0)

    def test_shop_hold_requires_release_between_purchases(self):
        n = HandNavigation()
        n.set_shop(True)
        n.update((.2,.6),'open',-.1)
        self.assertIsNone(n.update((.2,.6),'two',0)['action'])
        self.assertEqual(n.update((.2,.6),'two',.8)['action'],'buy_2')
        self.assertIsNone(n.update((.2,.6),'two',2)['action'])
        n.update((.2,.6),'open',2.1)
        n.update((.2,.6),'two',2.2)
        self.assertEqual(n.update((.2,.6),'two',3)['action'],'buy_2')

    def test_opening_pose_does_not_purchase_first_slot(self):
        n = HandNavigation()
        n.update((.2,.6),'one',0)
        self.assertEqual(n.update((.2,.6),'one',.8)['action'], 'interact')
        n.set_shop(True)
        self.assertIsNone(n.update((.2,.6),'one',2)['action'])
        n.update((.2,.6),'open',2.1)
        n.update((.2,.6),'one',2.2)
        self.assertEqual(n.update((.2,.6),'one',3)['action'], 'buy_1')

    def test_real_shop_context_reset_still_requires_release(self):
        n=HandNavigation()
        n.update((.2,.6),'one',0)
        n.update((.2,.6),'one',.8)
        n.reset()
        n.set_shop(True)
        n.update((.2,.6),'one',1)
        self.assertIsNone(n.update((.2,.6),'one',2)['action'])

if __name__ == '__main__':
    unittest.main()
