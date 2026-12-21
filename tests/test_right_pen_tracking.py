import json
from pathlib import Path
import unittest

import kit_path  # noqa: F401
from gesture_kit import strokes
from gesture_kit.strokes import AirDrawing
from gesture_control import GestureController, cv2
from test_slot_gestures import hand
from types import SimpleNamespace


class RightPenTracking(unittest.TestCase):
    def test_camera_starts_cleanly_only_after_half_a_second(self):
        pen = AirDrawing()
        for t, tip in ((0., (.2, .3)), (.2, (.3, .3)), (.4, (.4, .3)), (.49, (.5, .3))):
            pen.update(tip, True, 'one', t, right_only=True, camera_aspect=4/3)
            self.assertFalse(pen.drawing)
            self.assertEqual(pen.points, [])
        pen.update((.6, .3), True, 'one', .5, right_only=True, camera_aspect=4/3)
        self.assertTrue(pen.drawing)
        self.assertEqual(pen.points, [(.6, .3)])

    def test_lowering_index_during_countdown_restarts_wait(self):
        pen = AirDrawing()
        for t, pointing in ((0., True), (.2, True), (.3, False), (.4, True), (.89, True)):
            pen.update((.4, .3), pointing, 'one' if pointing else 'fist', t,
                       right_only=True, camera_aspect=4/3)
        self.assertFalse(pen.drawing)
        pen.update((.4, .3), True, 'one', .9, right_only=True, camera_aspect=4/3)
        self.assertTrue(pen.drawing)

    def test_short_camera_dropout_keeps_stroke_without_adding_points(self):
        pen = AirDrawing()
        for t, point in ((0, (.3, .3)), (.1, (.32, .3)), (.21, (.35, .3)), (.25, (.4, .3))):
            pen.update(point, True, 'one', t, right_only=True)
        points = pen.points[:]
        pen.update(None, False, None, .30, right_only=True)
        pen.update(None, False, None, .42, right_only=True)
        self.assertTrue(pen.drawing)
        self.assertEqual(pen.points, points)
        pen.update((.45, .3), True, 'one', .46, right_only=True)
        self.assertEqual(pen.points[-1], (.45, .3))
        pen.update(None, False, None, .50, right_only=True)
        pen.update(None, False, None, 1.01, right_only=True)
        self.assertFalse(pen.drawing)

    def test_reacquired_hand_cannot_join_two_distant_strokes(self):
        pen = AirDrawing()
        for i in range(17):
            pen.update((.3, .3), True, 'one', i*.04, right_only=True, camera_aspect=4/3)
        self.assertTrue(pen.drawing)
        pen.update(None, False, None, .68, right_only=True, camera_aspect=4/3)
        pen.update((.75, .7), True, 'one', .72, right_only=True, camera_aspect=4/3)
        self.assertEqual(pen.points, [(.3, .3)])
        self.assertTrue(pen.drawing)
        self.assertIn('cuối nét', pen.message)
        # Giữ nguyên ở điểm xa không được tự nối thêm điểm.
        pen.update((.75, .7), True, 'one', .76, right_only=True, camera_aspect=4/3)
        self.assertEqual(pen.points, [(.3, .3)])
        # Về gần cuối nét thì tiếp tục vẽ bình thường.
        pen.update((.32, .33), True, 'one', .80, right_only=True, camera_aspect=4/3)
        self.assertEqual(pen.points[-1], (.32, .33))

    def test_keeps_start_of_line_while_arming(self):
        pen = AirDrawing()
        for i in range(7):
            pen.update((.3 + .01*i, .3), True, 'one', .04*i, right_only=True)
        self.assertTrue(pen.drawing)
        self.assertEqual(pen.points[0], (.3, .3))

    def test_same_pixel_shapes_are_recognized_in_different_camera_aspects(self):
        bundle = Path(strokes.__file__).with_name('game_samples.json')
        paths = json.loads(bundle.read_text(encoding='utf8'))['paths']
        for name, path in paths.items():
            for shape in (path, path[::-1]):
                samples = strokes.resample(shape)
                for aspect in (4/3, 16/9):
                    with self.subTest(name=name, aspect=aspect):
                        pen = AirDrawing()
                        pen.points = [(.35 + .16*x/aspect, .35 + .16*y) for x, y in samples]
                        self.assertEqual(pen.finish(1., camera_aspect=aspect), name)

    def test_isolated_camera_spike_does_not_distort_v_and_caret(self):
        for name, path in (('V', [(0., 0.), (.5, 1.), (1., 0.)]),
                           ('CARET', [(0., 1.), (.5, 0.), (1., 1.)])):
            samples = strokes.resample(path)
            for source in (samples, samples[::-1]):
                for aspect in (4/3, 16/9):
                    with self.subTest(name=name, aspect=aspect):
                        pen = AirDrawing()
                        pen.points = [(.4 + .20*x/aspect, .32 + .20*y) for x, y in source]
                        pen.points.insert(11, (.12, .79))
                        self.assertEqual(pen.finish(1., camera_aspect=aspect), name)

    def test_bundle_circle_is_actually_loaded_into_template_bank(self):
        bundle = Path(strokes.__file__).with_name('game_samples.json')
        circle = json.loads(bundle.read_text(encoding='utf8'))['paths']['O']
        self.assertIn(('O', strokes.resample(circle)), strokes.TEMPLATES)

    def test_lost_frames_do_not_count_as_fist_confirmation(self):
        pen = AirDrawing()
        for i in range(10):
            pen.update((.3 + .02*i, .3), True, 'one', .04*i, right_only=True)
        pen.update((.5, .3), False, 'fist', .40, right_only=True)
        pen.update(None, False, None, .44, right_only=True)
        pen.update((.5, .3), False, 'fist', .58, right_only=True)
        self.assertTrue(pen.drawing)
        pen.update((.5, .3), False, 'fist', .95, right_only=True)
        self.assertFalse(pen.drawing)

    def test_next_stroke_arms_after_half_second_reload_without_lowering_hand(self):
        pen = AirDrawing(stroke_delay=.4)
        pen.finish(1., camera_aspect=4/3)
        self.assertFalse(pen.wait_release)
        for t in (1.1, 1.49, 1.5, 1.99):
            pen.update((.4, .3), True, 'one', t, right_only=True, camera_aspect=4/3)
            self.assertFalse(pen.drawing)
        pen.update((.4, .3), True, 'one', 2., right_only=True, camera_aspect=4/3)
        self.assertTrue(pen.drawing)

    def test_sparse_but_clear_z_and_unbound_o_have_distinct_feedback(self):
        ctl = GestureController(reserve_index=True, right_draw_only=True)
        ctl.set_camera_shortcuts({'O': ''})
        pen = ctl.pen
        pen.points = [(x * .09, y * .12) for x, y in
                      [(0, 0), (.5, 0), (1, 0), (.5, .5), (0, 1), (.5, 1), (1, 1)]]
        self.assertEqual(pen.finish(1., camera_aspect=4/3), 'Z')
        self.assertEqual(pen.verdict, 'Đã nhận nét Z')
        circle = next(points for name, points in strokes.TEMPLATES if name == 'O')
        pen.points = [(x * .09, y * .12) for x, y in circle]
        self.assertIsNone(pen.finish(2., camera_aspect=4/3))
        self.assertEqual(pen.verdict, 'Nét O chưa gán')
        pen.points = [(0., 0.), (.02, .01)]
        self.assertIsNone(pen.finish(3., camera_aspect=4/3))
        self.assertEqual(pen.verdict, 'Nét quá ngắn')

    @unittest.skipIf(cv2 is None, 'Camera dependencies unavailable')
    def test_preview_marks_index_not_the_palm_or_an_older_stroke_point(self):
        import numpy as np
        ctl = GestureController(reserve_index=True, right_draw_only=True)
        points = [SimpleNamespace(x=x, y=y) for x, y in hand('one', .36)]
        tip = points[8]
        frame = np.zeros((360, 640, 3), dtype=np.uint8)
        for trail in ([], [(.20, .20), (.25, .25)]):
            raw, w, h = ctl._make_preview(frame, trail, [points], handedness=('Right',))
            image = np.frombuffer(raw, dtype=np.uint8).reshape(h, w, 3)
            self.assertTrue(image[round(tip.y*(h-1)), round(tip.x*(w-1))].any())
            self.assertFalse(image[round(points[0].y*(h-1)), round(points[0].x*(w-1))].any())
