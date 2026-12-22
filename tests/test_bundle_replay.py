"""Replay the supplied GestureKit landmarks through the actual Pygame controller."""
import json
from pathlib import Path
import unittest
from gesture_control import GestureController
from hand_actions import CONFIG
from gesture_kit import strokes

DATA = json.loads(Path(strokes.__file__).with_name('game_samples.json').read_text())
ACTIONS = {slot['key']: slot['action'] for slot in CONFIG['slots']}
ACTIONS.update({'1': 'potion_hp', '2': 'potion_mp'})


def hand(name, left=False, dx=0, dy=0):
    return [((1-x if left else x)+dx, y+dy) for x,y in DATA['poses'][name]]


class BundleReplay(unittest.TestCase):
    def start(self, preset):
        self.controller = GestureController(preset=preset)
        self.controller.set_context(True, training=False, has_target=True)
        self.t = 0

    def feed(self, *hands, frames=1):
        for _ in range(frames):
            self.t += .05
            self.controller.feed_frame(hands, self.t, 640, 480)
        return [event.action for event in self.controller.poll()]

    def test_gesturekit_quick(self):
        for preset, cfg in DATA['bindings']['presets'].items():
            for pose, key in {**DATA['bindings']['right'], cfg['energy']:'2'}.items():
                with self.subTest(preset=preset, pose=pose):
                    self.start(preset)
                    expected = [] if pose == 'thumb' else [ACTIONS[key]]
                    self.assertEqual(self.feed(hand('fist', True),hand(pose),frames=40),expected)

    def test_gesturekit_drawing(self):
        for preset, cfg in DATA['bindings']['presets'].items():
            for name, key in cfg['strokes'].items():
                points = DATA['paths']['DOUBLE_V' if name=='W' else name]
                for path in (points,points[::-1]):
                    with self.subTest(preset=preset, name=name, start=path[0]):
                        self.start(preset)
                        hits = []
                        for i,(x,y) in enumerate(path):
                            right = hand('one',dx=.22*(x-.5),dy=.22*(y-.5))
                            hits.extend(self.feed(hand('open',True),right,frames=8 if not i else 1))
                        hits.extend(self.feed(hand('one', True),right,frames=15))
                        self.assertEqual(hits,[ACTIONS[key]])

    def test_default_camera_maps_every_enabled_bundle_stroke_after_countdown(self):
        for preset, cfg in DATA['bindings']['presets'].items():
            for name, key in cfg['strokes'].items():
                points = DATA['paths']['DOUBLE_V' if name == 'W' else name]
                for path in (points, points[::-1]):
                    with self.subTest(preset=preset, name=name, start=path[0]):
                        ctl = GestureController(preset=preset, reserve_index=True, right_draw_only=True)
                        ctl.set_context(True)
                        frame = 0
                        def feed(pose, count=1):
                            nonlocal frame
                            for _ in range(count):
                                frame += 1
                                ctl.feed_frame([pose], frame / 20, 640, 480, handedness=('Right',))
                            return [event.action for event in ctl.poll()]

                        hits = []
                        for i, (x, y) in enumerate(path):
                            hits.extend(feed(hand('one', dx=.165*(x-.5), dy=.22*(y-.5)), 12 if i == 0 else 1))
                        self.assertEqual(hits, [])
                        self.assertEqual(feed(hand('fist'), 8), [ACTIONS[key]])
