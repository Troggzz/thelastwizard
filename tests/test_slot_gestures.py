"""Generated 21-point input through the live controller. No camera or game instance."""
import json
import math
from pathlib import Path
import unittest

from gesture_control import GestureController
from hand_actions import BINDINGS, STROKES, ACTIONS, PAIRS, SLOT_HINTS
import journey_spells as journey
from menu_hand import MenuHand


ROOT = Path(__file__).resolve().parents[1]
POSES = {'one': (8,), 'two': (8, 12), 'three': (8, 12, 16), 'four': (8, 12, 16, 20),
         'rock': (8, 20), 'open': (8, 12, 16, 20), 'fist': (), 'thumb': (), 'pinky': (20,), 'ok': (12, 16, 20)}


def hand(pose, x=.74, y=.68):
    points = [(x, y)] * 21
    points[2:5] = [(x-.03, y-.04), (x-.04, y-.06), (x-.04, y-.065)]
    if pose == 'open':
        points[4] = (x-.15, y-.09)
    if pose == 'thumb':
        points[4] = (x-.04, y-.2)
    for i, tip in enumerate((8, 12, 16, 20)):
        px = x + (i-1)*.03
        points[tip-3:tip+1] = [(px, y-d) for d in (.1, .13, .15, .21 if tip in POSES[pose] else .06)]
    if pose == 'ok':
        points[4] = (x-.03, y-.12)
        points[8] = (x-.028, y-.122)
    return points


def path(name):
    if name == 'O':
        return [(.5+.5*math.cos(i*math.tau/48), .5+.5*math.sin(i*math.tau/48)) for i in range(49)]
    if name == 'C':
        from gesture_kit.strokes import _c_points
        return _c_points()
    vertices = {'V': [(0,0),(.5,1),(1,0)], 'CARET': [(0,1),(.5,0),(1,1)],
                'Z': [(0,0),(1,0),(0,1),(1,1)], 'DOUBLE_V': [(0,0),(.25,1),(.5,0),(.75,1),(1,0)],
                'L': [(0,0),(0,1),(1,1)],
                'square': [(0,0),(1,0),(1,1),(0,1),(0,0)]}[name]
    return [(a+(c-a)*i/12,b+(d-b)*i/12) for (a,b),(c,d) in zip(vertices,vertices[1:]) for i in range(13)]


class SlotGestures(unittest.TestCase):
    def setUp(self):
        self.c = GestureController()
        self.c.set_context(True)
        self.tick = 0

    def feed(self, *hands, n=1):
        for _ in range(n):
            self.tick += 1
            self.c.feed_frame(hands, self.tick*.05, 640, 480)

    def draw(self, name):
        for i, (x,y) in enumerate(path(name)):
            right = hand('one', .62+.18*x, .51+.18*y)
            self.feed(hand('open', .25), right, n=7 if i == 0 else 1)
        self.assertEqual(self.c.poll(), [])
        self.feed(hand('thumb', .25), right, n=8)
        return [e.action for e in self.c.poll()]

    def test_holds_and_reset(self):
        for pose, binding in BINDINGS.items():
            with self.subTest(pose=pose):
                self.feed(n=7)
                self.feed(hand(pose), n=3)
                self.assertEqual(self.c.poll(), [])
                self.feed(n=2)
                self.feed(hand(pose), n=4)
                self.assertEqual(self.c.poll(), [])
                self.feed(hand(pose), n=math.ceil(binding.hold/.05)+1)
                events = self.c.poll()
                self.assertEqual([e.action for e in events], [binding.action])
                self.assertEqual(events[0].gesture, pose)
                self.assertGreaterEqual(self.c.snapshot()['confidence'], 4/6)

    def test_strokes_and_negative(self):
        for shape, action in STROKES.items():
            with self.subTest(shape=shape):
                self.feed(n=7)
                self.assertEqual(self.draw(shape), [action])
                self.assertGreaterEqual(self.c.pen.score, .80)
        self.feed(n=7)
        self.assertEqual(self.draw('square'), [])

    def test_context_changes_and_control_priority(self):
        for menu in ('menu', 'market', 'elements', 'story'):
            self.c.set_context(False, menu=menu)
            # Menu & shop chỉ nhận tay trái (x < 0.52)
            self.feed(hand('fist', .25), n=8)
            self.feed(hand('one', .25), n=16)
            self.assertEqual([e.action for e in self.c.poll()], ['story_next' if menu=='story' else 'menu_select'])
            self.c.set_context(True)
            self.feed(hand('one', .25), n=16)
            # Đang kéo cần trái vẫn tung được chiêu phải (E)
            self.feed(hand('fist', .23), hand('three'), n=15)
            self.assertEqual([e.action for e in self.c.poll()], ['E'])

    def test_manifest_matches_runtime(self):
        data = json.loads((ROOT / 'gesture-bindings.json').read_text(encoding='utf8'))
        slots = data['slots']
        self.assertEqual(''.join(s['key'] for s in slots), journey.HOTKEYS)
        self.assertEqual(tuple(s['action'] for s in slots), journey.ACTIONS)
        self.assertTrue(all(s['inputs'] and SLOT_HINTS[s['key']] for s in slots))
        inputs = [(i, s['action']) for s in slots for i in s['inputs']]
        self.assertCountEqual(inputs, [('hold.'+k,v.action) for k,v in BINDINGS.items() if v.action in journey.ACTIONS]
                              + [('draw.'+k,v) for k,v in STROKES.items()])
        self.assertEqual(data['fixed_motions'], {k:v.key for k,v in ACTIONS.items()})
        self.assertTrue(data['runtime_loads_manifest'])
        self.assertFalse(data['webcam_verified'])
        self.assertTrue(data['generated_data_only'])
        self.assertEqual(data['auxiliary'], {'hold.thumb':'potion_hp', 'hold.ok':'potion_mp'})
        self.assertEqual(data['menu'], {k:getattr(MenuHand,k) for k in data['menu']})
        self.assertEqual(data['hold_votes'], self.c.trigger.min_votes)
        self.assertEqual(data['window'], self.c.trigger.history.maxlen)
        for s in slots:
            if s['action'] in journey.SLOTS:
                idx = journey.SLOTS.index(s['action'])
                self.assertEqual(s['school_slot'], idx+1)
                self.assertEqual(len({journey.spell_id(school, idx) for school in journey.SCHOOLS}), 8)
            else:
                self.assertIsNone(s['school_slot'])

    def test_campaign_gestures_cast_the_selected_school_slots(self):
        import tempfile
        from unittest.mock import patch

        import balance_config as cfg
        import main
        import journey_spells as journey

        folder = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(folder.cleanup)
        with patch.object(main, 'SAVE_PATH', Path(folder.name) / 'save.json'):
            game = main.Game()
            game.start_new_game()
            game.character_intro = 0.
            game.finish_pages()
            game.choose_element('confirm')
            self.assertEqual(game.state, 'play')

            controller = GestureController()
            self.addCleanup(controller.stop)
            controller.set_context(True)
            game.gesture = controller
            player = game.player
            player.level = 7

            for school in journey.SCHOOLS:
                game.school = school
                for slot, action in enumerate(journey.SLOTS):
                    controller.reset_input()
                    controller.pen.wait_until = -math.inf
                    pose = ('one', 'three', 'four', 'V', 'CARET', 'L', 'C', 'Z')[slot]
                    self.c = controller
                    if slot >= 3:
                        for i, (x,y) in enumerate(path(pose)):
                            right = hand('one', .62+.18*x, .51+.18*y)
                            self.feed(hand('open', .25), right, n=7 if i == 0 else 1)
                        self.feed(hand('thumb', .25), right, n=8)
                    else:
                        player.level = 1
                        self.feed(hand(pose), n=10)
                    events = controller.poll()
                    self.assertEqual(len(events), 1)
                    event = events[0]
                    expected = journey.spell_id(school, slot)
                    with self.subTest(school=school, pose=pose, action=action):
                        self.assertIsNotNone(event, f'{pose} did not emit {action}')
                        self.assertEqual(event.action, action)
                        self.assertEqual(event.gesture, pose if slot < 3 else 'drawing')
                        if slot >= 3:
                            player.level = 7
                        player.mp = player.max_mp
                        player.spell_cd.clear()
                        game.spell_sequences.clear()
                        game.apply_gesture(event)
                        self.assertEqual([row['key'] for row in game.spell_sequences],
                                         [expected])
