"""Exercise the camera HUD without capturing frames or creating a game."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

import pygame

import camera_preview


class CameraPreviewTests(unittest.TestCase):
    def setUp(self):
        self.info = dict(state='running', preview=(b'', 320, 240))
        self.game = SimpleNamespace(
            gesture=SimpleNamespace(snapshot=lambda: self.info),
            state='play', menu_scene=Mock(return_value=None),
            training=False, preview_visible=True)
        self.surface = pygame.Surface((480, 270))
        self.text, self.panel = Mock(), Mock()

    def draw(self):
        camera_preview.draw(self.game, self.surface, self.text, None, self.panel)
        return self.game._preview_rect

    def test_frame_keeps_aspect_in_both_modes_without_labels(self):
        for training, top in [(False, 46), (True, 62)]:
            self.game.training = training
            for source, size in [((320, 240), (100, 75)), ((640, 360), (100, 56)),
                                 ((360, 640), (42, 75)), ((480, 480), (75, 75))]:
                self.info['preview'] = (b'', *source)
                rect = self.draw()
                self.assertEqual(rect.topright, (473, top))
                self.assertEqual(rect.size, size)
                self.assertTrue(self.surface.get_rect().contains(rect.inflate(4, 4)))
                self.assertNotEqual(self.surface.get_at((473, top))[:3], (0, 0, 0))
        self.text.assert_not_called()
        self.panel.assert_not_called()

    def test_hidden_camera_clears_previous_frame(self):
        for scene in ('market', 'elements', 'menu', 'story'):
            self.game.menu_scene.return_value = None
            self.assertTrue(self.draw())
            self.game.menu_scene.return_value = scene
            self.assertFalse(self.draw())
        self.game.menu_scene.return_value = None
        self.game.state = 'pause'
        self.assertFalse(self.draw())
        self.game.state = 'play'
        self.info['state'] = 'off'
        self.assertFalse(self.draw())
        self.game.gesture = None
        self.assertFalse(self.draw())
        self.text.assert_not_called()
        self.panel.assert_not_called()

    def test_loading_and_failure_only_show_status(self):
        for state, label in [('loading', 'Đang mở camera'), ('error', 'Lỗi camera')]:
            self.info['state'] = state
            self.assertFalse(self.draw())
            self.assertIn(label, self.text.call_args.args[1])
        self.assertEqual(self.text.call_count, 2)
        self.info.update(state='running', preview=None)
        self.assertFalse(self.draw())
        self.assertIn('Đang mở camera', self.text.call_args.args[1])

    def test_preview_preserves_aspect_and_only_draws_ink(self):
        from gesture_control import GestureController, cv2
        if cv2 is None:
            self.skipTest('Camera dependencies unavailable')
        import numpy as np
        controller = GestureController()
        stroke = [(.1, .75), (.3, .75)]
        for (w, h), expected in [((640, 360), (320, 180)), ((360, 640), (135, 240)),
                                 ((640, 480), (320, 240))]:
            frame = np.full((h, w, 3), (32, 74, 110), dtype=np.uint8)
            raw, width, height = controller._make_preview(frame, stroke)
            self.assertEqual((width, height), expected)
            rgb = np.frombuffer(raw, dtype=np.uint8).reshape(height, width, 3)
            self.assertEqual(tuple(rgb[round((height-1)*.75), round(.2*width)]), (255,230,125))
            clean = cv2.resize(frame, expected, interpolation=cv2.INTER_AREA)
            self.assertTrue(np.array_equal(rgb[:, width//2:], clean[:, width//2:]))
            self.assertTrue(np.array_equal(rgb[:height//2], clean[:height//2]))
            # After confirmation or cancellation no ink or tracking marks may persist.
            self.assertEqual(controller._make_preview(frame, [])[0], clean.tobytes())

    def test_two_hand_halos_follow_palms_and_leave_fingers_clear(self):
        from gesture_control import GestureController, cv2
        if cv2 is None:
            self.skipTest('Camera dependencies unavailable')
        import numpy as np
        controller = GestureController()
        frame = np.full((240, 320, 3), 60, dtype=np.uint8)
        def palm(x):
            hand = [SimpleNamespace(x=x, y=.5) for _ in range(21)]
            hand[0].y = .6
            hand[8].y = .2
            return hand
        left, right = palm(.25), palm(.75)
        raw, w, h = controller._make_preview(frame, [], [right, left])
        rgb = np.frombuffer(raw, dtype=np.uint8).reshape(h, w, 3)
        # Mid-palm y=.52 with a radius of fifteen pixels, clear inside.
        for x, color in [(80, (80,248,221)), (239, (255,184,74))]:
            self.assertTrue(np.allclose(rgb[124, x+15], .7*60 + .3*np.array(color), atol=1))
            self.assertTrue((rgb[124, x] == 60).all())
        self.assertTrue((rgb[:85] == 60).all())
        self.assertEqual(controller._make_preview(frame, [], [[], palm(float('nan'))])[0], frame.tobytes())
        self.assertEqual(controller._make_preview(frame, [])[0], frame.tobytes())
        self.assertTrue((frame == 60).all())

    def test_ink_endpoint_replaces_right_palm_during_drawing(self):
        from gesture_control import GestureController, cv2
        if cv2 is None:
            self.skipTest('Camera dependencies unavailable')
        import numpy as np
        controller = GestureController()
        frame = np.full((240, 320, 3), 245, dtype=np.uint8)
        right = [SimpleNamespace(x=.8, y=.75)] * 21
        stroke = [(.60,.2), (.80,.2)]
        raw, w, h = controller._make_preview(frame, stroke, hands=[right])
        rgb = np.frombuffer(raw, dtype=np.uint8).reshape(h, w, 3)
        self.assertTrue(np.allclose(rgb[48, 255], (255,237,157), atol=1))
        self.assertEqual(tuple(rgb[48, 220]), (255,230,125))
        self.assertTrue((rgb[90:] == 245).all())
        self.assertEqual(len(controller._make_preview(frame, [(.999,.999)], [right])[0]), frame.nbytes)

    def test_opacity_levels_and_off_mode_keep_ink(self):
        from gesture_control import GestureController, cv2
        if cv2 is None:
            self.skipTest('Camera dependencies unavailable')
        import numpy as np
        controller = GestureController()
        self.assertEqual(controller.hand_fx_level, 1)
        frame = np.full((240, 320, 3), 60, dtype=np.uint8)
        hand = [SimpleNamespace(x=.75, y=.5) for _ in range(21)]
        hand[0].y = .60
        hand[8].y = .20
        stroke = [(.55,.25), (.75,.25)]
        controller.hand_fx_level = 0
        self.assertEqual(controller._make_preview(frame, [], [hand])[0], frame.tobytes())
        self.assertEqual(controller._make_preview(frame, stroke, [hand]), controller._make_preview(frame, stroke))
        for level, alpha in enumerate((0., .30, .55, .85)):
            controller.hand_fx_level = level
            raw = controller._make_preview(frame, [], [hand])[0]
            red = np.frombuffer(raw, dtype=np.uint8).reshape(frame.shape)[124, 254, 0]
            self.assertAlmostEqual(float(red), 60 + alpha*(255-60), delta=1)

    def test_closed_hand_contracts_halo_and_reduced_motion_stops_sparks(self):
        from gesture_control import GestureController, cv2
        from unittest.mock import patch
        if cv2 is None:
            self.skipTest('Camera dependencies unavailable')
        import numpy as np
        controller = GestureController()
        controller.hand_fx_level = 3
        frame = np.full((240, 320, 3), 60, dtype=np.uint8)
        hand = [SimpleNamespace(x=.25, y=.5) for _ in range(21)]
        hand[0].y = .60
        hand[8].y = .20
        def render(t):
            with patch('gesture_control.time.monotonic', return_value=t):
                raw = controller._make_preview(frame, [], [hand])[0]
            return np.frombuffer(raw, dtype=np.uint8).reshape(frame.shape)
        moving = render(0)
        self.assertTrue((moving[:65] != 60).any())
        self.assertFalse(np.array_equal(moving, render(.35)))
        controller.reduced_motion = True
        still = render(0)
        self.assertTrue((still[:65] == 60).all())
        self.assertTrue(np.array_equal(still, render(.35)))
        hand[8].y = .58
        fist = render(0)
        self.assertGreater(fist[124, 90, 1], 200)
        self.assertLess(fist[124, 95, 1], still[124, 95, 1])
