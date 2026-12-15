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
