"""Replay classified poses only. No device, game or local settings needed."""
import unittest

from menu_hand import MenuHand


MAPPING = {'one':'one', 'fist':'fist', 'open':'open', 'two':'cmd_settings',
           'three':'cmd_try', 'four':'cmd_save', 'rock':'cmd_quit', 'thumb':'cmd_alt'}


class MenuRemapTests(unittest.TestCase):
    def setUp(self):
        self.menu = MenuHand()
        self.tick = 0
        self.events = []

    def feed(self, pose, n=1, *, x=.42, story=False):
        for _ in range(n):
            hands = [(x, .55, pose)] if pose else []
            info = self.menu.update(hands, self.tick / 20, story)
            self.tick += 1
            if info['action']:
                self.events.append(info['action'])
        return info

    def test_shortcuts_opt_in_and_require_neutral(self):
        self.feed('two', 20)
        self.assertEqual(self.events, [])
        self.menu.set_poses(MAPPING)
        for pose, action in list(MAPPING.items())[3:]:
            self.feed('fist', 5)
            info = self.feed(pose, 11)
            self.assertFalse(self.events)
            self.assertGreater(info['progress'], .8)
            self.assertIn(self.menu.COMMAND_LABELS[action], info['prompt'])
            self.feed(pose, 30)
            self.feed(None, 8)
            self.feed('one', 15)
            self.feed('three', 15)
            self.feed('open', 23)
            self.assertEqual(self.events, [action])
            self.events.clear()

    def test_fresh_command_needed_after_pending_timeout_or_swipe(self):
        self.menu.set_poses(MAPPING)
        self.feed('one', 8)
        self.feed('fist', 5)
        self.feed('two', 80)
        self.assertEqual(self.events, ['menu_select'])
        self.feed('fist', 8)
        for x in (.48, .54, .60, .65, .58, .52, .45, .42):
            self.feed('three', x=x)
        self.feed('three', 25)
        self.assertEqual(self.events, ['menu_select', 'menu_right'])
        self.feed('fist', 8)
        self.feed('three', 15)
        self.assertEqual(self.events[-1], 'cmd_try')

    def test_swapped_gestures_and_story_never_execute_commands(self):
        self.menu.set_poses(dict(MAPPING, two='one', one='fist', fist='open',
                                 open='cmd_settings', pinky='back'))
        self.assertIn('2 ngón', self.feed('gun', 5, story=True)['prompt'])
        self.feed('open', 25, story=True)
        self.feed('fist', 25, story=True)
        self.feed('two', 25, story=True)
        self.assertEqual(self.events, ['story_next'])
        self.assertEqual(self.menu.carry_pose(), 'two')
        self.menu.reset(self.menu.carry_pose())
        self.feed('two', 25)
        self.feed('gun', 8)
        self.feed('two', 8)
        self.feed('gun', 8)
        self.feed('two', 8)
        self.feed('gun', 8)
        self.feed('pinky', 20)
        self.assertEqual(self.events, ['story_next', 'menu_select', 'menu_confirm', 'menu_back'])

    def test_changing_layout_cancels_confirmation_and_preserves_physical_hold(self):
        self.menu.set_poses(MAPPING)
        self.feed('gun', 8)
        self.assertEqual(self.menu.carry_pose(), 'one')
        self.menu.set_poses(dict(MAPPING, one='cmd_quit', rock='one'))
        info = self.feed('one', 25)
        self.assertFalse(info['pending'])
        self.assertEqual(self.events, ['menu_select'])
        self.feed('fist', 8)
        self.feed('rock', 8)
        self.assertEqual(self.events[-1], 'menu_select')

    def test_reassigning_held_neutral_to_quit_requires_new_neutral_first(self):
        self.feed('fist', 20)
        self.menu.set_poses(dict(MAPPING, fist='cmd_quit', rock='fist'))
        info = self.feed('fist', 20)
        self.assertIn('Trỏ + út', info['prompt'])
        self.feed(None, 10)
        self.feed('fist', 20)
        self.assertEqual(self.events, [])
        self.feed('rock', 6)
        self.feed('fist', 20)
        self.assertEqual(self.events, ['cmd_quit'])

    def test_scene_changes_and_reapplying_the_same_layout(self):
        self.menu.set_poses(MAPPING)
        for _ in range(15):
            self.menu.set_poses(dict(MAPPING))
            self.feed('four')
        self.assertEqual(self.menu.carry_pose(), 'four')
        self.menu.reset(self.menu.carry_pose())
        self.feed('four', 20)
        self.assertEqual(self.events, ['cmd_save'])
        self.feed('fist', 5)
        self.feed('four', 15)
        self.assertEqual(self.events, ['cmd_save', 'cmd_save'])
