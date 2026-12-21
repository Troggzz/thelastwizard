from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

import kit_path  # noqa: F401
from gesture_kit import camera


@unittest.skipIf(camera.IMPORT_ERROR, 'Camera dependencies unavailable')
class RightCameraPipeline(unittest.TestCase):
    def test_detection_uses_unmirrored_pixels_and_preview_flips_points_once(self):
        import numpy as np

        image = np.zeros((4, 8, 3), dtype=np.uint8)
        image[:, 1] = (0, 0, 255)
        cap = MagicMock()
        cap.read.return_value = True, image
        mark = SimpleNamespace(x=.125, y=.5, z=0.)
        model = MagicMock()
        model.__enter__.return_value = model
        model.detect_for_video.return_value = SimpleNamespace(
            hand_landmarks=[[mark] * 21], handedness=[[SimpleNamespace(category_name='Right')]])
        with patch.object(camera.Camera, '_open_camera', return_value=cap), patch.object(
                camera.mp_vision.HandLandmarker, 'create_from_options', return_value=model):
            webcam = camera.Camera(num_hands=1, face_tracking=False, mirror_preview_only=True)
            frames = webcam.frames('unused.task', MagicMock(is_set=lambda: False))
            _, rgb, hands, _ = next(frames)
            frames.close()
        model_pixels = model.detect_for_video.call_args.args[0].numpy_view()
        self.assertEqual(tuple(model_pixels[0, 1]), (255, 0, 0))
        self.assertEqual(tuple(rgb[0, 6]), (255, 0, 0))
        self.assertEqual(hands[0][0].x, .875)
        self.assertEqual(webcam.handedness, ('Right',))
        cap.release.assert_called_once()
