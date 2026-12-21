"""Bàn tay phải được giữ lại; ảnh webcam vẫn hiển thị trong giao diện một tay."""
import os
from pathlib import Path
import tempfile
import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import kit_path  # noqa: F401
from gesture_kit.camera import pick_hand

import main
import pygame


def landmark(x):
    return SimpleNamespace(x=x, y=.5)


def category(name):
    return SimpleNamespace(category_name=name)


class HandednessTests(unittest.TestCase):
    def test_prefers_labelled_right_hand_even_when_it_is_on_the_left(self):
        left, right = [landmark(.2)] * 21, [landmark(.4)] * 21
        handedness = [[category('Left')], [category('Right')]]
        self.assertIs(pick_hand([left, right], 'right', handedness)[0], right)
        self.assertIs(pick_hand([left, right], 'left', handedness)[0], left)

    def test_falls_back_to_mirrored_position_without_labels(self):
        left, right = [landmark(.25)] * 21, [landmark(.75)] * 21
        self.assertIs(pick_hand([left, right], 'right')[0], right)
        self.assertIs(pick_hand([left, right], 'left')[0], left)

    def test_single_hand_is_kept_and_old_camera_is_unchanged(self):
        only = [landmark(.8)] * 21
        self.assertEqual(pick_hand([only], 'right'), [only])
        self.assertEqual(pick_hand([only], 'left'), [only])
        self.assertEqual(pick_hand([only]), [only])

    def test_snapshot_exposes_preview_for_one_hand(self):
        pygame.display.init()
        pygame.font.init()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        with patch.object(main, 'SAVE_PATH', Path(tmp.name) / 'save.json'):
            game = main.Game()
        self.addCleanup(game.gesture.stop)
        cam = game.gesture
        cam._preview = (b'x' * 12, 3, 4)
        cam._updated_at = time.monotonic()
        with patch.object(type(cam), 'enabled', property(lambda self: True)):
            self.assertEqual(cam.snapshot()['preview'], (b'x' * 12, 3, 4))
            self.assertFalse(cam.snapshot()['tracking_live'])


if __name__ == '__main__':
    unittest.main()
