import unittest

from control_bindings import Controls
from gesture_control import GestureController
from test_bundle_replay import hand


class CameraShortcuts(unittest.TestCase):
    def test_library_poses_auto_reload_but_index_is_only_a_pen(self):
        expected = dict(thumb='Q', open='R', rock='SWORDS', pinky='Q', two='SOUL', three='E', four='R')
        for pose, action in expected.items():
            with self.subTest(pose=pose):
                ctl = GestureController(reserve_index=True, right_draw_only=True)
                ctl.set_context(True)
                hits = []
                for i in range(34):
                    ctl.feed_frame([hand(pose)], i / 20, 640, 480, handedness=('Right',))
                    hits.extend((i, event.action) for event in ctl.poll())
                self.assertGreaterEqual(len(hits), 2)
                self.assertTrue(all(name == action for _, name in hits))
                self.assertEqual([b-a for (a, _), (b, _) in zip(hits, hits[1:])], [10]*(len(hits)-1))
        ctl = GestureController(reserve_index=True, right_draw_only=True)
        ctl.set_context(True)
        for i in range(25):
            ctl.feed_frame([hand('one')], i / 20, 640, 480, handedness=('Right',))
        self.assertTrue(ctl.pen.drawing)
        self.assertFalse(ctl.poll())

    def test_circle_uses_the_assigned_spell(self):
        from test_bundle_replay import DATA
        ctl = GestureController(reserve_index=True, right_draw_only=True)
        ctl.set_camera_shortcuts({'O': 'E'})
        ctl.set_context(True)
        tick = 0
        for i, (x, y) in enumerate(DATA['paths']['O']):
            mark = hand('one', dx=.165*(x-.5), dy=.22*(y-.5))
            for _ in range(12 if i == 0 else 1):
                tick += 1
                ctl.feed_frame([mark], tick/20, 640, 480, handedness=('Right',))
        for _ in range(9):
            tick += 1
            ctl.feed_frame([hand('fist')], tick/20, 640, 480, handedness=('Right',))
        self.assertEqual([(e.action, e.token) for e in ctl.poll()], [('E', 'draw.O')])

    def test_assignment_round_trips_and_can_disable_a_pose(self):
        controls = Controls()
        controls.change({'id': 'camera/thumb'}, 'hand', '')
        saved = Controls(controls.export())
        ctl = GestureController(reserve_index=True, right_draw_only=True)
        ctl.set_camera_shortcuts(saved.camera_shortcuts)
        ctl.set_context(True)
        for i in range(25):
            ctl.feed_frame([hand('thumb')], i / 20, 640, 480, handedness=('Right',))
        self.assertFalse(ctl.poll())
