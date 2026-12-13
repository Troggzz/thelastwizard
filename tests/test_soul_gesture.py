import unittest

from gesture_control import GestureTrigger
from hand_navigation import HandNavigation


class SoulGestureTests(unittest.TestCase):
    def test_single_summon_per_stable_two_fingers(self):
        trigger = GestureTrigger()
        actions = []
        for i, pose in enumerate(['two'] * 25 + [None] * 8 + ['two'] * 20):
            binding = trigger.update(pose, i * .05)
            if binding:
                actions.append(binding.action)
        self.assertEqual(actions, ['SOUL', 'SOUL'])

    def test_two_fingers_in_shop_remain_purchase_only(self):
        nav = HandNavigation()
        hand = (.24, .6)
        self.assertIsNone(nav.update(hand, 'two', 0)['action'])
        self.assertIsNone(nav.update(hand, 'two', .8)['action'])
        nav.set_shop(True)
        nav.update(hand, 'open', 1.)
        nav.update(hand, 'two', 1.2)
        self.assertEqual(nav.update(hand, 'two', 2.)['action'], 'buy_2')
