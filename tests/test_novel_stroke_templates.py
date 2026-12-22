"""Synthetic camera-coordinate replay for screening new stroke labels."""

import math
import unittest

import kit_path  # noqa: F401
from gesture_kit.strokes import AirDrawing


def polyline(vertices):
    points = []
    for (x, y), (u, v) in zip(vertices, vertices[1:]):
        points.extend((x + (u - x) * i / 9, y + (v - y) * i / 9) for i in range(9))
    return points + [vertices[-1]]


def camera_replay(points, aspect, scale):
    pen = AirDrawing()
    # A fixed shape in pixel space has a narrower normalized x range at 16:9.
    pen.points = [(.2 + x * scale / aspect, .2 + y * scale) for x, y in points]
    return pen.finish(camera_aspect=aspect)


# O/V follow the in-project symbol guide. The unchecked candidates and noise
# are independent geometric fixtures, not exported card paths or user samples.
CIRCLE = [
    (.5 + .5 * math.sin(math.tau * i / 40), .5 - .5 * math.cos(math.tau * i / 40))
    for i in range(41)
]
V = polyline([(0, 0), (.5, .84), (1, 0)])
TRIANGLE = polyline([(.48, .04), (.97, .87), (.04, .9), (.51, .06)])
BOX = polyline([(.02, .06), (.94, .01), (.96, .88), (.05, .94), (.05, .10)])


class NovelStrokeReplayTests(unittest.TestCase):
    def check_replay(self, name, points, expected, *, scale=.32):
        for aspect in (4 / 3, 16 / 9):
            for reverse in (False, True):
                with self.subTest(stroke=name, aspect=aspect, reverse=reverse, scale=scale):
                    self.assertEqual(camera_replay(points[::-1] if reverse else points, aspect, scale), expected)

    def test_existing_o_and_v_survive_ratio_and_direction(self):
        self.check_replay("O", CIRCLE, "O")
        self.check_replay("V", V, "V")

    def test_camera_accepts_bounded_width_variations_without_rotating_shapes(self):
        for name, vertices in (
            ('V', [(0, .02), (.38, 1), (.70, 0)]),
            ('CARET', [(0, .96), (.34, 0), (.70, 1)]),
            ('Z', [(0, .02), (1.43, 0), (.03, 1), (1.39, .97)]),
            ('L', [(0, 0), (.03, 1), (1.43, .98)]),
            ('DOUBLE_V', [(0, 0), (.16, .98), (.34, .05), (.51, 1), (.70, .02)]),
        ):
            for scale in (.16, .29):
                self.check_replay(name, polyline(vertices), name, scale=scale)

    def test_closed_polygon_candidates_do_not_cast_by_default(self):
        self.check_replay("triangle", TRIANGLE, None)
        self.check_replay("box", BOX, None)
        for ratio in (.70, 1.43):
            for name, points in (("triangle", TRIANGLE), ("box", BOX)):
                self.check_replay(name, [(x * ratio, y) for x, y in points], None)

    def test_horizontal_line_and_synthetic_noise_do_not_cast_in_gesturekit(self):
        self.check_replay("horizontal", polyline([(0, .5), (1, .5)]), None)
        self.check_replay(
            "bow tie",
            polyline([(0, 0), (1, 1), (1, 0), (0, 1), (0, 0)]),
            None,
        )
        spiral = [(.5 + i / 120 * math.cos(i * .23), .5 + i / 120 * math.sin(i * .23)) for i in range(61)]
        self.check_replay("spiral", spiral, None)

    def test_small_spatial_extent_or_few_frames_do_not_cast(self):
        self.check_replay("tiny O", CIRCLE, None, scale=.04)
        self.check_replay("tiny V", V, None, scale=.04)
        self.check_replay("three-point V", [(0, 0), (.5, .84), (1, 0)], None)
