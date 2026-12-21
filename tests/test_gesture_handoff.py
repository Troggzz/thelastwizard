"""Regression tests for Gesture_Handoff.xlsx & Gesture_Codex integration."""
import math
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ['SDL_VIDEODRIVER'] = os.environ['SDL_AUDIODRIVER'] = 'dummy'

import main
import market_view
import balance_config as cfg
from gesture_control import GestureController
from gesture_kit import classify_hand, confirmation_finger
from gesture_kit.strokes import _c_points, _infinity_points, _star_points


def make_hand(pose, x=.74, y=.68):
    """Build 21 normalized hand landmarks for all poses including ok & single fingers."""
    pts = [(x, y)] * 21
    # Default curled thumb
    pts[1] = (x - .02, y - .02)
    pts[2] = (x - .03, y - .04)
    pts[3] = (x - .04, y - .06)
    pts[4] = (x - .04, y - .065)

    raised_map = {
        'fist': (),
        'thumb': (),
        'one': (8,),
        'two': (8, 12),
        'three': (8, 12, 16),
        'four': (8, 12, 16, 20),
        'open': (8, 12, 16, 20),
        'rock': (8, 20),
        'pinky': (20,),
        'middle': (12,),
        'ring': (16,),
        'ok': (12, 16, 20),
    }
    raised = raised_map[pose]
    for i, tip in enumerate((8, 12, 16, 20)):
        px = x + (i - 1) * .03
        pts[tip - 3:tip + 1] = [
            (px, y - d) for d in (.10, .13, .15, .21 if tip in raised else .06)
        ]
    if pose == 'open':
        pts[4] = (x - .15, y - .09)
    elif pose == 'thumb':
        pts[4] = (x - .04, y - .20)
    elif pose == 'ok':
        # Touch thumb tip (4) and index tip (8) above palm length (> 1.03 * palm)
        pts[4] = (x - .03, y - .12)
        pts[8] = (x - .028, y - .122)
    return pts


def stroke_path(name):
    if name == 'L':
        verts = [(0, 0), (0, 1), (1, 1)]
    elif name == 'W':
        verts = [(0, 0), (.25, 1), (.5, 0), (.75, 1), (1, 0)]
    elif name == 'V':
        verts = [(0, 0), (.5, 1), (1, 0)]
    elif name == 'CARET':
        verts = [(0, 1), (.5, 0), (1, 1)]
    elif name == 'Z':
        verts = [(0, 0), (1, 0), (0, 1), (1, 1)]
    elif name == 'C':
        return _c_points()
    elif name == 'star':
        verts = _star_points()
    elif name == 'infinity':
        return _infinity_points()
    else:
        raise KeyError(name)
    out = []
    for (ax, ay), (bx, by) in zip(verts, verts[1:]):
        for i in range(12):
            out.append((ax + (bx - ax) * i / 12, ay + (by - ay) * i / 12))
    out.append(verts[-1])
    return out


class GestureHandoffTests(unittest.TestCase):
    def setUp(self):
        self.c = GestureController()
        self.c.set_context(True, training=False, has_target=True)
        self.t = 0.0

    def feed(self, *hands, n=1, eyes=None):
        for _ in range(n):
            self.t += 0.05
            self.c.feed_frame(hands, self.t, 640, 480, eyes_closed=eyes)
        return [e.action for e in self.c.poll()]

    def draw(self, name, confirm='thumb', reverse=False, eyes=False):
        pts = stroke_path(name)
        if reverse:
            pts = list(reversed(pts))
        # Ensure previous release & stroke delay elapsed
        self.feed(n=12)
        for i, (px, py) in enumerate(pts):
            right = make_hand('one', .62 + .18 * px, .51 + .18 * py)
            self.feed(make_hand('open', .25), right, n=7 if i == 0 else 1, eyes=eyes)
        self.assertEqual(self.c.poll(), [])
        last = pts[-1]
        right = make_hand('one', .62 + .18 * last[0], .51 + .18 * last[1])
        if confirm == 'eyes':
            return self.feed(make_hand('open', .25), right, n=12, eyes=True)
        return self.feed(make_hand(confirm, .25), right, n=8, eyes=eyes)

    def test_pose_classification_ok_and_pinky(self):
        ok_pose = classify_hand([(x * 640, y * 480) for x, y in make_hand('ok')])
        self.assertIsNotNone(ok_pose)
        self.assertEqual(ok_pose.gesture, 'ok')
        pinky_pose = classify_hand([(x * 640, y * 480) for x, y in make_hand('pinky')])
        self.assertIsNotNone(pinky_pose)
        self.assertEqual(pinky_pose.gesture, 'pinky')
        self.assertEqual(confirmation_finger(pinky_pose), 4)

    def test_easy_preset_strokes_and_potions(self):
        self.assertEqual(self.c.preset, 'easy')
        for name, expected in [('W', 'SWORDS'), ('V', 'GRAVITY'), ('CARET', 'METEOR'),
                               ('L', 'DRAGON'), ('C', 'CHAINS'), ('Z', 'SLOT9')]:
            for rev in (False, True):
                with self.subTest(stroke=name, reverse=rev):
                    self.assertEqual(self.draw(name, reverse=rev), [expected])
        # Right thumb -> potion_hp once, holding does not repeat
        self.feed(n=10)
        self.assertEqual(self.feed(make_hand('thumb'), n=10), ['potion_hp'])
        self.assertEqual(self.feed(make_hand('thumb'), n=20), [])
        # Right OK -> potion_mp once, Rock does not trigger in easy preset
        self.feed(n=6)
        self.assertEqual(self.feed(make_hand('rock'), n=15), [])
        self.feed(n=6)
        self.assertEqual(self.feed(make_hand('ok'), n=10), ['potion_mp'])
        self.assertEqual(self.feed(make_hand('ok'), n=20), [])

    def test_original_preset_strokes_and_rock(self):
        self.c.set_preset('original')
        for name, expected in [('star', 'DRAGON'), ('infinity', 'CHAINS'), ('Z', 'SLOT9')]:
            for rev in (False, True):
                with self.subTest(stroke=name, reverse=rev):
                    self.assertEqual(self.draw(name, reverse=rev), [expected])
        self.feed(n=10)
        self.assertEqual(self.feed(make_hand('ok'), n=15), [])
        self.feed(n=6)
        self.assertEqual(self.feed(make_hand('rock'), n=10), ['potion_mp'])

    def test_move_while_casting_and_drinking(self):
        # Drag left fist right while casting Q and drinking HP potion
        self.feed(make_hand('fist', .22), n=2)
        events = self.feed(make_hand('fist', .31), make_hand('one'), n=10)
        self.assertGreater(self.c.snapshot()['navigation']['move'], 0.0)
        self.assertEqual(events, ['Q'])
        # Switch right hand to thumb while still moving
        self.feed(make_hand('fist', .31), n=2)
        events = self.feed(make_hand('fist', .31), make_hand('thumb'), n=10)
        self.assertEqual(events, ['potion_hp'])

    def test_any_single_left_finger_confirms_without_firing_other_command(self):
        for finger in ('thumb', 'one', 'middle', 'ring', 'pinky'):
            with self.subTest(finger=finger):
                self.assertEqual(self.draw('L', confirm=finger), ['DRAGON'])
                # Holding the same confirm finger after stroke must NOT trigger U / F / Esc
                self.assertEqual(self.feed(make_hand(finger, .25), n=20), [])

    def test_left_hand_holds_target_upgrade_pause(self):
        # No target -> left one does not fire interact
        self.c.set_context(True, training=False, has_target=False)
        self.assertEqual(self.feed(make_hand('one', .25), n=20), [])
        # With target -> fires interact once
        self.c.set_context(True, training=False, has_target=True)
        self.assertEqual(self.feed(make_hand('one', .25), n=20), ['interact'])
        # Left pinky -> upgrade (U)
        self.feed(n=6)
        self.assertEqual(self.feed(make_hand('pinky', .25), n=20), ['upgrade'])
        # Left thumb stationary -> cmd_pause (Esc)
        self.feed(n=6)
        self.assertEqual(self.feed(make_hand('thumb', .25), n=20), ['cmd_pause'])

    def test_training_only_motions_and_pairs(self):
        # Outside training: pairs do not fire DRAGON (right 'one' just casts Q)
        self.c.set_context(True, training=False)
        self.assertNotIn('DRAGON', self.feed(make_hand('two', .25), make_hand('one'), n=20))
        # Inside training: pair fires DRAGON
        self.c.set_context(True, training=True)
        self.feed(n=4)
        self.assertEqual(self.feed(make_hand('two', .25), make_hand('one'), n=20), ['DRAGON'])

    def test_shop_left_only_and_vertical_category_swipe(self):
        self.c.set_context(False, shop=True, menu='market')
        # Right hand alone is ignored in shop
        self.assertEqual(self.feed(make_hand('one', .75), n=20), [])
        # Rest fist to release entry guard, then left hand vertical swipe switches category
        self.feed(make_hand('fist', .25, .60), n=4)
        self.feed(make_hand('open', .25, .60), n=2)
        self.feed(make_hand('open', .25, .48), n=1)
        events = self.feed(make_hand('open', .25, .38), n=1)
        self.assertEqual(events, ['menu_up'])
        # Return downward must not trigger menu_down
        self.assertEqual(self.feed(make_hand('open', .25, .58), n=3), [])
        # Left pinky 0.7s closes shop
        self.feed(make_hand('fist', .25, .58), n=4)
        self.assertEqual(self.feed(make_hand('pinky', .25, .58), n=18), ['menu_back'])

    def test_keyboard_cancels_drawing_and_auto_attack(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        with patch.object(main, 'SAVE_PATH', Path(tmp.name) / 'save.json'):
            g = main.Game()
            g.gesture = self.c  # Luồng hai tay chỉ còn trong bộ kiểm tra tương thích.
            g.start_new_game()
            g.character_intro = 0
            g.school = 'FIRE'
            g.campaign.intro_safe = False
            g.campaign.current = None
            # Put controller into active drawing state
            g.gesture.set_context(True, training=False)
            t = 0.0
            for _ in range(8):
                t += 0.05
                g.gesture.feed_frame([make_hand('open', .25), make_hand('one', .72, .55)], t, 640, 480)
            self.assertTrue(g.gesture.pen.drawing)
            # Pressing Esc while drawing only cancels stroke, does NOT pause
            g.handle_key(main.pygame.K_ESCAPE)
            self.assertEqual(g.state, 'play')
            self.assertFalse(g.gesture.pen.drawing)
            # Shop UP/DOWN switches categories
            g.campaign.shop_open = True
            g.market_index = market_view.FIRST[0]
            g.handle_key(main.pygame.K_DOWN)
            self.assertEqual(g.market_index, market_view.FIRST[1])
            g.handle_key(main.pygame.K_UP)
            self.assertEqual(g.market_index, market_view.FIRST[0])
            # Auto-attack hits nearby enemy when enabled
            g.campaign.shop_open = False
            g.gesture.cancel_input()
            if g.enemies:
                e = g.enemies[0]
                e.dead = False
                e.x = g.player.x + 28
                e.y = g.player.y
                hp_before = e.hp
                g.controls.auto_attack = True
                g.player.attack_cd = 0.0
                for _ in range(6):
                    g.update(0.05)
                self.assertLess(e.hp, hp_before)


if __name__ == '__main__':
    unittest.main()
